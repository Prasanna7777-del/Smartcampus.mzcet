"""HTTP client wrapper communicating with the FastAPI backend."""

from __future__ import annotations

from typing import Any

import httpx
import streamlit as st

from utils.error_handler import APIClientError
from utils.session_manager import get_api_base_url, get_request_timeout


class APIClient:
    """Centralized httpx-based REST client with JWT Bearer authentication."""

    def __init__(
        self,
        base_url: str | None = None,
        timeout: float | None = None,
    ) -> None:
        self._explicit_base_url = base_url.rstrip("/") if base_url else None
        self._explicit_timeout = timeout

    @property
    def base_url(self) -> str:
        return self._explicit_base_url or get_api_base_url()

    @property
    def timeout(self) -> float:
        return self._explicit_timeout or get_request_timeout()

    def _headers(self, token: str | None = None, extra: dict[str, str] | None = None) -> dict[str, str]:
        headers: dict[str, str] = {"Accept": "application/json"}
        auth_token = token or st.session_state.get("access_token")
        if auth_token:
            headers["Authorization"] = f"Bearer {auth_token}"
        if extra:
            headers.update(extra)
        return headers

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json_body: Any = None,
        data: dict[str, Any] | None = None,
        files: Any = None,
        token: str | None = None,
        timeout: float | None = None,
        raw_response: bool = False,
    ) -> Any:
        """Execute an HTTP request and parse JSON or raise APIClientError."""
        url = f"{self.base_url}{path if path.startswith('/') else '/' + path}"
        req_timeout = timeout or self.timeout

        try:
            with httpx.Client(timeout=req_timeout, follow_redirects=True) as client:
                response = client.request(
                    method=method.upper(),
                    url=url,
                    params=params,
                    json=json_body,
                    data=data,
                    files=files,
                    headers=self._headers(token=token),
                )
        except httpx.TimeoutException as exc:
            raise APIClientError(
                f"Request to {path} timed out after {req_timeout:.0f}s.",
                is_connection_error=True,
            ) from exc
        except httpx.RequestError as exc:
            raise APIClientError(
                f"Connection error ({exc.__class__.__name__}) for {self.base_url}.",
                is_connection_error=True,
            ) from exc

        if response.status_code >= 400:
            detail: Any = None
            message = f"HTTP {response.status_code}"
            try:
                payload = response.json()
                detail = payload.get("detail", payload)
                if isinstance(detail, list):
                    message = "; ".join(
                        str(item.get("msg", item)) if isinstance(item, dict) else str(item)
                        for item in detail
                    )
                elif isinstance(detail, dict):
                    message = str(detail.get("message", detail))
                elif detail:
                    message = str(detail)
            except Exception:
                if response.text:
                    message = response.text[:300]
            raise APIClientError(
                message=message,
                status_code=response.status_code,
                detail=detail,
            )

        if raw_response:
            return response.content

        if not response.content:
            return {}
        try:
            return response.json()
        except Exception:
            return {"raw": response.text}

    def get(self, path: str, **kwargs: Any) -> Any:
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs: Any) -> Any:
        return self.request("POST", path, **kwargs)

    def put(self, path: str, **kwargs: Any) -> Any:
        return self.request("PUT", path, **kwargs)

    def patch(self, path: str, **kwargs: Any) -> Any:
        return self.request("PATCH", path, **kwargs)

    def delete(self, path: str, **kwargs: Any) -> Any:
        return self.request("DELETE", path, **kwargs)


api_client = APIClient()
