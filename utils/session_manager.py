"""Session state management and configuration resolution for Streamlit."""

from __future__ import annotations

import os
import uuid
from typing import Any

import streamlit as st

DEFAULT_API_BASE_URL = "http://127.0.0.1:8000"
DEFAULT_APP_TITLE = "Smart Campus AI"
DEFAULT_TIMEOUT = 60.0

SESSION_DEFAULTS: dict[str, Any] = {
    "access_token": None,
    "user": None,
    "current_page": "Dashboard",
    "auth_mode": "login",
    "chat_session_id": None,
    "chat_messages": [],
    "pending_action": None,
    "last_error": None,
}


def get_config_value(key: str, default: Any = None) -> Any:
    """Resolve configuration from Streamlit secrets first, then environment variables."""
    try:
        if key in st.secrets:
            val = st.secrets[key]
            if val is not None and str(val).strip():
                return val
    except Exception:
        # st.secrets raises if secrets.toml does not exist
        pass

    env_val = os.getenv(key)
    if env_val is not None and env_val.strip():
        return env_val.strip()
    return default


def get_api_base_url() -> str:
    """Return normalized FastAPI backend base URL without trailing slash."""
    raw = str(get_config_value("API_BASE_URL", DEFAULT_API_BASE_URL)).strip()
    return raw.rstrip("/")


def get_request_timeout() -> float:
    """Return HTTP request timeout in seconds."""
    raw = get_config_value("REQUEST_TIMEOUT", DEFAULT_TIMEOUT)
    try:
        return max(5.0, float(raw))
    except (TypeError, ValueError):
        return DEFAULT_TIMEOUT


def init_session_state() -> None:
    """Initialize required Streamlit session state keys safely."""
    for key, default in SESSION_DEFAULTS.items():
        if key not in st.session_state:
            if key == "chat_session_id":
                st.session_state[key] = f"st-{uuid.uuid4().hex[:12]}"
            elif isinstance(default, list):
                st.session_state[key] = []
            else:
                st.session_state[key] = default


def is_authenticated() -> bool:
    """Return True if a valid JWT token and user profile exist in session state."""
    return bool(st.session_state.get("access_token") and st.session_state.get("user"))


def get_current_user() -> dict[str, Any] | None:
    """Return the authenticated user dict or None."""
    return st.session_state.get("user")


def get_user_role() -> str:
    """Return normalized role name of the authenticated user."""
    user = get_current_user() or {}
    return str(user.get("role", "")).strip()


def set_auth_session(token: str, user: dict[str, Any]) -> None:
    """Persist JWT token and user profile in session state after login."""
    st.session_state["access_token"] = token
    st.session_state["user"] = user
    st.session_state["current_page"] = "Dashboard"
    st.session_state["last_error"] = None


def clear_auth_session() -> None:
    """Clear authentication state on logout or 401 expiration."""
    st.session_state["access_token"] = None
    st.session_state["user"] = None
    st.session_state["current_page"] = "Dashboard"
    st.session_state["chat_messages"] = []
    st.session_state["pending_action"] = None
    st.session_state["chat_session_id"] = f"st-{uuid.uuid4().hex[:12]}"


def navigate_to(page_name: str) -> None:
    """Switch active view page."""
    st.session_state["current_page"] = page_name
