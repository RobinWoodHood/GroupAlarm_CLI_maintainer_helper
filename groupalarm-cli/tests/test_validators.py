"""Tests for validators module"""

import pytest
from groupalarm_cli.utils.validators import (
    validate_hex_color,
    validate_email,
    validate_not_empty,
    validate_positive_int,
    validate_boolean,
)
from groupalarm_cli.api.exceptions import ValidationError


class TestValidateHexColor:
    """Test hex color validation"""

    def test_valid_color_uppercase(self):
        assert validate_hex_color("#FF0000") == "#FF0000"

    def test_valid_color_lowercase(self):
        assert validate_hex_color("#ff0000") == "#FF0000"

    def test_valid_color_mixed_case(self):
        assert validate_hex_color("#aAbBcC") == "#AABBCC"

    def test_valid_color_with_whitespace(self):
        assert validate_hex_color("  #FF0000  ") == "#FF0000"

    def test_invalid_color_no_hash(self):
        with pytest.raises(ValidationError, match="Invalid hex color"):
            validate_hex_color("FF0000")

    def test_invalid_color_too_short(self):
        with pytest.raises(ValidationError, match="Invalid hex color"):
            validate_hex_color("#FFF")

    def test_invalid_color_too_long(self):
        with pytest.raises(ValidationError, match="Invalid hex color"):
            validate_hex_color("#FF00001")

    def test_invalid_color_bad_chars(self):
        with pytest.raises(ValidationError, match="Invalid hex color"):
            validate_hex_color("#GGHHII")

    def test_empty_string(self):
        with pytest.raises(ValidationError, match="Invalid hex color"):
            validate_hex_color("")


class TestValidateEmail:
    """Test email validation"""

    def test_valid_email(self):
        assert validate_email("user@example.com") == "user@example.com"

    def test_valid_email_with_dots(self):
        assert validate_email("first.last@example.co.uk") == "first.last@example.co.uk"

    def test_valid_email_with_plus(self):
        assert validate_email("user+tag@example.com") == "user+tag@example.com"

    def test_valid_email_strip_whitespace(self):
        assert validate_email("  user@test.com  ") == "user@test.com"

    def test_invalid_email_no_at(self):
        with pytest.raises(ValidationError, match="Invalid email"):
            validate_email("userexample.com")

    def test_invalid_email_no_domain(self):
        with pytest.raises(ValidationError, match="Invalid email"):
            validate_email("user@")

    def test_invalid_email_no_tld(self):
        with pytest.raises(ValidationError, match="Invalid email"):
            validate_email("user@example")

    def test_empty_email(self):
        with pytest.raises(ValidationError, match="Invalid email"):
            validate_email("")


class TestValidateNotEmpty:
    """Test not-empty validation"""

    def test_valid_string(self):
        assert validate_not_empty("hello", "field") == "hello"

    def test_strips_whitespace(self):
        assert validate_not_empty("  hello  ", "field") == "hello"

    def test_empty_string(self):
        with pytest.raises(ValidationError, match="field cannot be empty"):
            validate_not_empty("", "field")

    def test_whitespace_only(self):
        with pytest.raises(ValidationError, match="field cannot be empty"):
            validate_not_empty("   ", "field")

    def test_nan_string(self):
        with pytest.raises(ValidationError, match="cannot be empty"):
            validate_not_empty("nan", "field")

    def test_nan_uppercase(self):
        with pytest.raises(ValidationError, match="cannot be empty"):
            validate_not_empty("NaN", "field")

    def test_converts_non_string(self):
        assert validate_not_empty(123, "field") == "123"


class TestValidatePositiveInt:
    """Test positive integer validation"""

    def test_valid_int(self):
        assert validate_positive_int(5, "field") == 5

    def test_valid_string_int(self):
        assert validate_positive_int("10", "field") == 10

    def test_valid_float_rounds_down(self):
        assert validate_positive_int(3.9, "field") == 3

    def test_valid_string_float(self):
        assert validate_positive_int("7.5", "field") == 7

    def test_zero_raises(self):
        with pytest.raises(ValidationError, match="positive integer"):
            validate_positive_int(0, "field")

    def test_negative_raises(self):
        with pytest.raises(ValidationError, match="positive integer"):
            validate_positive_int(-1, "field")

    def test_non_numeric_raises(self):
        with pytest.raises(ValidationError, match="positive integer"):
            validate_positive_int("abc", "field")

    def test_none_raises(self):
        with pytest.raises(ValidationError, match="positive integer"):
            validate_positive_int(None, "field")


class TestValidateBoolean:
    """Test boolean parsing"""

    @pytest.mark.parametrize("value", [True, "true", "True", "1", "ja", "Ja", "yes", "Yes", "y", "Y"])
    def test_truthy_values(self, value):
        assert validate_boolean(value) is True

    @pytest.mark.parametrize("value", [False, "false", "False", "0", "nein", "Nein", "no", "No", "n", "N"])
    def test_falsy_values(self, value):
        assert validate_boolean(value) is False

    def test_invalid_value(self):
        with pytest.raises(ValidationError, match="Cannot parse boolean"):
            validate_boolean("maybe")

    def test_whitespace_handling(self):
        assert validate_boolean("  true  ") is True
