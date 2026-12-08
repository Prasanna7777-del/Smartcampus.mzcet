"""Centralized API exception types and user-friendly error formatting."""

from __future__ import annotations

from typing import Any

import streamlit as st

from utils.session_manager import clear_auth_session


class APIClientError(Exception):
    """Structured error raised by the FastAPI REST client."""

    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        detail: Any = None,
        is_connection_error: bool = False,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.detail = detail
        self.is_connection_error = is_connection_error


def format_api_error(exc: Exception) -> str:
    """Convert exceptions into clean, actionable messages for the UI."""
    if isinstance(exc, APIClientError):
        if exc.is_connection_error:
            return (
                f"Unable to reach the Smart Campus AI backend. {exc.message} "
                "Please verify the FastAPI server or tunnel URL."
            )
        if exc.status_code == 401:
            return "Your session has expired or credentials are invalid. Please sign in again."
        if exc.status_code == 403:
            return f"Access denied: {exc.message}"
        return exc.message
    return str(exc)


def handle_api_error(exc: Exception, context: str = "") -> None:
    """Display an error banner in Streamlit and auto-logout on 401."""
    if isinstance(exc, APIClientError) and exc.status_code == 401:
        clear_auth_session()
        st.warning("Session expired. Please sign in again.")
        st.rerun()
        return

    prefix = f"{context}: " if context else ""
    st.error(f"{prefix}{format_api_error(exc)}")
