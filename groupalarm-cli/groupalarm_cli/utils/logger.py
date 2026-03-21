"""Logging configuration for GroupAlarm CLI"""

import logging
import sys
from typing import Optional
from rich.logging import RichHandler
from rich.console import Console

from groupalarm_cli.config.constants import LogLevel, UI_COLORS


class ColoredFormatter(logging.Formatter):
    """Custom formatter with colors for CLI"""

    COLORS = {
        "DEBUG": "\033[36m",      # Cyan
        "INFO": "\033[32m",       # Green
        "WARNING": "\033[33m",    # Yellow
        "ERROR": "\033[31m",      # Red
        "CRITICAL": "\033[35m",   # Magenta
    }
    RESET = "\033[0m"

    def format(self, record: logging.LogRecord) -> str:
        """Format log record with colors"""
        log_level = record.levelname
        color = self.COLORS.get(log_level, "")
        record.name = f"{color}{record.name}{self.RESET}"
        return super().format(record)


def setup_logging(level: LogLevel = LogLevel.INFO) -> logging.Logger:
    """
    Setup logging for CLI application.
    
    Args:
        level: Logging level
        
    Returns:
        Root logger
    """
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, level.value))
    
    # Remove existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Create Rich handler for nice terminal output
    handler = RichHandler(
        console=Console(file=sys.stderr),
        show_time=True,
        show_path=False,
        show_level=True,
        rich_tracebacks=True,
    )
    
    formatter = logging.Formatter(
        fmt="%(name)s - %(message)s",
        datefmt="[%H:%M:%S]",
    )
    
    handler.setFormatter(formatter)
    root_logger.addHandler(handler)
    
    return root_logger


def get_logger(name: str) -> logging.Logger:
    """
    Get logger for a module.
    
    Args:
        name: Module name (__name__)
        
    Returns:
        Logger instance
    """
    return logging.getLogger(name)
