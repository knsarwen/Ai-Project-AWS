"""CloudWatch observability and metrics client."""

import logging
from typing import Any, Dict, List, Optional

import boto3
from botocore.exceptions import ClientError

from config.settings import get_settings

logger = logging.getLogger(__name__)


class CloudWatchClient:
    """Client for CloudWatch logging and metrics.

    Provides observability through structured logging,
    custom metrics, and dashboards.
    """

    def __init__(self, region: Optional[str] = None) -> None:
        self.settings = get_settings()
        self.region = region or self.settings.aws.region
        self.namespace = self.settings.get("cloudwatch_namespace", "RegIntelAI")
        self._logs_client: Optional[Any] = None
        self._cw_client: Optional[Any] = None

    @property
    def logs_client(self) -> Any:
        if self._logs_client is None:
            self._logs_client = boto3.client("logs", region_name=self.region)
        return self._logs_client

    @property
    def cw_client(self) -> Any:
        if self._cw_client is None:
            self._cw_client = boto3.client("cloudwatch", region_name=self.region)
        return self._cw_client

    def put_log_event(self, log_group: str, log_stream: str, message: str) -> bool:
        """Write a log event to CloudWatch Logs.

        Args:
            log_group: Log group name.
            log_stream: Log stream name.
            message: Log message.

        Returns:
            True if successful.
        """
        try:
            self.logs_client.put_log_events(
                logGroupName=log_group,
                logStreamName=log_stream,
                logEvents=[{"timestamp": int(__import__("time").time() * 1000), "message": message}],
            )
            return True
        except ClientError as e:
            logger.error("CloudWatch Logs error: %s", e)
            return False

    def put_metric(self, metric_name: str, value: float, unit: str = "Count", dimensions: Optional[List[Dict]] = None) -> bool:
        """Publish a custom CloudWatch metric.

        Args:
            metric_name: Metric name.
            value: Metric value.
            unit: Metric unit.
            dimensions: Metric dimensions.

        Returns:
            True if successful.
        """
        try:
            metric_data = {
                "MetricName": metric_name,
                "Value": value,
                "Unit": unit,
            }
            if dimensions:
                metric_data["Dimensions"] = dimensions
            self.cw_client.put_metric_data(
                Namespace=self.namespace,
                MetricData=[metric_data],
            )
            return True
        except ClientError as e:
            logger.error("CloudWatch metric error: %s", e)
            return False
