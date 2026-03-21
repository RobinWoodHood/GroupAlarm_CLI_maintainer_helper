"""Custom exceptions for GroupAlarm CLI"""


class GroupAlarmException(Exception):
    """Base exception for all GroupAlarm CLI errors"""
    pass


class GroupAlarmAPIError(GroupAlarmException):
    """Raised when API returns an error"""
    
    def __init__(self, status_code: int, message: str, details: str = None):
        self.status_code = status_code
        self.message = message
        self.details = details
        super().__init__(f"API Error {status_code}: {message}" + (f"\n{details}" if details else ""))


class ConfigError(GroupAlarmException):
    """Raised when configuration is invalid or missing"""
    pass


class ValidationError(GroupAlarmException):
    """Raised when input validation fails"""
    pass


class RateLimitError(GroupAlarmAPIError):
    """Raised when rate limit is exceeded"""
    pass


class AuthenticationError(GroupAlarmAPIError):
    """Raised when authentication fails"""
    pass


class NotFoundError(GroupAlarmAPIError):
    """Raised when resource is not found"""
    pass
