from __future__ import annotations

import asyncio
import logging
from typing import Any, Dict, Optional

import httpx

from ..core.config import settings


logger = logging.getLogger(__name__)


class VapiService:
    """
    Thin async client around the VAPI.ai HTTP API with basic retry and logging.
    """

    def __init__(self, api_key: str, base_url: str) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            headers={"Authorization": f"Bearer {self._api_key}", "Content-Type": "application/json"},
            timeout=20.0,
        )

    async def _request(
        self,
        method: str,
        path: str,
        *,
        json: Optional[Dict[str, Any]] = None,
        max_retries: int = 3,
    ) -> Dict[str, Any]:
        last_error: Optional[Exception] = None
        for attempt in range(1, max_retries + 1):
            try:
                response = await self._client.request(method, path, json=json)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPStatusError as exc:
                logger.error(
                  "VAPI HTTP error",
                  extra={"status": exc.response.status_code, "path": path, "body": exc.response.text},
                )
                last_error = exc
                if 400 <= exc.response.status_code < 500:
                    break
            except httpx.HTTPError as exc:
                logger.warning(
                    "VAPI network error, attempt %s/%s", attempt, max_retries, exc_info=exc
                )
                last_error = exc
            await asyncio.sleep(0.5 * attempt)

        raise RuntimeError(f"VAPI request failed after {max_retries} attempts: {last_error}")  # type: ignore[arg-type]

    async def create_assistant(self, config: Dict[str, Any]) -> Dict[str, Any]:
        return await self._request("POST", "/assistants", json=config)

    async def update_assistant(self, assistant_id: str, config: Dict[str, Any]) -> Dict[str, Any]:
        return await self._request("PATCH", f"/assistants/{assistant_id}", json=config)

    async def get_call_logs(self, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        # httpx doesn't merge params for our shared helper; simple direct call
        response = await self._client.get("/calls", params=params or {})
        response.raise_for_status()
        return response.json()

    async def create_phone_number(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Purchase or provision a phone number through VAPI (backed by Twilio or another carrier).
        """
        return await self._request("POST", "/phone-numbers", json=payload)

    async def forward_call(self, call_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Forward an active call to another phone number or SIP endpoint.
        """
        return await self._request("POST", f"/calls/{call_id}/forward", json=payload)


vapi_client = VapiService(api_key=settings.VAPI_API_KEY, base_url=settings.VAPI_BASE_URL)

