"""AWS Step Functions orchestration client."""

import json
import logging
from typing import Any, Dict, Optional

import boto3
from botocore.exceptions import ClientError

from config.settings import get_settings

logger = logging.getLogger(__name__)


class StepFunctionsClient:
    """Client for AWS Step Functions.

    Manages compliance workflow orchestration through
    state machine execution.
    """

    def __init__(self, region: Optional[str] = None) -> None:
        self.settings = get_settings()
        self.region = region or self.settings.aws.region
        self._client: Optional[Any] = None

    @property
    def client(self) -> Any:
        if self._client is None:
            self._client = boto3.client("stepfunctions", region_name=self.region)
        return self._client

    def start_execution(self, state_machine_arn: str, name: str, input_data: Dict[str, Any]) -> Dict[str, str]:
        """Start a Step Functions execution.

        Args:
            state_machine_arn: State machine ARN.
            name: Execution name.
            input_data: Input JSON data.

        Returns:
            Execution details.
        """
        try:
            response = self.client.start_execution(
                stateMachineArn=state_machine_arn,
                name=name,
                input=json.dumps(input_data),
            )
            return {
                "execution_arn": response["executionArn"],
                "start_date": str(response["startDate"]),
            }
        except ClientError as e:
            logger.error("Step Functions error: %s", e)
            return {"error": str(e)}

    def describe_execution(self, execution_arn: str) -> Dict[str, Any]:
        """Get execution status.

        Args:
            execution_arn: Execution ARN.

        Returns:
            Execution status details.
        """
        try:
            response = self.client.describe_execution(executionArn=execution_arn)
            return {
                "status": response["status"],
                "start_date": str(response["startDate"]),
                "output": response.get("output", ""),
            }
        except ClientError as e:
            logger.error("Step Functions describe error: %s", e)
            return {"error": str(e)}
