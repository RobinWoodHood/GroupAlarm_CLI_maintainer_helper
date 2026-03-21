"""Tests for GroupAlarmCLI main module (dry, no API calls)"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from collections import defaultdict
import pandas as pd

from groupalarm_cli.main import GroupAlarmCLI


def _mock_config():
    """Create a mock ConfigManager"""
    config = Mock()
    config.get_log_level.return_value = Mock(value="INFO")
    config.get_export_dir.return_value = Mock()
    config.get_organizations.return_value = {
        "test": {"id": 123, "name": "Test Org", "enabled": True}
    }
    return config


@pytest.fixture
def cli_instance():
    """Create a CLI instance with mocked config"""
    with patch("groupalarm_cli.main.config_manager.get_config") as mock_get_config, \
         patch("groupalarm_cli.main.setup_logging"), \
         patch("groupalarm_cli.main.get_logger") as mock_logger:
        mock_get_config.return_value = _mock_config()
        mock_logger.return_value = Mock()
        cli = GroupAlarmCLI(config_dir="/fake")
        yield cli


class TestGroupAlarmCLIInit:
    """Test CLI initialization"""

    @patch("groupalarm_cli.main.config_manager.get_config")
    @patch("groupalarm_cli.main.setup_logging")
    @patch("groupalarm_cli.main.get_logger")
    def test_successful_init(self, mock_logger, mock_setup, mock_get_config):
        mock_get_config.return_value = _mock_config()
        mock_logger.return_value = Mock()
        cli = GroupAlarmCLI(config_dir="/fake")
        assert cli.config is not None

    @patch("groupalarm_cli.main.config_manager.get_config")
    @patch("groupalarm_cli.main.print_error")
    def test_init_config_error_exits(self, mock_print_err, mock_get_config):
        mock_get_config.side_effect = Exception("bad config")
        with pytest.raises(SystemExit):
            GroupAlarmCLI(config_dir="/bad")
        mock_print_err.assert_called_once()


class TestInitializeApi:
    """Test API client initialization"""

    def test_returns_four_objects(self, cli_instance):
        with patch("groupalarm_cli.main.GroupAlarmClient"), \
             patch("groupalarm_cli.main.UserAPI"), \
             patch("groupalarm_cli.main.LabelAPI"), \
             patch("groupalarm_cli.main.UnitAPI"):
            result = cli_instance.initialize_api()
            assert len(result) == 4


class TestExportUsersWithLabels:
    """Test _export_users_with_labels logic"""

    def test_builds_label_mapping_correctly(self, cli_instance, tmp_path):
        users_api = Mock()
        users_api.get_all_users.return_value = pd.DataFrame({
            "id": [1, 2],
            "name": ["John", "Jane"],
            "surname": ["Doe", "Smith"],
            "email": ["j@t.com", "s@t.com"],
        })

        labels_api = Mock()
        labels_api.get_all_labels.return_value = pd.DataFrame({
            "id": [101, 102],
            "name": ["Admin", "User"],
            "assignees": [[1], [1, 2]],
        })

        cli_instance.config.get_export_dir.return_value = tmp_path

        cli_instance._export_users_with_labels(123, users_api, labels_api)

        # Verify export was called
        # Check export file was created in tmp_path
        csv_files = list(tmp_path.glob("*.csv"))
        assert len(csv_files) == 1

    def test_handles_empty_users(self, cli_instance):
        users_api = Mock()
        users_api.get_all_users.return_value = pd.DataFrame()

        labels_api = Mock()

        with patch("groupalarm_cli.main.print_warning") as mock_warn:
            cli_instance._export_users_with_labels(123, users_api, labels_api)
            mock_warn.assert_called_once()


class TestExportLabels:
    """Test _export_labels logic"""

    def test_exports_labels_csv(self, cli_instance, tmp_path):
        labels_api = Mock()
        labels_api.get_all_labels.return_value = pd.DataFrame({
            "id": [1, 2],
            "name": ["Admin", "User"],
            "description": ["Admin Label", "User Label"],
            "color": ["#FF0000", "#00FF00"],
            "priority": [1, 2],
            "assigned_users_count": [5, 10],
            "assignees": [[1], [2]],
        })

        cli_instance.config.get_export_dir.return_value = tmp_path

        cli_instance._export_labels(123, labels_api)

        csv_files = list(tmp_path.glob("*.csv"))
        assert len(csv_files) == 1

    def test_handles_empty_labels(self, cli_instance):
        labels_api = Mock()
        labels_api.get_all_labels.return_value = pd.DataFrame()

        with patch("groupalarm_cli.main.print_warning") as mock_warn:
            cli_instance._export_labels(123, labels_api)
            mock_warn.assert_called_once()


class TestExportUnits:
    """Test _export_units logic"""

    def test_exports_units_json(self, cli_instance, tmp_path):
        units_api = Mock()
        units_df = pd.DataFrame({
            "id": [1],
            "name": ["Unit A"],
            "shortname": ["UA"],
            "description": ["Desc"],
            "categoryID": [1],
            "isLocked": [False],
            "unitParts": [[{"labelName": "Admin", "amount": 3}]],
        })
        units_api.get_all_units.return_value = units_df
        units_api.enrich_units_with_label_names.return_value = units_df

        labels_api = Mock()

        cli_instance.config.get_export_dir.return_value = tmp_path

        cli_instance._export_units(123, units_api, labels_api)

        json_files = list(tmp_path.glob("*.json"))
        assert len(json_files) == 1

    def test_handles_empty_units(self, cli_instance):
        units_api = Mock()
        units_api.get_all_units.return_value = pd.DataFrame()

        labels_api = Mock()

        with patch("groupalarm_cli.main.print_warning") as mock_warn:
            cli_instance._export_units(123, units_api, labels_api)
            mock_warn.assert_called_once()


class TestExportAll:
    """Test _export_all delegates correctly"""

    def test_calls_all_three_exports(self, cli_instance):
        with patch.object(cli_instance, "_export_users_with_labels") as m1, \
             patch.object(cli_instance, "_export_labels") as m2, \
             patch.object(cli_instance, "_export_units") as m3:
            cli_instance._export_all(123, Mock(), Mock(), Mock())
            m1.assert_called_once()
            m2.assert_called_once()
            m3.assert_called_once()


class TestRunLoop:
    """Test the main run loop with mocked interactive prompts"""

    def test_run_no_org_selected(self, cli_instance):
        with patch("groupalarm_cli.main.print_header"), \
             patch("groupalarm_cli.main.select_organization", return_value=(None, None)), \
             patch("groupalarm_cli.main.print_warning") as mock_warn:
            cli_instance.run()
            mock_warn.assert_called()

    def test_run_no_action_selected(self, cli_instance):
        with patch("groupalarm_cli.main.print_header"), \
             patch("groupalarm_cli.main.select_organization", return_value=("test", {"id": 123, "name": "T"})), \
             patch("groupalarm_cli.main.print_success"), \
             patch("groupalarm_cli.main.select_action", return_value=None), \
             patch("groupalarm_cli.main.print_warning") as mock_warn:
            cli_instance.run()
            mock_warn.assert_called()

    def test_run_dispatches_export_labels(self, cli_instance):
        with patch("groupalarm_cli.main.print_header"), \
             patch("groupalarm_cli.main.select_organization", return_value=("test", {"id": 123, "name": "T"})), \
             patch("groupalarm_cli.main.print_success"), \
             patch("groupalarm_cli.main.select_action", return_value="export_labels"), \
             patch.object(cli_instance, "initialize_api", return_value=(Mock(), Mock(), Mock(), Mock())), \
             patch.object(cli_instance, "_export_labels") as mock_export:
            cli_instance.run()
            mock_export.assert_called_once()

    def test_run_handles_keyboard_interrupt(self, cli_instance):
        with patch("groupalarm_cli.main.print_header", side_effect=KeyboardInterrupt), \
             patch("groupalarm_cli.main.print_warning"):
            # Should not raise
            cli_instance.run()
