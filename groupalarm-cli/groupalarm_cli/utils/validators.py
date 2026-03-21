"""Input validation utilities"""

import re
from groupalarm_cli.config.constants import HEX_COLOR_PATTERN, EMAIL_PATTERN
from groupalarm_cli.api.exceptions import ValidationError


def validate_hex_color(color: str) -> str:
    """
    Validate and normalize hex color.
    
    Args:
        color: Hex color code (e.g., #FF0000)
        
    Returns:
        Normalized color
        
    Raises:
        ValidationError: If color is invalid
    """
    color = color.strip()
    if not re.match(HEX_COLOR_PATTERN, color):
        raise ValidationError(
            f"Invalid hex color '{color}'. Use format: #RRGGBB (e.g., #FF0000)"
        )
    return color.upper()


def validate_email(email: str) -> str:
    """
    Validate email address.
    
    Args:
        email: Email address
        
    Returns:
        Validated email
        
    Raises:
        ValidationError: If email is invalid
    """
    email = email.strip()
    if not re.match(EMAIL_PATTERN, email):
        raise ValidationError(f"Invalid email address: {email}")
    return email


def validate_not_empty(value: str, field_name: str) -> str:
    """
    Validate that string is not empty.
    
    Args:
        value: String value
        field_name: Field name for error message
        
    Returns:
        Stripped value
        
    Raises:
        ValidationError: If empty
    """
    value = str(value).strip()
    if not value or value.lower() == "nan":
        raise ValidationError(f"{field_name} cannot be empty")
    return value


def validate_positive_int(value, field_name: str) -> int:
    """
    Validate positive integer.
    
    Args:
        value: Value to validate
        field_name: Field name for error message
        
    Returns:
        Integer value
        
    Raises:
        ValidationError: If not valid positive int
    """
    try:
        int_val = int(float(value))
        if int_val <= 0:
            raise ValueError()
        return int_val
    except (ValueError, TypeError):
        raise ValidationError(f"{field_name} must be a positive integer, got: {value}")


def validate_boolean(value) -> bool:
    """
    Parse boolean value from various formats.
    
    Args:
        value: Boolean value (string or bool)
        
    Returns:
        Boolean value
        
    Raises:
        ValidationError: If cannot determine boolean
    """
    if isinstance(value, bool):
        return value
    
    value_str = str(value).strip().lower()
    if value_str in ("true", "1", "ja", "yes", "y"):
        return True
    elif value_str in ("false", "0", "nein", "no", "n"):
        return False
    else:
        raise ValidationError(f"Cannot parse boolean from: {value}")
