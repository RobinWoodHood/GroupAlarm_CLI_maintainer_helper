"""Tests for config manager"""

import pytest
from pathlib import Path
from groupalarm_cli.config.config_manager import ConfigManager, reset_config, ConfigError


class TestConfigManager:
    """Test ConfigManager functionality"""

    def test_load_config(self, temp_config_dir):
        """Test loading configuration from files"""
        reset_config()
        config = ConfigManager(config_dir=str(temp_config_dir))
        
        assert config.get_api_key() == "test_token_abc123"
        assert config.get_api_url() == "https://app.groupalarm.com/api/v1"

    def test_get_organizations(self, temp_config_dir):
        """Test getting organizations"""
        reset_config()
        config = ConfigManager(config_dir=str(temp_config_dir))
        
        orgs = config.get_organizations()
        assert "test_org" in orgs
        assert orgs["test_org"]["id"] == 12345

    def test_get_organization_id(self, temp_config_dir):
        """Test getting organization ID"""
        reset_config()
        config = ConfigManager(config_dir=str(temp_config_dir))
        
        org_id = config.get_organization_id("test_org")
        assert org_id == 12345

    def test_get_timeout(self, temp_config_dir):
        """Test getting timeout setting"""
        reset_config()
        config = ConfigManager(config_dir=str(temp_config_dir))
        
        timeout = config.get_timeout()
        assert timeout == 30

    def test_get_rate_limit_delay(self, temp_config_dir):
        """Test getting rate limit delay"""
        reset_config()
        config = ConfigManager(config_dir=str(temp_config_dir))
        
        delay = config.get_rate_limit_delay()
        assert delay == 0.5

    def test_missing_api_key_error(self, tmp_path):
        """Test error when API key is missing"""
        reset_config()
        config_dir = tmp_path / "config"
        config_dir.mkdir()
        
        # Create .env without API key
        env_file = config_dir / ".env"
        env_file.write_text("LOG_LEVEL=INFO\n")
        
        # Create config.yaml
        config_file = config_dir / "config.yaml"
        config_file.write_text("organizations:\n  test:\n    id: 123\n    name: Test\n")
        
        with pytest.raises(ConfigError, match="GROUPALARM_API_KEY"):
            ConfigManager(config_dir=str(config_dir))

    def test_missing_config_file_error(self, tmp_path):
        """Test error when config.yaml is missing"""
        reset_config()
        config_dir = tmp_path / "config"
        config_dir.mkdir()
        
        # Create .env
        env_file = config_dir / ".env"
        env_file.write_text("GROUPALARM_API_KEY=test_key\n")
        
        # Don't create config.yaml
        
        with pytest.raises(ConfigError, match="Config file not found"):
            ConfigManager(config_dir=str(config_dir))

    def test_config_dict_output(self, temp_config_dir):
        """Test config to_dict() output"""
        reset_config()
        config = ConfigManager(config_dir=str(temp_config_dir))
        
        config_dict = config.to_dict()
        assert "api_url" in config_dict
        assert "organizations" in config_dict
        assert "***" in config_dict["api_key"]  # Should be masked
