"""Interactive CLI menus with questionary"""

import questionary
from typing import List, Dict, Tuple, Optional
from questionary import prompt, select, text, confirm

from groupalarm_cli.config.config_manager import ConfigManager


def select_organization(config: ConfigManager) -> Tuple[str, Dict]:
    """
    Display organization selection menu.
    
    Args:
        config: ConfigManager instance
        
    Returns:
        Tuple of (org_key, org_data)
    """
    orgs = config.get_organizations()
    
    choices = [
        {
            "name": f"{org_data['name']} (ID: {org_data['id']})",
            "value": org_key
        }
        for org_key, org_data in orgs.items()
    ]
    
    org_key = questionary.select(
        "Select Organization:",
        choices=choices,
        use_arrow_keys=True,
    ).ask()
    
    if org_key is None:
        return None, None
    
    return org_key, orgs[org_key]


def select_organizations_multi(config: ConfigManager) -> List[Tuple[str, Dict]]:
    """
    Display multi-select for organizations.
    
    Args:
        config: ConfigManager instance
        
    Returns:
        List of (org_key, org_data) tuples
    """
    orgs = config.get_organizations()
    
    choices = [
        {
            "name": f"{org_data['name']} (ID: {org_data['id']})",
            "value": org_key,
            "checked": False,
        }
        for org_key, org_data in orgs.items()
    ]
    
    org_keys = questionary.checkbox(
        "Select Organizations (Space to select, Enter to confirm):",
        choices=choices,
        use_arrow_keys=True,
    ).ask()
    
    if not org_keys:
        return []
    
    return [(key, orgs[key]) for key in org_keys]


def select_action() -> Optional[str]:
    """
    Display action selection menu.
    
    Returns:
        Selected action ID or None
    """
    actions = [
        {
            "name": "1. Export Users with Labels",
            "value": "export_users_with_labels",
        },
        {
            "name": "2. Export Labels",
            "value": "export_labels",
        },
        {
            "name": "3. Create Label (Interactive)",
            "value": "create_label",
        },
        {
            "name": "4. Import Labels from CSV",
            "value": "create_labels_from_csv",
        },
        {
            "name": "5. Export Units (JSON with UnitParts)",
            "value": "export_units",
        },
        {
            "name": "6. Import Units from JSON",
            "value": "create_units_from_csv",
        },
        {
            "name": "7. Export All (Users + Labels + Units)",
            "value": "export_all",
        },
    ]
    
    action = questionary.select(
        "Select Action:",
        choices=actions,
        use_arrow_keys=True,
    ).ask()
    
    return action


def confirm_action(message: str = "Continue?") -> bool:
    """
    Display confirmation prompt.
    
    Args:
        message: Confirmation message
        
    Returns:
        True if confirmed, False otherwise
    """
    return questionary.confirm(message, auto_enter=False).ask()


def input_text(
    message: str,
    default: Optional[str] = None,
    validate_empty: bool = False,
) -> Optional[str]:
    """
    Display text input prompt.
    
    Args:
        message: Input prompt message
        default: Default value
        validate_empty: If True, require non-empty input
        
    Returns:
        User input or None
    """
    def validator(val):
        if validate_empty and not val.strip():
            raise questionary.ValidationError("Input cannot be empty")
        return True
    
    kwargs = {
        "message": message,
        "validate": validator if validate_empty else None,
    }
    if default is not None:
        kwargs["default"] = default
    result = questionary.text(**kwargs).ask()
    
    return result


def input_file_path(message: str = "Enter file path:") -> Optional[str]:
    """
    Display file path input prompt.
    
    Args:
        message: Input prompt message
        
    Returns:
        File path or None
    """
    return input_text(message, validate_empty=True)


def select_export_format() -> Optional[str]:
    """
    Display export format selection.
    
    Returns:
        Selected format: 'csv', 'json', or 'both'
    """
    format_choice = questionary.select(
        "Export Format:",
        choices=[
            {"name": "CSV", "value": "csv"},
            {"name": "JSON", "value": "json"},
            {"name": "Both (CSV + JSON)", "value": "both"},
        ],
        use_arrow_keys=True,
    ).ask()
    
    return format_choice


def select_api_token_source() -> Optional[str]:
    """
    Display API token source selection.
    
    Returns:
        'env' to load from .env, 'input' to enter manually, or None
    """
    source = questionary.select(
        "API Token:",
        choices=[
            {"name": "Load from .env file", "value": "env"},
            {"name": "Enter manually", "value": "input"},
        ],
        use_arrow_keys=True,
    ).ask()
    
    return source
