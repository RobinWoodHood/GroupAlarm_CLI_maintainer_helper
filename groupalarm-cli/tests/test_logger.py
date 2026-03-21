"""Tests for logger module"""

import logging
from groupalarm_cli.utils.logger import setup_logging, get_logger, ColoredFormatter
from groupalarm_cli.config.constants import LogLevel


class TestColoredFormatter:
    """Test custom log formatter"""

    def test_format_adds_color(self):
        formatter = ColoredFormatter("%(name)s - %(message)s")
        record = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg="hello", args=(), exc_info=None,
        )
        formatted = formatter.format(record)
        assert "hello" in formatted

    def test_format_preserves_level(self):
        formatter = ColoredFormatter("%(levelname)s - %(message)s")
        record = logging.LogRecord(
            name="test", level=logging.ERROR, pathname="", lineno=0,
            msg="error msg", args=(), exc_info=None,
        )
        formatted = formatter.format(record)
        assert "ERROR" in formatted
        assert "error msg" in formatted


class TestSetupLogging:
    """Test logging setup"""

    def test_setup_returns_logger(self):
        logger = setup_logging(LogLevel.DEBUG)
        assert isinstance(logger, logging.Logger)

    def test_setup_sets_level(self):
        logger = setup_logging(LogLevel.WARNING)
        assert logger.level == logging.WARNING

    def test_setup_has_handler(self):
        logger = setup_logging(LogLevel.INFO)
        assert len(logger.handlers) > 0

    def test_setup_removes_duplicate_handlers(self):
        setup_logging(LogLevel.INFO)
        setup_logging(LogLevel.INFO)
        logger = logging.getLogger()
        # Should not accumulate handlers
        assert len(logger.handlers) == 1


class TestGetLogger:
    """Test get_logger utility"""

    def test_returns_logger(self):
        logger = get_logger("test.module")
        assert isinstance(logger, logging.Logger)

    def test_returns_named_logger(self):
        logger = get_logger("my.module")
        assert logger.name == "my.module"
