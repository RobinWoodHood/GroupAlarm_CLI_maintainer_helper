"""Tests for UI menus module (mocking questionary prompts)"""

import pytest
from unittest.mock import Mock, patch

from groupalarm_cli.ui.menus import (
    select_organization,
    select_organizations_multi,
    select_action,
    confirm_action,
    input_text,
    input_file_path,
    select_export_format,
)


def _mock_config():
    config = Mock()
    config.get_organizations.return_value = {
        "org1": {"id": 1, "name": "Org One"},
        "org2": {"id": 2, "name": "Org Two"},
    }
    return config


class TestSelectOrganization:
    """Test organization selection menu"""

    @patch("groupalarm_cli.ui.menus.questionary.select")
    def test_returns_selected_org(self, mock_select):
        mock_select.return_value.ask.return_value = "org1"
        config = _mock_config()
        key, data = select_organization(config)
        assert key == "org1"
        assert data["id"] == 1

    @patch("groupalarm_cli.ui.menus.questionary.select")
    def test_returns_none_on_cancel(self, mock_select):
        mock_select.return_value.ask.return_value = None
        config = _mock_config()
        key, data = select_organization(config)
        assert key is None
        assert data is None


class TestSelectOrganizationsMulti:
    """Test multi-select organization menu"""

    @patch("groupalarm_cli.ui.menus.questionary.checkbox")
    def test_returns_selected_orgs(self, mock_checkbox):
        mock_checkbox.return_value.ask.return_value = ["org1", "org2"]
        config = _mock_config()
        result = select_organizations_multi(config)
        assert len(result) == 2
        assert result[0][0] == "org1"
        assert result[1][0] == "org2"

    @patch("groupalarm_cli.ui.menus.questionary.checkbox")
    def test_returns_empty_on_cancel(self, mock_checkbox):
        mock_checkbox.return_value.ask.return_value = None
        config = _mock_config()
        result = select_organizations_multi(config)
        assert result == []


class TestSelectAction:
    """Test action selection menu"""

    @patch("groupalarm_cli.ui.menus.questionary.select")
    def test_returns_action(self, mock_select):
        mock_select.return_value.ask.return_value = "export_labels"
        assert select_action() == "export_labels"

    @patch("groupalarm_cli.ui.menus.questionary.select")
    def test_returns_none_on_cancel(self, mock_select):
        mock_select.return_value.ask.return_value = None
        assert select_action() is None


class TestConfirmAction:
    """Test confirmation prompt"""

    @patch("groupalarm_cli.ui.menus.questionary.confirm")
    def test_returns_true(self, mock_confirm):
        mock_confirm.return_value.ask.return_value = True
        assert confirm_action("Sure?") is True

    @patch("groupalarm_cli.ui.menus.questionary.confirm")
    def test_returns_false(self, mock_confirm):
        mock_confirm.return_value.ask.return_value = False
        assert confirm_action() is False


class TestInputText:
    """Test text input prompt"""

    @patch("groupalarm_cli.ui.menus.questionary.text")
    def test_returns_input(self, mock_text):
        mock_text.return_value.ask.return_value = "hello"
        assert input_text("Enter:") == "hello"

    @patch("groupalarm_cli.ui.menus.questionary.text")
    def test_returns_none_on_cancel(self, mock_text):
        mock_text.return_value.ask.return_value = None
        assert input_text("Enter:") is None

    @patch("groupalarm_cli.ui.menus.questionary.text")
    def test_with_default(self, mock_text):
        mock_text.return_value.ask.return_value = "default_val"
        result = input_text("Enter:", default="default_val")
        assert result == "default_val"


class TestInputFilePath:
    """Test file path input"""

    @patch("groupalarm_cli.ui.menus.questionary.text")
    def test_returns_path(self, mock_text):
        mock_text.return_value.ask.return_value = "/path/to/file.csv"
        result = input_file_path()
        assert result == "/path/to/file.csv"


class TestSelectExportFormat:
    """Test export format selection"""

    @patch("groupalarm_cli.ui.menus.questionary.select")
    def test_returns_csv(self, mock_select):
        mock_select.return_value.ask.return_value = "csv"
        assert select_export_format() == "csv"

    @patch("groupalarm_cli.ui.menus.questionary.select")
    def test_returns_json(self, mock_select):
        mock_select.return_value.ask.return_value = "json"
        assert select_export_format() == "json"

    @patch("groupalarm_cli.ui.menus.questionary.select")
    def test_returns_both(self, mock_select):
        mock_select.return_value.ask.return_value = "both"
        assert select_export_format() == "both"

    @patch("groupalarm_cli.ui.menus.questionary.select")
    def test_returns_none_on_cancel(self, mock_select):
        mock_select.return_value.ask.return_value = None
        assert select_export_format() is None
