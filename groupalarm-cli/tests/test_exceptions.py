"""Tests for exception classes"""

import pytest
from groupalarm_cli.api.exceptions import (
    GroupAlarmException,
    GroupAlarmAPIError,
    ConfigError,
    ValidationError,
    RateLimitError,
    AuthenticationError,
    NotFoundError,
)


class TestExceptionHierarchy:
    """Test exception inheritance"""

    def test_api_error_is_groupalarm_exception(self):
        exc = GroupAlarmAPIError(400, "Bad Request")
        assert isinstance(exc, GroupAlarmException)

    def test_config_error_is_groupalarm_exception(self):
        exc = ConfigError("bad config")
        assert isinstance(exc, GroupAlarmException)

    def test_validation_error_is_groupalarm_exception(self):
        exc = ValidationError("invalid")
        assert isinstance(exc, GroupAlarmException)

    def test_rate_limit_is_api_error(self):
        exc = RateLimitError(429, "Too many requests")
        assert isinstance(exc, GroupAlarmAPIError)
        assert isinstance(exc, GroupAlarmException)

    def test_auth_error_is_api_error(self):
        exc = AuthenticationError(401, "Unauthorized")
        assert isinstance(exc, GroupAlarmAPIError)

    def test_not_found_is_api_error(self):
        exc = NotFoundError(404, "Not found")
        assert isinstance(exc, GroupAlarmAPIError)


class TestGroupAlarmAPIError:
    """Test API error attributes"""

    def test_status_code_stored(self):
        exc = GroupAlarmAPIError(500, "Server Error")
        assert exc.status_code == 500

    def test_message_stored(self):
        exc = GroupAlarmAPIError(400, "Bad Request")
        assert exc.message == "Bad Request"

    def test_details_stored(self):
        exc = GroupAlarmAPIError(400, "Bad Request", "field X is missing")
        assert exc.details == "field X is missing"

    def test_str_includes_status_and_message(self):
        exc = GroupAlarmAPIError(403, "Forbidden")
        assert "403" in str(exc)
        assert "Forbidden" in str(exc)

    def test_str_includes_details(self):
        exc = GroupAlarmAPIError(400, "Bad", "detail info")
        assert "detail info" in str(exc)

    def test_no_details(self):
        exc = GroupAlarmAPIError(500, "Error")
        assert exc.details is None
