"""Central constants and configuration for GroupAlarm CLI"""

from enum import Enum
from typing import Dict, Final

# API Endpoints
API_BASE_URL: Final[str] = "https://app.groupalarm.com/api/v1"

API_ENDPOINTS: Final[Dict[str, str]] = {
    "users": "/users",
    "user": "/user/{user_id}",
    "user_invite": "/user/invite",
    "labels": "/labels",
    "label": "/label",
    "label_id": "/label/{label_id}",
    "units": "/units",
    "unit": "/unit",
    "unit_id": "/unit/{unit_id}",
    "gsm_mobile": "/sms/mobile",
}

# HTTP Headers
DEFAULT_HEADERS: Final[Dict[str, str]] = {
    "Content-Type": "application/json",
}

# Rate Limiting
DEFAULT_RATE_LIMIT_DELAY: Final[float] = 0.5  # seconds
DEFAULT_API_TIMEOUT: Final[int] = 30  # seconds
MAX_RETRIES: Final[int] = 3

# Export Settings
EXPORT_DATE_FORMAT: Final[str] = "%Y-%m-%d_%H-%M-%S"
CSV_SEPARATOR: Final[str] = ";"
CSV_ENCODING: Final[str] = "utf-8-sig"
DEFAULT_PREVIEW_ROWS: Final[int] = 10

# HTTP Status Codes
HTTP_OK: Final[int] = 200
HTTP_CREATED: Final[int] = 201
HTTP_BAD_REQUEST: Final[int] = 400
HTTP_UNAUTHORIZED: Final[int] = 401
HTTP_NOT_FOUND: Final[int] = 404
HTTP_INTERNAL_ERROR: Final[int] = 500

# Validation
HEX_COLOR_PATTERN: Final[str] = r"^#[0-9A-Fa-f]{6}$"
EMAIL_PATTERN: Final[str] = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"


class LogLevel(Enum):
    """Logging levels"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"


class ActionType(Enum):
    """Available CLI actions"""
    EXPORT_USERS_WITH_LABELS = "export_users_with_labels"
    EXPORT_LABELS = "export_labels"
    CREATE_LABEL = "create_label"
    CREATE_LABELS_FROM_CSV = "create_labels_from_csv"
    EXPORT_UNITS = "export_units"
    CREATE_UNITS_FROM_CSV = "create_units_from_csv"
    EXPORT_ALL = "export_all"


class ExportFormat(Enum):
    """Export formats"""
    CSV = "csv"
    JSON = "json"
    BOTH = "both"


# Color scheme for UI (RGB tuples)
UI_COLORS = {
    "header": (50, 180, 220),      # Cyan
    "success": (100, 220, 100),    # Green
    "error": (220, 100, 100),      # Red
    "warning": (220, 180, 80),     # Orange
    "info": (100, 150, 220),       # Blue
    "neutral": (180, 180, 180),    # Gray
}
