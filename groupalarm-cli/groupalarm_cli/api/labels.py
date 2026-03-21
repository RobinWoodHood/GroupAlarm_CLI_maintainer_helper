"""Label-related API functions"""

import logging
from typing import Dict, Any, Optional, List
import pandas as pd

from groupalarm_cli.api.client import GroupAlarmClient
from groupalarm_cli.api.exceptions import GroupAlarmAPIError, ValidationError


class LabelAPI:
    """Label management API operations"""

    def __init__(self, client: GroupAlarmClient):
        """Initialize LabelAPI with API client"""
        self.client = client
        self._logger = logging.getLogger(__name__)

    def get_all_labels(self, org_id: int) -> pd.DataFrame:
        """
        Get all labels in an organization.
        
        Args:
            org_id: Organization ID
            
        Returns:
            DataFrame with label data
        """
        self._logger.debug(f"Fetching all labels for org {org_id}")
        
        try:
            data = self.client.get(
                "/labels",
                params={"organization": org_id}
            )
            
            df = pd.DataFrame(data)
            
            # Add assigned user count
            df["assigned_users_count"] = df["assignees"].apply(
                lambda x: len(x) if isinstance(x, (list, tuple)) else 0
            )
            
            self._logger.info(f"Fetched {len(df)} labels from org {org_id}")
            return df
            
        except GroupAlarmAPIError as e:
            self._logger.error(f"Failed to fetch labels: {str(e)}")
            raise

    def label_exists(self, org_id: int, label_name: str) -> bool:
        """
        Check if label exists by name (case-insensitive).
        
        Args:
            org_id: Organization ID
            label_name: Label name to check
            
        Returns:
            True if label exists, False otherwise
        """
        try:
            df = self.get_all_labels(org_id)
            if df.empty:
                return False
            
            label_name_lower = label_name.strip().lower()
            for _, row in df.iterrows():
                if str(row.get("name", "")).strip().lower() == label_name_lower:
                    return True
            return False
            
        except GroupAlarmAPIError:
            return False

    def get_label_id_by_name(self, org_id: int, label_name: str) -> Optional[int]:
        """
        Get label ID by name (case-insensitive).
        
        Args:
            org_id: Organization ID
            label_name: Label name
            
        Returns:
            Label ID or None if not found
        """
        try:
            df = self.get_all_labels(org_id)
            if df.empty:
                return None
            
            label_name_lower = label_name.strip().lower()
            for _, row in df.iterrows():
                if str(row.get("name", "")).strip().lower() == label_name_lower:
                    return int(row.get("id"))
            return None
            
        except GroupAlarmAPIError as e:
            self._logger.error(f"Failed to get label ID for '{label_name}': {str(e)}")
            return None

    def create_label(
        self,
        org_id: int,
        name: str,
        color: str,
        description: Optional[str] = None,
        priority: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Create a new label.
        
        Args:
            org_id: Organization ID
            name: Label name (required)
            color: Hex color code (e.g., '#FF0000')
            description: Optional description
            priority: Optional priority
            
        Returns:
            Created label data
            
        Raises:
            ValidationError: If input is invalid
            GroupAlarmAPIError: If API call fails
        """
        # Validate
        if not name or not name.strip():
            raise ValidationError("Label name is required")
        if not color or not color.strip():
            raise ValidationError("Color is required (e.g., '#FF0000')")
        
        # Check if already exists
        if self.label_exists(org_id, name):
            self._logger.warning(f"Label '{name}' already exists in org {org_id}")
            return None
        
        self._logger.debug(f"Creating label '{name}' in org {org_id}")
        
        try:
            payload = {
                "name": name.strip(),
                "color": color.strip(),
                "organizationID": org_id,
                "assignees": [],
            }
            
            if description:
                payload["description"] = description.strip()
            if priority is not None:
                payload["priority"] = priority
            
            data = self.client.post("/label", json_data=payload)
            
            self._logger.info(f"Label '{name}' created successfully (ID: {data.get('id')})")
            return data
            
        except GroupAlarmAPIError as e:
            self._logger.error(f"Failed to create label '{name}': {str(e)}")
            raise

    def create_labels_from_df(self, org_id: int, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Create multiple labels from DataFrame.
        
        Args:
            org_id: Organization ID
            df: DataFrame with columns: name, color, [description], [priority]
            
        Returns:
            List of created labels
        """
        if df.empty:
            self._logger.warning("DataFrame is empty, no labels to create")
            return []
        
        if "name" not in df.columns or "color" not in df.columns:
            raise ValidationError("DataFrame must have 'name' and 'color' columns")
        
        created = []
        skipped = []
        
        for idx, row in df.iterrows():
            name = str(row["name"]).strip() if pd.notna(row["name"]) else None
            color = str(row["color"]).strip() if pd.notna(row["color"]) else None
            
            description = None
            if "description" in row.index and pd.notna(row["description"]):
                desc_str = str(row["description"]).strip()
                if desc_str and desc_str.lower() != "nan":
                    description = desc_str
            
            priority = None
            if "priority" in row.index and pd.notna(row["priority"]):
                try:
                    priority = int(float(row["priority"]))
                except (ValueError, TypeError):
                    priority = None
            
            try:
                label_data = self.create_label(
                    org_id=org_id,
                    name=name,
                    color=color,
                    description=description,
                    priority=priority,
                )
                if label_data:
                    created.append(label_data)
                elif self.label_exists(org_id, name):
                    skipped.append(name)
                    
            except GroupAlarmAPIError as e:
                self._logger.error(f"Error creating label '{name}': {str(e)}")
        
        self._logger.info(f"Created {len(created)} labels, skipped {len(skipped)}")
        return created
