"""Amazon Cognito authentication client."""

import logging
from typing import Any, Dict, Optional

import boto3
from botocore.exceptions import ClientError

from config.settings import get_settings

logger = logging.getLogger(__name__)


class CognitoClient:
    """Client for Amazon Cognito authentication.

    Handles user authentication, token validation,
    and session management.
    """

    def __init__(self, region: Optional[str] = None) -> None:
        self.settings = get_settings()
        self.region = region or self.settings.aws.region
        self.user_pool_id = self.settings.cognito.user_pool_id
        self.client_id = self.settings.cognito.app_client_id
        self._client: Optional[Any] = None

    @property
    def client(self) -> Any:
        if self._client is None:
            self._client = boto3.client("cognito-idp", region_name=self.region)
        return self._client

    def authenticate(self, username: str, password: str) -> Dict[str, Any]:
        """Authenticate a user with username and password.

        Args:
            username: User's username or email.
            password: User's password.

        Returns:
            Authentication result with tokens.
        """
        try:
            response = self.client.initiate_auth(
                AuthFlow="USER_PASSWORD_AUTH",
                AuthParameters={"USERNAME": username, "PASSWORD": password},
                ClientId=self.client_id,
            )
            auth_result = response.get("AuthenticationResult", {})
            return {
                "success": True,
                "access_token": auth_result.get("AccessToken"),
                "id_token": auth_result.get("IdToken"),
                "refresh_token": auth_result.get("RefreshToken"),
                "expires_in": auth_result.get("ExpiresIn"),
            }
        except ClientError as e:
            logger.error("Cognito authentication error: %s", e)
            return {"success": False, "error": str(e)}

    def validate_token(self, token: str) -> Dict[str, Any]:
        """Validate an access token.

        Args:
            token: JWT access token.

        Returns:
            Token validation result with claims.
        """
        try:
            response = self.client.get_user(AccessToken=token)
            return {
                "valid": True,
                "username": response["Username"],
                "attributes": {attr["Name"]: attr["Value"] for attr in response["UserAttributes"]},
            }
        except ClientError as e:
            logger.error("Cognito token validation error: %s", e)
            return {"valid": False, "error": str(e)}

    def get_user_groups(self, username: str) -> list:
        """Get groups for a user.

        Args:
            username: Username to look up.

        Returns:
            List of group names.
        """
        try:
            response = self.client.admin_list_groups_for_user(
                Username=username,
                UserPoolId=self.user_pool_id,
            )
            return [g["GroupName"] for g in response.get("Groups", [])]
        except ClientError as e:
            logger.error("Cognito groups error: %s", e)
            return []
