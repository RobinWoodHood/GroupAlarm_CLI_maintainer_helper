"""GroupAlarm CLI - Modern Command Line Interface for GroupAlarm API"""

__version__ = "1.0.0"
__author__ = "GroupAlarm CLI Contributors"
__description__ = "Modern, modular CLI tool for GroupAlarm API management"

from groupalarm_cli.config import config_manager
from groupalarm_cli.api.client import GroupAlarmClient

__all__ = ["config_manager", "GroupAlarmClient"]
