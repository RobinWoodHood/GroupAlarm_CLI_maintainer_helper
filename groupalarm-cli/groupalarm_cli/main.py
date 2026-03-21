"""Main CLI application entry point"""

import logging
import sys
from pathlib import Path
from collections import defaultdict
import pandas as pd

from groupalarm_cli.config import config_manager
from groupalarm_cli.config.constants import LogLevel
from groupalarm_cli.api import GroupAlarmClient, UserAPI, LabelAPI, UnitAPI
from groupalarm_cli.ui import (
    print_header,
    print_success,
    print_error,
    print_warning,
    select_organization,
    select_action,
    input_text,
    input_file_path,
    print_dataframe,
    console,
)
from groupalarm_cli.utils import setup_logging, get_logger
from groupalarm_cli.export import CSVExporter, JSONExporter, JSONImporter, CSVImporter


class GroupAlarmCLI:
    """Main CLI application class"""

    def __init__(self, config_dir: str = None):
        """
        Initialize CLI application.
        
        Args:
            config_dir: Path to config directory
        """
        try:
            self.config = config_manager.get_config(config_dir)
            self.logger = get_logger(__name__)
            setup_logging(self.config.get_log_level())
        except Exception as e:
            print_error(f"Configuration Error: {str(e)}")
            sys.exit(1)

    def initialize_api(self) -> tuple:
        """Initialize API client and modules"""
        client = GroupAlarmClient(self.config)
        users_api = UserAPI(client)
        labels_api = LabelAPI(client)
        units_api = UnitAPI(client)
        
        return client, users_api, labels_api, units_api

    def run(self) -> None:
        """Run main CLI application"""
        try:
            print_header(
                "GroupAlarm CLI Tool",
                "Modern interface for GroupAlarm API management"
            )
            
            # Select organization
            org_key, org_data = select_organization(self.config)
            if not org_key:
                print_warning("No organization selected. Exiting.")
                return
            
            org_id = org_data["id"]
            org_name = org_data["name"]
            
            print_success(f"Selected: {org_name} (ID: {org_id})")
            
            # Select action
            action = select_action()
            if not action:
                print_warning("No action selected. Exiting.")
                return
            
            # Initialize API
            _, users_api, labels_api, units_api = self.initialize_api()
            
            # Execute action
            if action == "export_users_with_labels":
                self._export_users_with_labels(org_id, users_api, labels_api)
            elif action == "export_labels":
                self._export_labels(org_id, labels_api)
            elif action == "create_label":
                self._create_label(org_id, labels_api)
            elif action == "create_labels_from_csv":
                self._create_labels_from_csv(org_id, labels_api)
            elif action == "export_units":
                self._export_units(org_id, units_api, labels_api)
            elif action == "create_units_from_csv":
                self._create_units_from_csv(org_id, units_api, labels_api)
            elif action == "export_all":
                self._export_all(org_id, users_api, labels_api, units_api)
            
            print_success("Operation completed successfully!")
            
        except KeyboardInterrupt:
            print_warning("Operation cancelled by user.")
        except Exception as e:
            self.logger.exception(f"Unexpected error: {str(e)}")
            print_error(f"Error: {str(e)}")
            sys.exit(1)

    def _export_users_with_labels(self, org_id: int, users_api, labels_api) -> None:
        """Export users with their labels"""
        console.print("[bold cyan]Exporting Users with Labels...[/bold cyan]")
        try:
            users_df = users_api.get_all_users(org_id)
            labels_df = labels_api.get_all_labels(org_id)
            if users_df.empty:
                print_warning("No users found in organization.")
                return
            # Build label assignments
            user_labels = defaultdict(list)
            for _, row in labels_df.iterrows():
                label_name = row.get("name")
                assignees = row.get("assignees", [])
                if isinstance(assignees, str):
                    try:
                        assignees = eval(assignees)
                    except:
                        assignees = []
                if not isinstance(assignees, (list, tuple)):
                    assignees = [assignees] if assignees else []
                for uid in assignees:
                    try:
                        user_labels[int(uid)].append(label_name)
                    except:
                        pass
            # Build result
            max_labels = max((len(v) for v in user_labels.values()), default=0)
            records = []
            for _, user in users_df.iterrows():
                uid = user.get("id")
                labels = user_labels.get(uid, [])
                rec = {
                    "user_id": uid,
                    "name": user.get("name"),
                    "surname": user.get("surname"),
                    "email": user.get("email"),
                }
                for i in range(max_labels):
                    rec[f"label_{i+1}"] = labels[i] if i < len(labels) else None
                records.append(rec)
            result_df = pd.DataFrame(records)
            # Get org name for filename
            org_name = None
            if hasattr(self.config, "get_organizations"):
                orgs = self.config.get_organizations()
                for key, data in orgs.items():
                    if str(data.get("id")) == str(org_id):
                        org_name = data.get("name")
                        break
            org_part = org_name or f"org{org_id}"
            safe_org_part = str(org_part).replace(" ", "_").replace("/", "_")
            # Export
            exporter = CSVExporter(self.config.get_export_dir())
            path = exporter.export(result_df, f"GroupAlarm_{safe_org_part}_users_with_labels")
            print_success(f"Exported {len(result_df)} users to: {path.name}")
            print_dataframe(result_df)
        except Exception as e:
            print_error(f"Failed to export users: {str(e)}")
            raise

    def _export_labels(self, org_id: int, labels_api) -> None:
        """Export all labels"""
        console.print("[bold cyan]Exporting Labels...[/bold cyan]")
        try:
            labels_df = labels_api.get_all_labels(org_id)
            if labels_df.empty:
                print_warning("No labels found in organization.")
                return
            # Select columns
            export_cols = ["id", "name", "description", "color", "priority", "assigned_users_count"]
            available_cols = [c for c in export_cols if c in labels_df.columns]
            result_df = labels_df[available_cols].copy()
            # Get org name for filename
            org_name = None
            if hasattr(self.config, "get_organizations"):
                orgs = self.config.get_organizations()
                for key, data in orgs.items():
                    if str(data.get("id")) == str(org_id):
                        org_name = data.get("name")
                        break
            org_part = org_name or f"org{org_id}"
            safe_org_part = str(org_part).replace(" ", "_").replace("/", "_")
            # Export
            exporter = CSVExporter(self.config.get_export_dir())
            path = exporter.export(result_df, f"GroupAlarm_{safe_org_part}_labels")
            print_success(f"Exported {len(result_df)} labels to: {path.name}")
            print_dataframe(result_df)
        except Exception as e:
            print_error(f"Failed to export labels: {str(e)}")
            raise

    def _create_label(self, org_id: int, labels_api) -> None:
        """Create single label interactively"""
        console.print("[bold cyan]Create New Label[/bold cyan]")
        
        try:
            name = input_text("Label Name:", validate_empty=True)
            if not name:
                return
            
            color = input_text("Color (hex, e.g., #FF0000):", validate_empty=True)
            if not color:
                return
            
            description = input_text("Description (optional):")
            
            label_data = labels_api.create_label(
                org_id=org_id,
                name=name,
                color=color,
                description=description,
            )
            
            if label_data:
                print_success(f"Label '{name}' created successfully!")
            else:
                print_warning(f"Label creation failed or label already exists.")
                
        except Exception as e:
            print_error(f"Failed to create label: {str(e)}")
            raise

    def _create_labels_from_csv(self, org_id: int, labels_api) -> None:
        """Create labels from CSV file"""
        console.print("[bold cyan]Import Labels from CSV[/bold cyan]")
        
        try:
            filepath = input_file_path("CSV file path:")
            if not filepath:
                return
            
            csv_path = Path(filepath)
            if not csv_path.exists():
                print_error(f"File not found: {filepath}")
                return
            
            # Load CSV
            importer = CSVImporter()
            df = importer.read(csv_path)
            
            print_dataframe(df, title="Preview of CSV data")
            
            # Create labels
            created = labels_api.create_labels_from_df(org_id, df)
            print_success(f"Created {len(created)} labels successfully!")
            
        except Exception as e:
            print_error(f"Failed to import labels: {str(e)}")
            raise

    def _export_units(self, org_id: int, units_api, labels_api) -> None:
        """Export all units to JSON with unitParts"""
        console.print("[bold cyan]Exporting Units...[/bold cyan]")
        try:
            units_df = units_api.get_all_units(org_id)
            if units_df.empty:
                print_warning("No units found in organization.")
                return
            # Enrich with label names from unitParts
            units_df = units_api.enrich_units_with_label_names(units_df)
            # Get org name for filename
            org_name = None
            if hasattr(self.config, "get_organizations"):
                orgs = self.config.get_organizations()
                for key, data in orgs.items():
                    if str(data.get("id")) == str(org_id):
                        org_name = data.get("name")
                        break
            org_part = org_name or f"org{org_id}"
            safe_org_part = str(org_part).replace(" ", "_").replace("/", "_")
            # Export to JSON
            exporter = JSONExporter(self.config.get_export_dir())
            path = exporter.export_units(units_df, f"GroupAlarm_{safe_org_part}_units")
            print_success(f"Exported {len(units_df)} units to: {path.name}")
            # Display summary
            console.print("[bold]Export Summary:[/bold]")
            console.print(f"  Total units: {len(units_df)}")
            for _, row in units_df.iterrows():
                unit_parts = row.get("unitParts", [])
                unit_parts_count = len(unit_parts) if isinstance(unit_parts, list) else 0
                console.print(f"  - {row.get('name')} ({unit_parts_count} labels)")
        except Exception as e:
            print_error(f"Failed to export units: {str(e)}")
            raise

    def _create_units_from_csv(self, org_id: int, units_api, labels_api) -> None:
        """Create units from JSON file"""
        console.print("[bold cyan]Import Units from JSON[/bold cyan]")
        
        try:
            filepath = input_file_path("JSON file path (exported units):")
            if not filepath:
                return
            
            json_path = Path(filepath)
            if not json_path.exists():
                print_error(f"File not found: {filepath}")
                return
            
            # Load JSON
            importer = JSONImporter()
            df = importer.read_units(json_path)
            
            print_dataframe(df, title="Preview of Units to Import")
            
            # Confirm import
            confirm = input(
                "\n[?] This will create/overwrite units. Continue? (y/n): "
            ).lower().strip()
            if confirm != 'y':
                print_warning("Import cancelled.")
                return
            
            # Create units with JSON import flag
            created = units_api.create_units_from_df(
                org_id,
                df,
                label_api=labels_api,
                is_json_import=True
            )
            
            print_success(f"Created {len(created)} units successfully!")
            for unit in created:
                console.print(f"  ✓ {unit.get('name')} (ID: {unit.get('id')})")
            
        except Exception as e:
            print_error(f"Failed to import units: {str(e)}")
            raise

    def _create_units_from_json(self, org_id: int, units_api, labels_api) -> None:
        """Create units from JSON file (alias for _create_units_from_csv for backward compatibility)"""
        self._create_units_from_csv(org_id, units_api, labels_api)

    def _export_all(self, org_id: int, users_api, labels_api, units_api) -> None:
        """Export all data (users, labels, units)"""
        console.print("[bold cyan]Exporting All Data...[/bold cyan]")
        
        try:
            self._export_users_with_labels(org_id, users_api, labels_api)
            print()
            self._export_labels(org_id, labels_api)
            print()
            self._export_units(org_id, units_api, labels_api)
            
        except Exception as e:
            print_error(f"Failed to export all data: {str(e)}")
            raise


def main():
    """Main entry point"""
    try:
        cli = GroupAlarmCLI()
        cli.run()
    except KeyboardInterrupt:
        console.print("\n[dim]Interrupted by user[/dim]")
        sys.exit(0)
    except Exception as e:
        console.print(f"\n[red][bold]Fatal Error:[/bold] {str(e)}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    main()
