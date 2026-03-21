"""Pytest configuration and shared fixtures"""

import pytest
import os
from pathlib import Path
from unittest.mock import Mock, MagicMock, patch
import pandas as pd


@pytest.fixture(autouse=True)
def clean_env():
    """Clean environment variables before each test"""
    original_env = os.environ.copy()
    # Remove any GroupAlarm-related env vars
    for key in list(os.environ.keys()):
        if 'GROUPALARM' in key or 'EXPORT_DIR' in key or 'LOG_LEVEL' in key:
            del os.environ[key]
    
    yield
    
    # Restore original env
    os.environ.clear()
    os.environ.update(original_env)


@pytest.fixture
def temp_config_dir(tmp_path):
    """Create temporary config directory with sample files"""
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    
    # Create .env file
    env_file = config_dir / ".env"
    env_file.write_text(
        "GROUPALARM_API_URL=https://app.groupalarm.com/api/v1\n"
        "GROUPALARM_API_KEY=test_token_abc123\n"
        "LOG_LEVEL=DEBUG\n"
    )
    
    # Create config.yaml
    config_file = config_dir / "config.yaml"
    config_file.write_text(
        """
organizations:
  test_org:
    id: 12345
    name: "Test Organization"
    description: "Test"
    enabled: true

api:
  timeout: 30
  rate_limit_delay: 0.5
  max_retries: 3

export:
  default_format: csv
  encoding: utf-8-sig
"""
    )
    
    return config_dir


@pytest.fixture
def mock_response():
    """Create mock HTTP response"""
    response = Mock()
    response.status_code = 200
    response.text = ""
    response.json.return_value = []
    return response


@pytest.fixture
def sample_users_df():
    """Create sample users DataFrame"""
    return pd.DataFrame({
        "id": [1, 2, 3],
        "name": ["John", "Jane", "Bob"],
        "surname": ["Doe", "Smith", "Wilson"],
        "email": ["john@test.com", "jane@test.com", "bob@test.com"],
    })


@pytest.fixture
def sample_labels_df():
    """Create sample labels DataFrame"""
    return pd.DataFrame({
        "id": [101, 102, 103],
        "name": ["Admin", "User", "Guest"],
        "description": ["Administrator", "Regular User", "Guest User"],
        "color": ["#FF0000", "#00FF00", "#0000FF"],
        "priority": [1, 2, 3],
        "assignees": [[1, 2], [2, 3], [3]],
        "assigned_users_count": [2, 2, 1],
    })


@pytest.fixture
def sample_units_df():
    """Create sample units DataFrame"""
    return pd.DataFrame({
        "id": [201, 202, 203],
        "name": ["Unit A", "Unit B", "Unit C"],
        "description": ["First Unit", "Second Unit", "Third Unit"],
        "shortname": ["UA", "UB", "UC"],
        "categoryID": [1, 2, 1],
        "status": ["active", "active", "inactive"],
        "isLocked": [False, True, False],
        "labelIDs": [[101, 102], [102], [103]],
    })
