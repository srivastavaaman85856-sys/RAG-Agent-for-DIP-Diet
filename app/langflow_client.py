"""
IBM Langflow Integration
Provides an alternative RAG pipeline using IBM Langflow flows.
Use this when you have deployed a Langflow flow on IBM Cloud.
"""
from __future__ import annotations

import json
from typing import Optional, Dict, Any

import httpx
from loguru import logger

from app.config import get_settings

settings = get_settings()


class LangflowClient:
    """
    Client for IBM Langflow deployed flows.
    Sends queries to a running Langflow flow endpoint.
    """

    def __init__(self):
        self.endpoint = settings.ibm_langflow_endpoint
        self.api_key = settings.ibm_langflow_api_key
        self.flow_id = settings.ibm_langflow_flow_id

    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def is_configured(self) -> bool:
        return bool(self.endpoint and self.api_key and self.flow_id)

    def run_flow(
        self,
        message: str,
        user_profile: Optional[Dict[str, Any]] = None,
        session_id: Optional[str] = None,
    ) -> str:
        """
        Execute a Langflow flow with the given message.
        Returns the text response from the flow.
        """
        if not self.is_configured():
            raise RuntimeError(
                "IBM Langflow is not configured. Set IBM_LANGFLOW_ENDPOINT, "
                "IBM_LANGFLOW_API_KEY, and IBM_LANGFLOW_FLOW_ID in .env"
            )

        # Langflow API endpoint format
        url = f"{self.endpoint}/api/v1/run/{self.flow_id}"

        payload = {
            "input_value": message,
            "input_type": "chat",
            "output_type": "chat",
            "tweaks": {},
        }

        # Include user profile context if available
        if user_profile:
            payload["tweaks"] = {
                "ChatInput-user_context": {
                    "input_value": json.dumps(user_profile)
                }
            }

        if session_id:
            payload["session_id"] = session_id

        try:
            with httpx.Client(timeout=60) as client:
                response = client.post(
                    url,
                    headers=self._headers(),
                    json=payload,
                )
                response.raise_for_status()
                result = response.json()

                # Extract text from Langflow response
                return self._extract_response_text(result)
        except httpx.HTTPStatusError as e:
            logger.error(f"Langflow HTTP error: {e.response.status_code} — {e.response.text}")
            raise
        except Exception as e:
            logger.error(f"Langflow error: {e}")
            raise

    def _extract_response_text(self, result: Dict[str, Any]) -> str:
        """Extract the text response from Langflow API response."""
        try:
            # Standard Langflow response structure
            outputs = result.get("outputs", [])
            if outputs:
                first_output = outputs[0]
                messages = first_output.get("outputs", [])
                if messages:
                    msg = messages[0]
                    results = msg.get("results", {})
                    message = results.get("message", {})
                    return message.get("text", str(result))
        except (KeyError, IndexError, TypeError):
            pass

        # Fallback: return raw
        return str(result)


# Singleton
_langflow_client = LangflowClient()


def get_langflow_client() -> LangflowClient:
    return _langflow_client
