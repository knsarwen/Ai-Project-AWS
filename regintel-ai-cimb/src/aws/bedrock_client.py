"""Amazon Bedrock API client for LLM inference."""

import json
import logging
from typing import Any, Dict, Generator, List, Optional

import boto3
from botocore.exceptions import ClientError

from config.settings import get_settings

logger = logging.getLogger(__name__)


class BedrockClient:
    """Client for Amazon Bedrock API.

    Handles LLM inference requests with support for both
    Converse API and InvokeModel API.
    """

    def __init__(self, region: Optional[str] = None) -> None:
        self.settings = get_settings()
        self.region = region or self.settings.bedrock.region
        self.model_id = self.settings.bedrock.model_id
        self.max_tokens = self.settings.bedrock.max_tokens
        self.temperature = self.settings.bedrock.temperature
        self.top_p = self.settings.bedrock.top_p
        self._client: Optional[Any] = None

    @property
    def client(self) -> Any:
        """Lazy-load Bedrock client."""
        if self._client is None:
            self._client = boto3.client("bedrock-runtime", region_name=self.region)
        return self._client

    def generate(self, prompt: str, max_tokens: Optional[int] = None, temperature: Optional[float] = None, system_prompt: Optional[str] = None) -> Dict[str, Any]:
        """Generate text using the Bedrock Converse API.

        Args:
            prompt: User prompt text.
            max_tokens: Maximum tokens to generate.
            temperature: Generation temperature.
            system_prompt: Optional system prompt.

        Returns:
            Generated text and metadata.
        """
        max_tokens = max_tokens or self.max_tokens
        temperature = temperature if temperature is not None else self.temperature

        messages = [{"role": "user", "content": [{"text": prompt}]}]
        config = {"maxTokens": max_tokens, "temperature": temperature, "topP": self.top_p}

        try:
            if system_prompt:
                response = self.client.converse(
                    modelId=self.model_id,
                    messages=messages,
                    system=[{"text": system_prompt}],
                    inferenceConfig=config,
                )
            else:
                response = self.client.converse(
                    modelId=self.model_id,
                    messages=messages,
                    inferenceConfig=config,
                )
            content = response["output"]["message"]["content"][0]["text"]
            usage = response.get("usage", {})
            return {"text": content, "usage": usage}
        except ClientError as e:
            logger.error("Bedrock API error: %s", e)
            return {"text": f"Error: {str(e)}", "error": str(e)}

    def generate_stream(self, prompt: str, max_tokens: Optional[int] = None) -> Generator[str, None, None]:
        """Stream text generation from Bedrock."""
        max_tokens = max_tokens or self.max_tokens
        messages = [{"role": "user", "content": [{"text": prompt}]}]
        config = {"maxTokens": max_tokens, "temperature": self.temperature, "topP": self.top_p}

        try:
            response = self.client.converse_stream(
                modelId=self.model_id,
                messages=messages,
                inferenceConfig=config,
            )
            for chunk in response["stream"]:
                if "contentBlockDelta" in chunk:
                    yield chunk["contentBlockDelta"]["delta"]["text"]
        except ClientError as e:
            logger.error("Bedrock streaming error: %s", e)
            yield f"Error: {str(e)}"
