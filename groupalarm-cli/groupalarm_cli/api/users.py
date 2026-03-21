"""User-related API functions"""

import logging
from typing import List, Dict, Any, Optional
import pandas as pd

from groupalarm_cli.api.client import GroupAlarmClient
from groupalarm_cli.api.exceptions import GroupAlarmAPIError


class UserAPI:
    """User management API operations"""

    def __init__(self, client: GroupAlarmClient):
        """Initialize UserAPI with API client"""
        self.client = client
        self._logger = logging.getLogger(__name__)

    def get_all_users(self, org_id: int) -> pd.DataFrame:
        """
        Get all users in an organization.
        
        Args:
            org_id: Organization ID
            
        Returns:
            DataFrame with user data
        """
        self._logger.debug(f"Fetching all users for org {org_id}")
        
        try:
            data = self.client.get(
                "/users",
                params={"organization": org_id}
            )
            
            df = pd.DataFrame(data)
            
            # Remove unnecessary columns
            drop_cols = ["avatarURL", "availableStatus", "availablePreference", "editable"]
            df = df.drop(columns=[col for col in drop_cols if col in df.columns], errors='ignore')
            
            self._logger.info(f"Fetched {len(df)} users from org {org_id}")
            return df
            
        except GroupAlarmAPIError as e:
            self._logger.error(f"Failed to fetch users: {str(e)}")
            raise

    def get_user(self, org_id: int, user_id: int) -> Dict[str, Any]:
        """
        Get specific user by ID.
        
        Args:
            org_id: Organization ID
            user_id: User ID
            
        Returns:
            User data as dictionary
        """
        self._logger.debug(f"Fetching user {user_id} from org {org_id}")
        
        try:
            data = self.client.get(
                f"/user/{user_id}",
                params={"organization": org_id}
            )
            return data
            
        except GroupAlarmAPIError as e:
            self._logger.error(f"Failed to fetch user {user_id}: {str(e)}")
            raise

    def get_user_gsm_numbers(self, org_id: int, user_id: int) -> pd.DataFrame:
        """
        Get all GSM numbers (phone numbers) for a user.
        
        Args:
            org_id: Organization ID
            user_id: User ID
            
        Returns:
            DataFrame with columns: user_id, name, gsm
        """
        self._logger.debug(f"Fetching GSM numbers for user {user_id}")
        
        try:
            data = self.client.get(
                "/sms/mobile",
                params={
                    "owner_id": user_id,
                    "organization_id": org_id,
                }
            )
            
            records = []
            for entry in data:
                gsm = entry.get("gsm")
                name = entry.get("name")
                
                # Convert GSM list to string if needed
                if isinstance(gsm, list):
                    gsm_number = "".join(str(d) for d in gsm)
                else:
                    gsm_number = str(gsm) if gsm is not None else None
                
                if gsm_number:
                    records.append({
                        "user_id": user_id,
                        "name": name,
                        "gsm": gsm_number
                    })
            
            self._logger.debug(f"Found {len(records)} GSM numbers for user {user_id}")
            return pd.DataFrame(records) if records else pd.DataFrame(columns=["user_id", "name", "gsm"])
            
        except GroupAlarmAPIError as e:
            self._logger.error(f"Failed to fetch GSM numbers for user {user_id}: {str(e)}")
            raise

    def invite_user(self, org_id: int, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Invite user to organization.
        
        Args:
            org_id: Organization ID
            user_data: User data for invitation
            
        Returns:
            Response data
        """
        self._logger.debug(f"Inviting user to org {org_id}")
        
        try:
            data = self.client.post(
                "/user/invite",
                json_data={
                    "organization": org_id,
                    "mapLabelsByName": True,
                    "removeAssignedData": False,
                    "users": [user_data],
                }
            )
            
            self._logger.info(f"User invited successfully to org {org_id}")
            return data
            
        except GroupAlarmAPIError as e:
            self._logger.error(f"Failed to invite user: {str(e)}")
            raise
