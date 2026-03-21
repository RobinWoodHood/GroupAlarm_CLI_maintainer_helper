"""Unit-related API functions"""

import logging
import json
from typing import Dict, Any, Optional, List
import pandas as pd

from groupalarm_cli.api.client import GroupAlarmClient
from groupalarm_cli.api.exceptions import GroupAlarmAPIError, ValidationError


class UnitAPI:
    """Unit management API operations"""

    def __init__(self, client: GroupAlarmClient):
        """Initialize UnitAPI with API client"""
        self.client = client
        self._logger = logging.getLogger(__name__)

    def get_all_units(self, org_id: int) -> pd.DataFrame:
        """
        Get all units in an organization.
        
        Args:
            org_id: Organization ID
            
        Returns:
            DataFrame with unit data (includes unitParts)
        """
        self._logger.debug(f"Fetching all units for org {org_id}")
        
        try:
            data = self.client.get(
                "/units",
                params={"organization": org_id}
            )
            
            df = pd.DataFrame(data)
            self._logger.info(f"Fetched {len(df)} units from org {org_id}")
            return df
            
        except GroupAlarmAPIError as e:
            self._logger.error(f"Failed to fetch units: {str(e)}")
            raise

    def enrich_units_with_label_names(self, units_df: pd.DataFrame) -> pd.DataFrame:
        """
        Extract label names from unitParts in each unit.
        
        Args:
            units_df: DataFrame with unit data (must have 'unitParts' column)
            
        Returns:
            DataFrame with new 'unitParts' column containing label names
        """
        if units_df.empty:
            return units_df
        
        # Create a copy to avoid modifying original
        df = units_df.copy()
        
        def extract_unit_parts(unit_parts):
            """Extract label name and amount from each unitPart"""
            if not isinstance(unit_parts, list):
                return []
            
            result = []
            for part in unit_parts:
                if isinstance(part, dict):
                    label_obj = part.get("label", {})
                    if isinstance(label_obj, dict):
                        label_name = label_obj.get("name", "Unknown")
                    else:
                        label_name = "Unknown"
                    
                    amount = part.get("amount", 0)
                    result.append({
                        "labelName": label_name,
                        "amount": int(amount)
                    })
            
            return result
        
        # Enrich unitParts with label names
        if "unitParts" in df.columns:
            df["unitParts"] = df["unitParts"].apply(extract_unit_parts)
            self._logger.debug("Enriched units with label names from unitParts")
        
        return df

    def unit_exists(self, org_id: int, unit_name: str) -> bool:
        """
        Check if unit exists by name (case-insensitive).
        
        Args:
            org_id: Organization ID
            unit_name: Unit name to check
            
        Returns:
            True if unit exists, False otherwise
        """
        try:
            df = self.get_all_units(org_id)
            if df.empty:
                return False
            
            unit_name_lower = unit_name.strip().lower()
            for _, row in df.iterrows():
                if str(row.get("name", "")).strip().lower() == unit_name_lower:
                    return True
            return False
            
        except GroupAlarmAPIError:
            return False

    def create_unit(
        self,
        org_id: int,
        name: str,
        shortname: Optional[str] = None,
        description: Optional[str] = None,
        category_id: Optional[int] = None,
        is_locked: Optional[bool] = None,
        label_ids: Optional[List[int]] = None,
        unit_parts: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """
        Create a new unit.
        
        Args:
            org_id: Organization ID
            name: Unit name (required)
            shortname: Short name
            description: Description
            category_id: Category ID
            is_locked: Lock unit
            label_ids: List of label IDs (legacy, will be converted to unitParts with amount=1)
            unit_parts: List of dicts with 'labelID' and 'amount' keys
            
        Returns:
            Created unit data
            
        Raises:
            ValidationError: If input is invalid
            GroupAlarmAPIError: If API call fails
        """
        # Validate
        if not name or not name.strip():
            raise ValidationError("Unit name is required")
        if not description or not description.strip():
            description = ""  # Allow empty description
        
        # Check if already exists
        if self.unit_exists(org_id, name):
            self._logger.warning(f"Unit '{name}' already exists in org {org_id}")
            return None
        
        self._logger.debug(f"Creating unit '{name}' in org {org_id}")
        
        try:
            # Build unitParts
            unit_parts_list = []
            
            if unit_parts:
                # Use provided unit_parts
                unit_parts_list = unit_parts
            elif label_ids:
                # Convert labelIDs to unitParts with amount=1
                unit_parts_list = [{"labelID": lid, "amount": 1} for lid in label_ids]
            
            payload = {
                "name": name.strip(),
                "organizationID": org_id,
                "description": description.strip() if description else "",
                "unitParts": unit_parts_list,
            }
            
            if shortname:
                payload["shortname"] = shortname.strip()
            if category_id is not None:
                payload["categoryID"] = category_id
            if is_locked is not None:
                payload["isLocked"] = is_locked
            
            data = self.client.post("/unit", json_data=payload)
            
            self._logger.info(f"Unit '{name}' created successfully (ID: {data.get('id')})")
            return data
            
        except GroupAlarmAPIError as e:
            self._logger.error(f"Failed to create unit '{name}': {str(e)}")
            raise

    def create_units_from_df(
        self,
        org_id: int,
        df: pd.DataFrame,
        label_api: Optional[Any] = None,
        is_json_import: bool = False,
    ) -> List[Dict[str, Any]]:
        """
        Create multiple units from DataFrame.
        
        Args:
            org_id: Organization ID
            df: DataFrame with columns: name, [shortname], [description], [categoryID], [isLocked], 
                [labelNames] (for CSV legacy) or [unitParts] (for JSON)
            label_api: LabelAPI instance for label name->ID mapping
            is_json_import: If True, treats unitParts as JSON data; if False, treats as labelNames
            
        Returns:
            List of created units
        """
        if df.empty:
            self._logger.warning("DataFrame is empty, no units to create")
            return []
        
        if "name" not in df.columns:
            raise ValidationError("DataFrame must have 'name' column")
        
        created = []
        skipped = []
        failed = []
        
        for idx, row in df.iterrows():
            name = str(row["name"]).strip() if pd.notna(row["name"]) else None
            
            if not name:
                self._logger.warning(f"Row {idx}: Name is empty, skipping")
                continue
            
            shortname = None
            if "shortname" in row.index and pd.notna(row["shortname"]):
                sn = str(row["shortname"]).strip()
                if sn and sn.lower() != "nan":
                    shortname = sn
            
            description = None
            if "description" in row.index and pd.notna(row["description"]):
                desc = str(row["description"]).strip()
                if desc and desc.lower() != "nan":
                    description = desc
            
            category_id = None
            if "categoryID" in row.index and pd.notna(row["categoryID"]):
                try:
                    category_id = int(float(row["categoryID"]))
                except (ValueError, TypeError):
                    category_id = None
            
            is_locked = None
            if "isLocked" in row.index and pd.notna(row["isLocked"]):
                is_locked_str = str(row["isLocked"]).strip().lower()
                if is_locked_str in ("true", "1", "ja", "yes"):
                    is_locked = True
                elif is_locked_str in ("false", "0", "nein", "no"):
                    is_locked = False
            
            unit_parts = []
            
            if is_json_import and "unitParts" in row.index and pd.notna(row["unitParts"]):
                # JSON import: unitParts is a list of dicts
                unit_parts_data = row["unitParts"]
                
                if isinstance(unit_parts_data, str):
                    try:
                        unit_parts_data = json.loads(unit_parts_data)
                    except json.JSONDecodeError:
                        self._logger.warning(f"Row {idx} ({name}): Could not parse unitParts JSON")
                        unit_parts_data = []
                
                if isinstance(unit_parts_data, list) and label_api:
                    for part in unit_parts_data:
                        label_name = part.get("labelName", "")
                        amount = part.get("amount", 1)
                        
                        if not label_name:
                            self._logger.warning(f"Row {idx} ({name}): unitPart missing labelName")
                            continue
                        
                        # Resolve label name to ID
                        label_id = label_api.get_label_id_by_name(org_id, label_name)
                        if label_id:
                            unit_parts.append({
                                "labelID": label_id,
                                "amount": int(amount)
                            })
                            self._logger.debug(f"Row {idx} ({name}): Mapped label '{label_name}' -> ID {label_id}")
                        else:
                            self._logger.warning(f"Row {idx} ({name}): Label '{label_name}' not found in target organization")
            
            elif not is_json_import and "labelNames" in row.index and pd.notna(row["labelNames"]) and label_api:
                # CSV legacy: labelNames is pipe-separated string
                label_names_str = str(row["labelNames"]).strip()
                if label_names_str and label_names_str.lower() != "nan":
                    label_names = [ln.strip() for ln in label_names_str.split("|") if ln.strip()]
                    for label_name in label_names:
                        label_id = label_api.get_label_id_by_name(org_id, label_name)
                        if label_id:
                            unit_parts.append({
                                "labelID": label_id,
                                "amount": 1
                            })
                            self._logger.debug(f"Row {idx} ({name}): Mapped label '{label_name}' -> ID {label_id}")
            
            try:
                unit_data = self.create_unit(
                    org_id=org_id,
                    name=name,
                    shortname=shortname,
                    description=description,
                    category_id=category_id,
                    is_locked=is_locked,
                    unit_parts=unit_parts if unit_parts else None,
                )
                if unit_data:
                    created.append(unit_data)
                elif self.unit_exists(org_id, name):
                    skipped.append(name)
                    
            except GroupAlarmAPIError as e:
                self._logger.error(f"Row {idx} ({name}): Error creating unit: {str(e)}")
                failed.append((name, str(e)))
        
        self._logger.info(f"Created {len(created)} units, skipped {len(skipped)}, failed {len(failed)}")
        return created
