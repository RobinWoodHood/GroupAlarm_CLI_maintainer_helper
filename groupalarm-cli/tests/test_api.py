"""Tests for API modules"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import pandas as pd
from groupalarm_cli.api.client import GroupAlarmClient
from groupalarm_cli.api.users import UserAPI
from groupalarm_cli.api.labels import LabelAPI
from groupalarm_cli.api.units import UnitAPI
from groupalarm_cli.api.exceptions import GroupAlarmAPIError, ValidationError


class TestGroupAlarmClient:
    """Test API Client"""

    def test_client_initialization(self):
        """Test client initialization"""
        config = Mock()
        config.get_api_url.return_value = "https://api.test.com"
        config.get_api_key.return_value = "test_key"
        config.get_timeout.return_value = 30
        config.get_rate_limit_delay.return_value = 0.5
        config.get_max_retries.return_value = 3
        
        client = GroupAlarmClient(config)
        
        assert client.base_url == "https://api.test.com"
        assert client.api_key == "test_key"
        assert client.timeout == 30

    @patch("groupalarm_cli.api.client.requests.get")
    def test_get_request(self, mock_get):
        """Test GET request"""
        config = Mock()
        config.get_api_url.return_value = "https://api.test.com"
        config.get_api_key.return_value = "test_key"
        config.get_timeout.return_value = 30
        config.get_rate_limit_delay.return_value = 0.1
        config.get_max_retries.return_value = 3
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"data": "test"}
        mock_get.return_value = mock_response
        
        client = GroupAlarmClient(config)
        result = client.get("/endpoint", params={"id": 123})
        
        assert result == {"data": "test"}
        mock_get.assert_called_once()

    @patch("groupalarm_cli.api.client.requests.post")
    def test_post_request(self, mock_post):
        """Test POST request"""
        config = Mock()
        config.get_api_url.return_value = "https://api.test.com"
        config.get_api_key.return_value = "test_key"
        config.get_timeout.return_value = 30
        config.get_rate_limit_delay.return_value = 0.1
        config.get_max_retries.return_value = 3
        
        mock_response = Mock()
        mock_response.status_code = 201
        mock_response.json.return_value = {"id": 1, "name": "Created"}
        mock_post.return_value = mock_response
        
        client = GroupAlarmClient(config)
        result = client.post("/endpoint", json_data={"name": "test"})
        
        assert result == {"id": 1, "name": "Created"}
        mock_post.assert_called_once()


class TestUserAPI:
    """Test User API"""

    def test_get_all_users(self, sample_users_df):
        """Test getting all users"""
        client = Mock()
        client.get.return_value = sample_users_df.to_dict("records")
        
        users_api = UserAPI(client)
        result = users_api.get_all_users(org_id=123)
        
        assert len(result) == 3
        assert result.iloc[0]["name"] == "John"

    def test_get_user_gsm_numbers(self):
        """Test getting GSM numbers"""
        client = Mock()
        client.get.return_value = [
            {"gsm": [1, 2, 3, 4, 5, 6, 7, 8, 9, 0], "name": "Mobile 1"},
            {"gsm": "+1234567890", "name": "Mobile 2"},
        ]
        
        users_api = UserAPI(client)
        result = users_api.get_user_gsm_numbers(org_id=123, user_id=1)
        
        assert len(result) == 2
        assert result.iloc[0]["gsm"] == "1234567890"


class TestLabelAPI:
    """Test Label API"""

    def test_label_exists(self, sample_labels_df):
        """Test checking if label exists"""
        client = Mock()
        client.get.return_value = sample_labels_df.to_dict("records")
        
        labels_api = LabelAPI(client)
        
        assert labels_api.label_exists(org_id=123, label_name="Admin") is True
        assert labels_api.label_exists(org_id=123, label_name="Unknown") is False

    def test_get_label_id_by_name(self, sample_labels_df):
        """Test getting label ID by name"""
        client = Mock()
        client.get.return_value = sample_labels_df.to_dict("records")
        
        labels_api = LabelAPI(client)
        label_id = labels_api.get_label_id_by_name(org_id=123, label_name="Admin")
        
        assert label_id == 101

    def test_create_label(self):
        """Test creating a label"""
        client = Mock()
        # Mock should return empty DataFrame, not empty list
        import pandas as pd
        client.get.return_value = pd.DataFrame(columns=["id", "name", "assignees"])
        client.post.return_value = {"id": 999, "name": "New Label"}
        
        labels_api = LabelAPI(client)
        result = labels_api.create_label(
            org_id=123,
            name="New Label",
            color="#FF0000",
            description="Test"
        )
        
        assert result["id"] == 999
        assert result["name"] == "New Label"

    def test_create_label_validation_error(self):
        """Test label creation with invalid input"""
        client = Mock()
        labels_api = LabelAPI(client)
        
        with pytest.raises(ValidationError, match="required"):
            labels_api.create_label(org_id=123, name="", color="#FF0000")


class TestUnitAPI:
    """Test Unit API"""

    def test_unit_exists(self, sample_units_df):
        """Test checking if unit exists"""
        client = Mock()
        client.get.return_value = sample_units_df.to_dict("records")
        
        units_api = UnitAPI(client)
        
        assert units_api.unit_exists(org_id=123, unit_name="Unit A") is True
        assert units_api.unit_exists(org_id=123, unit_name="Unknown") is False

    def test_create_unit(self):
        """Test creating a unit"""
        client = Mock()
        client.get.return_value = []  # No existing units
        client.post.return_value = {"id": 999, "name": "New Unit"}
        
        units_api = UnitAPI(client)
        result = units_api.create_unit(
            org_id=123,
            name="New Unit",
            description="Test"
        )
        
        assert result["id"] == 999
        assert result["name"] == "New Unit"

    def test_create_unit_validation_error(self):
        """Test unit creation with invalid input"""
        client = Mock()
        units_api = UnitAPI(client)
        
        with pytest.raises(ValidationError, match="required"):
            units_api.create_unit(org_id=123, name="")
