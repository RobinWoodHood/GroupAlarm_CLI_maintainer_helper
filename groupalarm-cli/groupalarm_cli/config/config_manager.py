"""Configuration manager for loading and managing config from .env and YAML files"""

import os
import logging
from pathlib import Path
from typing import Dict, Any, Optional
import yaml
from dotenv import load_dotenv

from groupalarm_cli.config.constants import LogLevel


class ConfigError(Exception):
    """Configuration-related errors"""
    pass


class ConfigManager:
    """Manages configuration from .env and config.yaml files"""

    def __init__(self, config_dir: Optional[str] = None, env_file: Optional[str] = None):
        """
        Initialize ConfigManager.
        
        Args:
            config_dir: Path to config directory (defaults to package's config directory)
            env_file: Path to .env file (defaults to config_dir/.env)
        """
        # If no config_dir provided, find it relative to the package
        if config_dir is None:
            package_dir = Path(__file__).parent.parent.parent  # groupalarm-cli directory
            config_dir = str(package_dir / "config")
        
        self.config_dir = Path(config_dir)
        self.env_file = Path(env_file or self.config_dir / ".env")
        self.yaml_file = self.config_dir / "config.yaml"
        
        self._config: Dict[str, Any] = {}
        self._logger = logging.getLogger(__name__)
        
        # Load configuration
        self._load_env()
        self._load_yaml()
        self._validate()

    def _load_env(self) -> None:
        """Load environment variables from .env file"""
        if self.env_file.exists():
            load_dotenv(self.env_file)
            self._logger.debug(f"Loaded .env from {self.env_file}")
        else:
            self._logger.debug(f".env file not found at {self.env_file}. Using system environment variables.")

    def _load_yaml(self) -> None:
        """Load configuration from YAML file"""
        if not self.yaml_file.exists():
            raise ConfigError(f"Config file not found: {self.yaml_file}")
        
        try:
            with open(self.yaml_file, "r", encoding="utf-8") as f:
                self._config = yaml.safe_load(f) or {}
                self._logger.debug(f"Loaded config from {self.yaml_file}")
        except yaml.YAMLError as e:
            raise ConfigError(f"Invalid YAML in {self.yaml_file}: {str(e)}")
        except Exception as e:
            raise ConfigError(f"Error reading {self.yaml_file}: {str(e)}")

    def _validate(self) -> None:
        """Validate required configuration"""
        api_key = self.get_api_key()
        if not api_key:
            raise ConfigError(
                "GROUPALARM_API_KEY not found in environment variables. "
                "Please set it in .env file or as environment variable."
            )

    def get_api_key(self) -> str:
        """Get API key from environment"""
        return os.getenv("GROUPALARM_API_KEY", "").strip()

    def get_api_url(self) -> str:
        """Get API base URL from environment"""
        return os.getenv(
            "GROUPALARM_API_URL",
            "https://app.groupalarm.com/api/v1"
        ).strip()

    def get_log_level(self) -> LogLevel:
        """Get logging level from environment"""
        level_str = os.getenv("LOG_LEVEL", "INFO").upper()
        try:
            return LogLevel[level_str]
        except KeyError:
            return LogLevel.INFO

    def get_export_dir(self) -> Path:
        """Get export directory from environment"""
        export_dir = os.getenv("EXPORT_DIR", ".").strip()
        path = Path(export_dir)
        path.mkdir(parents=True, exist_ok=True)
        return path

    def get_organizations(self) -> Dict[str, Dict[str, Any]]:
        """Get organizations from config"""
        orgs = self._config.get("organizations", {})
        if not orgs:
            raise ConfigError("No organizations found in config.yaml")
        
        # Filter to enabled organizations
        enabled_orgs = {
            key: org for key, org in orgs.items()
            if org.get("enabled", True)
        }
        
        if not enabled_orgs:
            raise ConfigError("No enabled organizations found in config.yaml")
        
        return enabled_orgs

    def get_organization(self, org_key: str) -> Dict[str, Any]:
        """
        Get specific organization by key.
        
        Args:
            org_key: Organization key from config.yaml
            
        Returns:
            Organization configuration dict
            
        Raises:
            ConfigError: If organization not found
        """
        orgs = self._config.get("organizations", {})
        if org_key not in orgs:
            raise ConfigError(f"Organization '{org_key}' not found in config.yaml")
        
        org = orgs[org_key]
        if not org.get("enabled", True):
            raise ConfigError(f"Organization '{org_key}' is disabled in config.yaml")
        
        return org

    def get_organization_id(self, org_key: str) -> int:
        """Get organization ID by key"""
        org = self.get_organization(org_key)
        org_id = org.get("id")
        if org_id is None:
            raise ConfigError(f"Organization '{org_key}' has no ID configured")
        return int(org_id)

    def get_organization_name(self, org_key: str) -> str:
        """Get organization name by key"""
        org = self.get_organization(org_key)
        return org.get("name", org_key)

    def get_api_config(self) -> Dict[str, Any]:
        """Get API configuration (timeout, rate limiting, etc.)"""
        return self._config.get("api", {})

    def get_export_config(self) -> Dict[str, Any]:
        """Get export configuration"""
        return self._config.get("export", {})

    def get_timeout(self) -> int:
        """Get API timeout in seconds"""
        return self.get_api_config().get("timeout", 30)

    def get_rate_limit_delay(self) -> float:
        """Get rate limit delay between requests in seconds"""
        return self.get_api_config().get("rate_limit_delay", 0.5)

    def get_max_retries(self) -> int:
        """Get maximum number of API retries"""
        return self.get_api_config().get("max_retries", 3)

    def to_dict(self) -> Dict[str, Any]:
        """Return full configuration as dictionary"""
        return {
            "api_url": self.get_api_url(),
            "api_key": "***" + self.get_api_key()[-4:],  # Masked for security
            "log_level": self.get_log_level().value,
            "organizations": self.get_organizations(),
            "api": self.get_api_config(),
            "export": self.get_export_config(),
        }


# Global config instance
_config_instance: Optional[ConfigManager] = None


def get_config(config_dir: Optional[str] = None) -> ConfigManager:
    """
    Get or create global ConfigManager instance.
    
    Args:
        config_dir: Path to config directory (only used on first call)
        
    Returns:
        ConfigManager instance
    """
    global _config_instance
    if _config_instance is None:
        _config_instance = ConfigManager(config_dir=config_dir)
    return _config_instance


def reset_config() -> None:
    """Reset global config instance (useful for testing)"""
    global _config_instance
    _config_instance = None
