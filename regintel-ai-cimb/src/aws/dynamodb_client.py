"""DynamoDB operations for RegIntel AI."""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

import boto3
from botocore.exceptions import ClientError

from config.settings import get_settings

logger = logging.getLogger(__name__)


class DynamoDBClient:
    """Client for DynamoDB operations.

    Handles CRUD operations for cases, customers, transactions,
    audit logs, and other compliance data.
    """

    def __init__(self, region: Optional[str] = None) -> None:
        self.settings = get_settings()
        self.region = region or self.settings.aws.region
        self._client: Optional[Any] = None
        self._resource: Optional[Any] = None

    @property
    def client(self) -> Any:
        if self._client is None:
            self._client = boto3.client("dynamodb", region_name=self.region)
        return self._client

    @property
    def resource(self) -> Any:
        if self._resource is None:
            self._resource = boto3.resource("dynamodb", region_name=self.region)
        return self._resource

    def put_item(self, table_name: str, item: Dict[str, Any]) -> bool:
        """Put an item into a DynamoDB table.

        Args:
            table_name: Target table name.
            item: Item to store.

        Returns:
            True if successful.
        """
        try:
            table = self.resource.Table(table_name)
            table.put_item(Item=item)
            return True
        except ClientError as e:
            logger.error("DynamoDB put_item error: %s", e)
            return False

    def get_item(self, table_name: str, key: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Get an item from a DynamoDB table.

        Args:
            table_name: Target table name.
            key: Primary key.

        Returns:
            Item if found, None otherwise.
        """
        try:
            table = self.resource.Table(table_name)
            response = table.get_item(Key=key)
            return response.get("Item")
        except ClientError as e:
            logger.error("DynamoDB get_item error: %s", e)
            return None

    def query(self, table_name: str, key_condition: str, values: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Query items from a DynamoDB table.

        Args:
            table_name: Target table name.
            key_condition: Key condition expression.
            values: Expression attribute values.

        Returns:
            List of matching items.
        """
        try:
            table = self.resource.Table(table_name)
            response = table.query(
                KeyConditionExpression=key_condition,
                ExpressionAttributeValues=values,
            )
            return response.get("Items", [])
        except ClientError as e:
            logger.error("DynamoDB query error: %s", e)
            return []

    def scan(self, table_name: str, filter_expr: Optional[str] = None, values: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """Scan a DynamoDB table with optional filter.

        Args:
            table_name: Target table name.
            filter_expr: Optional filter expression.
            values: Expression attribute values.

        Returns:
            List of items.
        """
        try:
            table = self.resource.Table(table_name)
            kwargs = {}
            if filter_expr and values:
                kwargs["FilterExpression"] = filter_expr
                kwargs["ExpressionAttributeValues"] = values
            response = table.scan(**kwargs)
            return response.get("Items", [])
        except ClientError as e:
            logger.error("DynamoDB scan error: %s", e)
            return []

    def update_item(self, table_name: str, key: Dict[str, Any], update_expr: str, values: Dict[str, Any]) -> bool:
        """Update an item in DynamoDB.

        Args:
            table_name: Target table name.
            key: Primary key.
            update_expr: Update expression.
            values: Expression attribute values.

        Returns:
            True if successful.
        """
        try:
            table = self.resource.Table(table_name)
            table.update_item(Key=key, UpdateExpression=update_expr, ExpressionAttributeValues=values)
            return True
        except ClientError as e:
            logger.error("DynamoDB update_item error: %s", e)
            return False
