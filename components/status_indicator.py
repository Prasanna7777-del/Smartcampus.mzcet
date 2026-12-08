"""Live backend, database, and Ollama status indicator component."""

from __future__ import annotations

import streamlit as st

from services import campus_service
from utils.error_handler import format_api_error


def render_health_badges() -> dict | None:
    """Fetch /api/health and render compact status indicators."""
    try:
        health = campus_service.get_health()
        cols = st.columns(3)
        api_ok = health.get("status") in {"ok", "healthy", "degraded"}
        db_ok = bool(health.get("database_connected", health.get("database") == "connected"))
        llm_info = health.get("ollama", {})
        if isinstance(llm_info, dict):
            llm_ok = bool(llm_info.get("available") or llm_info.get("status") == "online")
        else:
            llm_ok = bool(health.get("ollama_available"))

        cols[0].metric("FastAPI Backend", "Online" if api_ok else "Offline")
        cols[1].metric("MySQL Database", "Connected" if db_ok else "Check")
        cols[2].metric("Ollama LLM", "Ready" if llm_ok else "Offline")
        return health
    except Exception as exc:
        st.warning(f"Backend health check unavailable: {format_api_error(exc)}")
        return None
