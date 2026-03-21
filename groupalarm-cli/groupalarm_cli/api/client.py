"""API Client - Base HTTP client for GroupAlarm API"""

import logging
import time
from typing import Dict, Any, Optional
import requests

from groupalarm_cli.config.config_manager import ConfigManager
from groupalarm_cli.config.constants import (
    DEFAULT_HEADERS,
    DEFAULT_RATE_LIMIT_DELAY,
    DEFAULT_API_TIMEOUT,
    MAX_RETRIES,
    HTTP_OK,
    HTTP_CREATED,
    HTTP_BAD_REQUEST,
    HTTP_UNAUTHORIZED,
    HTTP_NOT_FOUND,
)
from groupalarm_cli.api.exceptions import (
    GroupAlarmAPIError,
    AuthenticationError,
    NotFoundError,
    RateLimitError,
)


class GroupAlarmClient:
    """HTTP Client for GroupAlarm API with error handling and rate limiting"""

    def __init__(self, config: ConfigManager):
        """
        Initialize API client.
        
        Args:
            config: ConfigManager instance with API credentials
        """
        self.config = config
        self.base_url = config.get_api_url()
        self.api_key = config.get_api_key()
        self.timeout = config.get_timeout()
        self.rate_limit_delay = config.get_rate_limit_delay()
        self.max_retries = config.get_max_retries()
        
        self._logger = logging.getLogger(__name__)
        self._last_request_time = 0.0

    def _get_headers(self) -> Dict[str, str]:
        """Get headers with API key"""
        headers = DEFAULT_HEADERS.copy()
        headers["Personal-Access-Token"] = self.api_key
        return headers

    def _apply_rate_limit(self) -> None:
        """Apply rate limiting between requests"""
        elapsed = time.time() - self._last_request_time
        if elapsed < self.rate_limit_delay:
            sleep_time = self.rate_limit_delay - elapsed
            self._logger.debug(f"Rate limiting: sleeping {sleep_time:.2f}s")
            time.sleep(sleep_time)
        self._last_request_time = time.time()

    def _handle_error(self, response: requests.Response) -> None:
        """
        Handle API error responses.
        
        Args:
            response: Response object from requests
            
        Raises:
            GroupAlarmAPIError or subclasses
        """
        status_code = response.status_code
        try:
            error_data = response.json()
            message = error_data.get("message", response.text)
        except (ValueError, KeyError):
            message = response.text

        if status_code == HTTP_UNAUTHORIZED:
            raise AuthenticationError(status_code, "Invalid API key or token expired", message)
        elif status_code == HTTP_NOT_FOUND:
            raise NotFoundError(status_code, "Resource not found", message)
        elif status_code == 429:  # Rate limiting
            raise RateLimitError(status_code, "Rate limit exceeded", message)
        elif status_code == HTTP_BAD_REQUEST:
            raise GroupAlarmAPIError(status_code, "Invalid request parameters", message)
        else:
            raise GroupAlarmAPIError(status_code, f"API Error", message)

    def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None, **kwargs) -> Dict[str, Any]:
        """
        Make GET request to API.
        
        Args:
            endpoint: API endpoint (e.g., "/users")
            params: Query parameters
            **kwargs: Additional arguments for requests.get
            
        Returns:
            Response JSON as dictionary
            
        Raises:
            GroupAlarmAPIError if request fails
        """
        url = f"{self.base_url}{endpoint}"
        headers = self._get_headers()
        
        self._apply_rate_limit()
        
        self._logger.debug(f"GET {url} with params {params}")
        
        try:
            response = requests.get(
                url,
                headers=headers,
                params=params,
                timeout=self.timeout,
                **kwargs
            )
            
            if response.status_code not in (HTTP_OK, HTTP_CREATED):
                self._handle_error(response)
            
            self._logger.debug(f"GET {endpoint}: {response.status_code}")
            return response.json()
            
        except requests.exceptions.Timeout:
            self._logger.error(f"Request timeout: {url}")
            raise GroupAlarmAPIError(
                408,
                "Request timeout",
                f"API did not respond within {self.timeout}s"
            )
        except requests.exceptions.ConnectionError as e:
            self._logger.error(f"Connection error: {url}")
            raise GroupAlarmAPIError(
                0,
                "Connection error",
                f"Failed to connect to API: {str(e)}"
            )

    def post(self, endpoint: str, json_data: Optional[Dict[str, Any]] = None, **kwargs) -> Dict[str, Any]:
        """
        Make POST request to API.
        
        Args:
            endpoint: API endpoint
            json_data: JSON body
            **kwargs: Additional arguments for requests.post
            
        Returns:
            Response JSON as dictionary
            
        Raises:
            GroupAlarmAPIError if request fails
        """
        url = f"{self.base_url}{endpoint}"
        headers = self._get_headers()
        
        self._apply_rate_limit()
        
        self._logger.debug(f"POST {url} with data {json_data}")
        
        try:
            response = requests.post(
                url,
                headers=headers,
                json=json_data,
                timeout=self.timeout,
                **kwargs
            )
            
            if response.status_code not in (HTTP_OK, HTTP_CREATED):
                self._handle_error(response)
            
            self._logger.debug(f"POST {endpoint}: {response.status_code}")
            return response.json() if response.text else {}
            
        except requests.exceptions.Timeout:
            self._logger.error(f"Request timeout: {url}")
            raise GroupAlarmAPIError(
                408,
                "Request timeout",
                f"API did not respond within {self.timeout}s"
            )
        except requests.exceptions.ConnectionError as e:
            self._logger.error(f"Connection error: {url}")
            raise GroupAlarmAPIError(
                0,
                "Connection error",
                f"Failed to connect to API: {str(e)}"
            )
