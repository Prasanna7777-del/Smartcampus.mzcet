"""System Status & Diagnostics view (Admin)."""

from __future__ import annotations

import streamlit as st

from components.header import render_page_header
from components.status_indicator import render_health_badges
from services import campus_service
from utils.error_handler import handle_api_error
from utils.session_manager import get_api_base_url


def render_system_status() -> None:
    """Render full backend /api/system/status diagnostics."""
    render_page_header(
        "System Health & Infrastructure Status",
        "Live connectivity diagnostics for FastAPI, MySQL, ChromaDB, and Ollama.",
    )

    st.caption(f"Backend Endpoint: `{get_api_base_url()}`")
    if st.button("🔄 Refresh Diagnostics", type="primary"):
        st.rerun()

    render_health_badges()
    st.divider()

    try:
        sys_status = campus_service.get_system_status()
        st.subheader("Detailed System Telemetry")
        st.json(sys_status)
    except Exception as exc:
        handle_api_error(exc, "Failed to load detailed system status")
