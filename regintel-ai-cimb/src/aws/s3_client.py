"""S3 operations for RegIntel AI."""

import logging
from typing import Any, Optional

import boto3
from botocore.exceptions import ClientError

from config.settings import get_settings

logger = logging.getLogger(__name__)


class S3Client:
    """Client for Amazon S3 operations.

    Handles document storage, evidence management, and
    report archival.
    """

    def __init__(self, region: Optional[str] = None) -> None:
        self.settings = get_settings()
        self.region = region or self.settings.aws.region
        self._client: Optional[Any] = None

    @property
    def client(self) -> Any:
        if self._client is None:
            self._client = boto3.client("s3", region_name=self.region)
        return self._client

    def upload_file(self, bucket: str, key: str, file_path: str) -> bool:
        """Upload a file to S3.

        Args:
            bucket: S3 bucket name.
            key: S3 object key.
            file_path: Local file path.

        Returns:
            True if successful.
        """
        try:
            self.client.upload_file(file_path, bucket, key)
            return True
        except ClientError as e:
            logger.error("S3 upload error: %s", e)
            return False

    def download_file(self, bucket: str, key: str, file_path: str) -> bool:
        """Download a file from S3.

        Args:
            bucket: S3 bucket name.
            key: S3 object key.
            file_path: Local destination path.

        Returns:
            True if successful.
        """
        try:
            self.client.download_file(bucket, key, file_path)
            return True
        except ClientError as e:
            logger.error("S3 download error: %s", e)
            return False

    def get_presigned_url(self, bucket: str, key: str, expiry: int = 3600) -> str:
        """Generate a pre-signed URL for S3 object access.

        Args:
            bucket: S3 bucket name.
            key: S3 object key.
            expiry: URL expiry in seconds.

        Returns:
            Pre-signed URL.
        """
        try:
            url = self.client.generate_presigned_url(
                "get_object",
                Params={"Bucket": bucket, "Key": key},
                ExpiresIn=expiry,
            )
            return url
        except ClientError as e:
            logger.error("S3 presigned URL error: %s", e)
            return ""

    def list_objects(self, bucket: str, prefix: str = "") -> list:
        """List objects in an S3 bucket with optional prefix.

        Args:
            bucket: S3 bucket name.
            prefix: Key prefix filter.

        Returns:
            List of object keys.
        """
        try:
            response = self.client.list_objects_v2(Bucket=bucket, Prefix=prefix)
            return [obj["Key"] for obj in response.get("Contents", [])]
        except ClientError as e:
            logger.error("S3 list error: %s", e)
            return []
