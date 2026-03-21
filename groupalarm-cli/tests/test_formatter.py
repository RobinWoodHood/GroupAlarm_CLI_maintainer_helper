"""Tests for UI formatter module"""

import pandas as pd
from rich.table import Table

from groupalarm_cli.ui.formatter import (
    dataframe_to_table,
    print_header,
    print_success,
    print_error,
    print_warning,
    print_info,
    print_dataframe,
    print_json,
)


class TestDataframeToTable:
    """Test DataFrame to Rich Table conversion"""

    def test_basic_conversion(self, sample_users_df):
        table = dataframe_to_table(sample_users_df)
        assert isinstance(table, Table)

    def test_with_title(self, sample_users_df):
        table = dataframe_to_table(sample_users_df, title="Users")
        assert table.title == "Users"

    def test_column_count_matches(self, sample_users_df):
        table = dataframe_to_table(sample_users_df)
        assert len(table.columns) == len(sample_users_df.columns)

    def test_row_limiting(self):
        df = pd.DataFrame({"a": range(20), "b": range(20)})
        table = dataframe_to_table(df, max_rows=5)
        # 5 data rows + 1 "..." row for truncation
        assert table.row_count == 6

    def test_no_truncation_for_small_df(self):
        df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
        table = dataframe_to_table(df, max_rows=10)
        assert table.row_count == 2

    def test_empty_dataframe(self):
        df = pd.DataFrame(columns=["a", "b"])
        table = dataframe_to_table(df)
        assert table.row_count == 0


class TestPrintFunctions:
    """Test print functions don't raise errors"""

    def test_print_header(self, capsys):
        print_header("Test Title")
        # Should not raise

    def test_print_header_with_subtitle(self, capsys):
        print_header("Test Title", subtitle="Sub")
        # Should not raise

    def test_print_success(self, capsys):
        print_success("Success message")

    def test_print_error(self, capsys):
        print_error("Error message")

    def test_print_warning(self, capsys):
        print_warning("Warning message")

    def test_print_info(self, capsys):
        print_info("Info message")

    def test_print_dataframe(self, sample_users_df, capsys):
        print_dataframe(sample_users_df, title="Test")

    def test_print_json(self, capsys):
        print_json({"key": "value", "num": 42})

    def test_print_json_with_title(self, capsys):
        print_json({"key": "value"}, title="Data")
