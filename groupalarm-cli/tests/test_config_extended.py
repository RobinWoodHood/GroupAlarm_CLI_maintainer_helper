"""Extended tests for config manager"""

import os
import pytest
from pathlib import Path

from groupalarm_cli.config.config_manager import ConfigManager, reset_config, ConfigError
from groupalarm_cli.config.constants import LogLevel


class TestConfigManagerYamlLoading:
    """Test YAML loading edge cases"""

    def test_invalid_yaml_raises_config_error(self, tmp_path):
        reset_config()
        config_dir = tmp_path / "config"
        config_dir.mkdir()

        env_file = config_dir / ".env"
        env_file.write_text("GROUPALARM_API_KEY=test_key\n")

        config_file = config_dir / "config.yaml"
        config_file.write_text("organizations:\n  bad:\n    - broken: [yaml\n")

        with pytest.raises(ConfigError, match="Invalid YAML"):
            ConfigManager(config_dir=str(config_dir))


class TestConfigManagerLogLevel:
    """Test log level parsing"""

    def test_default_log_level(self, temp_config_dir):
        reset_config()
        os.environ.pop("LOG_LEVEL", None)
        config = ConfigManager(config_dir=str(temp_config_dir))
        # .env sets LOG_LEVEL=DEBUG
        assert config.get_log_level() == LogLevel.DEBUG

    def test_invalid_log_level_defaults_to_info(self, temp_config_dir):
        reset_config()
        os.environ["LOG_LEVEL"] = "INVALID"
        config = ConfigManager(config_dir=str(temp_config_dir))
        assert config.get_log_level() == LogLevel.INFO


class TestConfigManagerExportDir:
    """Test export directory management"""

    def test_default_export_dir(self, temp_config_dir):
        reset_config()
        config = ConfigManager(config_dir=str(temp_config_dir))
        export_dir = config.get_export_dir()
        assert isinstance(export_dir, Path)
        assert export_dir.exists()

    def test_custom_export_dir(self, temp_config_dir, tmp_path):
        reset_config()
        custom_dir = tmp_path / "my_exports"
        os.environ["EXPORT_DIR"] = str(custom_dir)
        config = ConfigManager(config_dir=str(temp_config_dir))
        export_dir = config.get_export_dir()
        assert export_dir == custom_dir
        assert export_dir.exists()


class TestConfigManagerOrganizations:
    """Test organization-related methods"""

    def test_get_organization(self, temp_config_dir):
        reset_config()
        config = ConfigManager(config_dir=str(temp_config_dir))
        org = config.get_organization("test_org")
        assert org["id"] == 12345
        assert org["name"] == "Test Organization"

    def test_get_nonexistent_org_raises(self, temp_config_dir):
        reset_config()
        config = ConfigManager(config_dir=str(temp_config_dir))
        with pytest.raises(ConfigError, match="not found"):
            config.get_organization("nonexistent")

    def test_disabled_org_raises(self, tmp_path):
        reset_config()
        config_dir = tmp_path / "config"
        config_dir.mkdir()
        env_file = config_dir / ".env"
        env_file.write_text("GROUPALARM_API_KEY=test_key\n")
        config_file = config_dir / "config.yaml"
        config_file.write_text(
            "organizations:\n"
            "  disabled_org:\n"
            "    id: 999\n"
            "    name: Disabled\n"
            "    enabled: false\n"
        )
        config = ConfigManager(config_dir=str(config_dir))
        with pytest.raises(ConfigError, match="disabled"):
            config.get_organization("disabled_org")

    def test_get_organization_name(self, temp_config_dir):
        reset_config()
        config = ConfigManager(config_dir=str(temp_config_dir))
        name = config.get_organization_name("test_org")
        assert name == "Test Organization"

    def test_no_orgs_raises(self, tmp_path):
        reset_config()
        config_dir = tmp_path / "config"
        config_dir.mkdir()
        env_file = config_dir / ".env"
        env_file.write_text("GROUPALARM_API_KEY=test_key\n")
        config_file = config_dir / "config.yaml"
        config_file.write_text("organizations: {}\n")
        config = ConfigManager(config_dir=str(config_dir))
        with pytest.raises(ConfigError, match="No organizations"):
            config.get_organizations()


class TestConfigManagerApiExport:
    """Test API and export config retrieval"""

    def test_get_api_config(self, temp_config_dir):
        reset_config()
        config = ConfigManager(config_dir=str(temp_config_dir))
        api_conf = config.get_api_config()
        assert api_conf["timeout"] == 30
        assert api_conf["rate_limit_delay"] == 0.5

    def test_get_export_config(self, temp_config_dir):
        reset_config()
        config = ConfigManager(config_dir=str(temp_config_dir))
        export_conf = config.get_export_config()
        assert export_conf["default_format"] == "csv"

    def test_get_max_retries(self, temp_config_dir):
        reset_config()
        config = ConfigManager(config_dir=str(temp_config_dir))
        assert config.get_max_retries() == 3


class TestConfigManagerToDict:
    """Test to_dict output"""

    def test_api_key_masked(self, temp_config_dir):
        reset_config()
        config = ConfigManager(config_dir=str(temp_config_dir))
        d = config.to_dict()
        assert d["api_key"].startswith("***")
        assert d["api_key"].endswith("c123")

    def test_contains_all_sections(self, temp_config_dir):
        reset_config()
        config = ConfigManager(config_dir=str(temp_config_dir))
        d = config.to_dict()
        assert "api_url" in d
        assert "organizations" in d
        assert "api" in d
        assert "export" in d
        assert "log_level" in d
