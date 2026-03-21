"""JSON exporter implementation"""

import logging
import json
from pathlib import Path
from typing import Optional, List, Dict, Any
import pandas as pd

from groupalarm_cli.export.base_exporter import BaseExporter


class JSONExporter(BaseExporter):
    """JSON export implementation"""

    def __init__(self, output_dir: Optional[Path] = None):
        """Initialize JSON exporter"""
        super().__init__(output_dir)
        self._logger = logging.getLogger(__name__)

    def export(self, df: pd.DataFrame, filename: str, orient: str = "records") -> Path:
        """
        Export DataFrame to JSON.
        
        Args:
            df: DataFrame to export
            filename: Output filename (without extension)
            orient: JSON orientation ('records', 'split', 'index', 'columns', etc.)
            
        Returns:
            Path to created file
        """
        if df.empty:
            self._logger.warning(f"DataFrame is empty, skipping JSON export")
            return None
        
        output_path = self.get_output_path(filename, ".json")
        
        try:
            # Convert to JSON
            json_data = df.to_dict(orient=orient)
            
            # Write to file
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(json_data, f, indent=2, ensure_ascii=False)
            
            self._logger.info(f"Exported {len(df)} records to {output_path}")
            return output_path
            
        except Exception as e:
            self._logger.error(f"Failed to export JSON: {str(e)}")
            raise

    def export_units(self, units_df: pd.DataFrame, filename: str = "GroupAlarm_units") -> Path:
        """
        Export units to JSON with unitParts structure.
        
        Args:
            units_df: DataFrame with unit data (including unitParts column)
            filename: Output filename (without extension)
            
        Returns:
            Path to created file
        """
        if units_df.empty:
            self._logger.warning("Units DataFrame is empty, skipping export")
            return None
        
        output_path = self.get_output_path(filename, ".json")
        
        try:
            units_list = []
            
            for _, row in units_df.iterrows():
                unit_obj = {
                    "id": int(row.get("id")) if pd.notna(row.get("id")) else None,
                    "name": str(row.get("name", "")).strip(),
                    "shortname": str(row.get("shortname", "")).strip() if pd.notna(row.get("shortname")) else None,
                    "description": str(row.get("description", "")).strip() if pd.notna(row.get("description")) else None,
                    "categoryID": int(row.get("categoryID")) if pd.notna(row.get("categoryID")) else None,
                    "isLocked": bool(row.get("isLocked")) if pd.notna(row.get("isLocked")) else False,
                }
                
                # Handle unitParts
                unit_parts = []
                if "unitParts" in row.index:
                    unit_parts_data = row["unitParts"]
                    
                    # Check if unitParts_data is not None/NaN
                    if unit_parts_data is not None and not (isinstance(unit_parts_data, float) and pd.isna(unit_parts_data)):
                        if isinstance(unit_parts_data, str):
                            try:
                                unit_parts_data = json.loads(unit_parts_data)
                            except json.JSONDecodeError:
                                self._logger.warning(f"Could not parse unitParts for unit {row.get('name')}")
                                unit_parts_data = []
                        
                        if isinstance(unit_parts_data, list):
                            for part in unit_parts_data:
                                if isinstance(part, dict):
                                    unit_part_obj = {
                                        "labelName": part.get("labelName", ""),
                                        "amount": int(part.get("amount", 1))
                                    }
                                    unit_parts.append(unit_part_obj)
                
                unit_obj["unitParts"] = unit_parts
                units_list.append(unit_obj)
            
            # Write to file
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(units_list, f, indent=2, ensure_ascii=False)
            
            self._logger.info(f"Exported {len(units_list)} units to {output_path}")
            return output_path
            
        except Exception as e:
            self._logger.error(f"Failed to export units: {str(e)}")
            raise


class JSONImporter:
    """Import data from JSON files"""

    @staticmethod
    def read(filepath: Path, orient: str = "records") -> pd.DataFrame:
        """
        Read JSON file to DataFrame.
        
        Args:
            filepath: Path to JSON file
            orient: JSON orientation ('records', 'split', 'index', 'columns', etc.)
            
        Returns:
            DataFrame with JSON data
        """
        logger = logging.getLogger(__name__)
        
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            df = pd.DataFrame(data)
            
            logger.info(f"Imported {len(df)} records from {filepath}")
            return df
            
        except FileNotFoundError:
            logger.error(f"File not found: {filepath}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON format: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Failed to import JSON: {str(e)}")
            raise
    
    @staticmethod
    def read_units(filepath: Path) -> pd.DataFrame:
        """
        Read units JSON file to DataFrame.
        Preserves unitParts as JSON strings in the DataFrame.
        
        Args:
            filepath: Path to units JSON file
            
        Returns:
            DataFrame with unit data
        """
        logger = logging.getLogger(__name__)
        
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            if not isinstance(data, list):
                raise ValueError("Expected units JSON to be a list of unit objects")
            
            # Process each unit
            processed_units = []
            for unit in data:
                if isinstance(unit, dict):
                    # Convert unitParts back to JSON string for DataFrame compatibility
                    unit_copy = unit.copy()
                    if "unitParts" in unit_copy:
                        unit_copy["unitParts"] = json.dumps(unit_copy["unitParts"])
                    processed_units.append(unit_copy)
            
            df = pd.DataFrame(processed_units)
            
            logger.info(f"Imported {len(df)} units from {filepath}")
            return df
            
        except FileNotFoundError:
            logger.error(f"File not found: {filepath}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON format: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Failed to import units: {str(e)}")
            raise

