"""Extended tests for API client module"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import requests

from groupalarm_cli.api.client import GroupAlarmClient
from groupalarm_cli.api.exceptions import (
    GroupAlarmAPIError,
    AuthenticationError,
    NotFoundError,
    RateLimitError,
)


def _make_client(rate_limit=0.0):
    """Helper to create a client with mocked config"""
    config = Mock()
    config.get_api_url.return_value = "https://api.test.com"
    config.get_api_key.return_value = "test_key_123"
    config.get_timeout.return_value = 30
    config.get_rate_limit_delay.return_value = rate_limit
    config.get_max_retries.return_value = 3
    return GroupAlarmClient(config)


class TestClientHeaders:
    """Test header generation"""

    def test_get_headers_contains_token(self):
        client = _make_client()
        headers = client._get_headers()
        assert headers["Personal-Access-Token"] == "test_key_123"

    def test_get_headers_contains_content_type(self):
        client = _make_client()
        headers = client._get_headers()
        assert headers["Content-Type"] == "application/json"


class TestHandleError:
    """Test error handling for different HTTP status codes"""

    def _make_response(self, status_code, text="error", json_data=None):
        resp = Mock()
        resp.status_code = status_code
        resp.text = text
        if json_data:
            resp.json.return_value = json_data
        else:
            resp.json.side_effect = ValueError("No JSON")
        return resp

    def test_unauthorized_raises_auth_error(self):
        client = _make_client()
        resp = self._make_response(401, json_data={"message": "Invalid token"})
        with pytest.raises(AuthenticationError):
            client._handle_error(resp)

    def test_not_found_raises_not_found_error(self):
        client = _make_client()
        resp = self._make_response(404, json_data={"message": "Not found"})
        with pytest.raises(NotFoundError):
            client._handle_error(resp)

    def test_rate_limit_raises_rate_limit_error(self):
        client = _make_client()
        resp = self._make_response(429, json_data={"message": "Too many requests"})
        with pytest.raises(RateLimitError):
            client._handle_error(resp)

    def test_bad_request_raises_api_error(self):
        client = _make_client()
        resp = self._make_response(400, json_data={"message": "Bad request"})
        with pytest.raises(GroupAlarmAPIError) as exc_info:
            client._handle_error(resp)
        assert exc_info.value.status_code == 400

    def test_server_error_raises_api_error(self):
        client = _make_client()
        resp = self._make_response(500, text="Internal Server Error")
        with pytest.raises(GroupAlarmAPIError) as exc_info:
            client._handle_error(resp)
        assert exc_info.value.status_code == 500

    def test_error_with_no_json_body(self):
        client = _make_client()
        resp = self._make_response(503, text="Service Unavailable")
        with pytest.raises(GroupAlarmAPIError):
            client._handle_error(resp)


class TestGetRequest:
    """Test GET request error paths"""

    @patch("groupalarm_cli.api.client.requests.get")
    def test_timeout_raises_api_error(self, mock_get):
        mock_get.side_effect = requests.exceptions.Timeout()
        client = _make_client()
        with pytest.raises(GroupAlarmAPIError) as exc_info:
            client.get("/endpoint")
        assert exc_info.value.status_code == 408

    @patch("groupalarm_cli.api.client.requests.get")
    def test_connection_error_raises_api_error(self, mock_get):
        mock_get.side_effect = requests.exceptions.ConnectionError("refused")
        client = _make_client()
        with pytest.raises(GroupAlarmAPIError) as exc_info:
            client.get("/endpoint")
        assert exc_info.value.status_code == 0

    @patch("groupalarm_cli.api.client.requests.get")
    def test_non_ok_status_triggers_handle_error(self, mock_get):
        resp = Mock()
        resp.status_code = 401
        resp.text = "Unauthorized"
        resp.json.return_value = {"message": "Bad token"}
        mock_get.return_value = resp
        client = _make_client()
        with pytest.raises(AuthenticationError):
            client.get("/endpoint")


class TestPostRequest:
    """Test POST request error paths"""

    @patch("groupalarm_cli.api.client.requests.post")
    def test_timeout_raises_api_error(self, mock_post):
        mock_post.side_effect = requests.exceptions.Timeout()
        client = _make_client()
        with pytest.raises(GroupAlarmAPIError) as exc_info:
            client.post("/endpoint", json_data={"key": "val"})
        assert exc_info.value.status_code == 408

    @patch("groupalarm_cli.api.client.requests.post")
    def test_connection_error_raises_api_error(self, mock_post):
        mock_post.side_effect = requests.exceptions.ConnectionError("refused")
        client = _make_client()
        with pytest.raises(GroupAlarmAPIError) as exc_info:
            client.post("/endpoint")
        assert exc_info.value.status_code == 0

    @patch("groupalarm_cli.api.client.requests.post")
    def test_empty_response_body(self, mock_post):
        resp = Mock()
        resp.status_code = 200
        resp.text = ""
        mock_post.return_value = resp
        client = _make_client()
        result = client.post("/endpoint")
        assert result == {}

    @patch("groupalarm_cli.api.client.requests.post")
    def test_non_ok_status_triggers_handle_error(self, mock_post):
        resp = Mock()
        resp.status_code = 404
        resp.text = "Not Found"
        resp.json.return_value = {"message": "Resource missing"}
        mock_post.return_value = resp
        client = _make_client()
        with pytest.raises(NotFoundError):
            client.post("/endpoint")


class TestRateLimiting:
    """Test rate limiting behavior"""

    @patch("groupalarm_cli.api.client.time.sleep")
    @patch("groupalarm_cli.api.client.time.time")
    def test_rate_limit_sleeps(self, mock_time, mock_sleep):
        client = _make_client(rate_limit=1.0)
        # First call: time returns 100, second: 100.2 (only 0.2s elapsed < 1.0)
        mock_time.side_effect = [100.0, 100.2, 100.2]
        client._last_request_time = 100.0
        client._apply_rate_limit()
        mock_sleep.assert_called_once()

    @patch("groupalarm_cli.api.client.time.sleep")
    @patch("groupalarm_cli.api.client.time.time")
    def test_no_sleep_when_enough_time_passed(self, mock_time, mock_sleep):
        client = _make_client(rate_limit=0.5)
        mock_time.return_value = 200.0
        client._last_request_time = 100.0  # 100s ago
        client._apply_rate_limit()
        mock_sleep.assert_not_called()
