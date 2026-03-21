"""Tests for constants module"""

from groupalarm_cli.config.constants import (
    API_BASE_URL,
    API_ENDPOINTS,
    DEFAULT_HEADERS,
    LogLevel,
    ActionType,
    ExportFormat,
    UI_COLORS,
    HEX_COLOR_PATTERN,
    EMAIL_PATTERN,
    CSV_SEPARATOR,
    CSV_ENCODING,
    DEFAULT_PREVIEW_ROWS,
    HTTP_OK,
    HTTP_CREATED,
    HTTP_BAD_REQUEST,
    HTTP_UNAUTHORIZED,
    HTTP_NOT_FOUND,
)


class TestConstants:
    """Test constant values are set correctly"""

    def test_api_base_url(self):
        assert API_BASE_URL.startswith("https://")

    def test_api_endpoints_are_strings(self):
        for key, value in API_ENDPOINTS.items():
            assert isinstance(value, str)
            assert value.startswith("/")

    def test_default_headers(self):
        assert "Content-Type" in DEFAULT_HEADERS
        assert DEFAULT_HEADERS["Content-Type"] == "application/json"

    def test_http_status_codes(self):
        assert HTTP_OK == 200
        assert HTTP_CREATED == 201
        assert HTTP_BAD_REQUEST == 400
        assert HTTP_UNAUTHORIZED == 401
        assert HTTP_NOT_FOUND == 404

    def test_csv_settings(self):
        assert CSV_SEPARATOR == ";"
        assert CSV_ENCODING == "utf-8-sig"

    def test_default_preview_rows(self):
        assert isinstance(DEFAULT_PREVIEW_ROWS, int)
        assert DEFAULT_PREVIEW_ROWS > 0

    def test_ui_colors_has_required_keys(self):
        for key in ["header", "success", "error", "warning", "info"]:
            assert key in UI_COLORS
            assert len(UI_COLORS[key]) == 3


class TestEnums:
    """Test enum definitions"""

    def test_log_levels(self):
        assert LogLevel.DEBUG.value == "DEBUG"
        assert LogLevel.INFO.value == "INFO"
        assert LogLevel.WARNING.value == "WARNING"
        assert LogLevel.ERROR.value == "ERROR"

    def test_action_types(self):
        assert ActionType.EXPORT_USERS_WITH_LABELS.value == "export_users_with_labels"
        assert ActionType.EXPORT_LABELS.value == "export_labels"
        assert ActionType.CREATE_LABEL.value == "create_label"
        assert ActionType.EXPORT_UNITS.value == "export_units"
        assert ActionType.EXPORT_ALL.value == "export_all"

    def test_export_formats(self):
        assert ExportFormat.CSV.value == "csv"
        assert ExportFormat.JSON.value == "json"
        assert ExportFormat.BOTH.value == "both"


class TestRegexPatterns:
    """Test regex patterns are valid"""

    def test_hex_color_pattern(self):
        import re
        assert re.match(HEX_COLOR_PATTERN, "#FF0000")
        assert re.match(HEX_COLOR_PATTERN, "#aabbcc")
        assert not re.match(HEX_COLOR_PATTERN, "FF0000")
        assert not re.match(HEX_COLOR_PATTERN, "#FFF")

    def test_email_pattern(self):
        import re
        assert re.match(EMAIL_PATTERN, "user@example.com")
        assert re.match(EMAIL_PATTERN, "a.b@c.de")
        assert not re.match(EMAIL_PATTERN, "invalid")
        assert not re.match(EMAIL_PATTERN, "@example.com")
