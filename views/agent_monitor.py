"""Agent Monitor & Execution Telemetry view."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.header import render_page_header
from services import campus_service
from utils.error_handler import handle_api_error


def render_agent_monitor() -> None:
    """Render LangGraph multi-agent status and execution logs."""
    render_page_header(
        "Multi-Agent Monitor & Telemetry",
        "Inspect LangGraph orchestrator agents, Ollama LLM readiness, and execution logs.",
    )

    try:
        status = campus_service.get_agents_status()
        llm = status.get("llm", {})
        c1, c2, c3 = st.columns(3)
        c1.metric("Orchestrator", status.get("orchestrator", "langgraph_state_graph"))
        c2.metric("Ollama Status", "Online" if llm.get("available") else "Offline")
        c3.metric("Active Model", llm.get("model", "qwen2.5:3b"))

        agents = status.get("agents", {})
        if agents:
            st.subheader("Registered Specialized Agents")
            rows = [{"agent": k, "description": v} for k, v in agents.items()]
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    except Exception as exc:
        handle_api_error(exc, "Failed to load agent status")

    st.divider()
    st.subheader("Recent Agent Execution Logs")
    limit = st.slider("Log entries", min_value=10, max_value=200, value=50, step=10)
    try:
        logs = campus_service.get_agent_logs(limit=limit)
        if logs:
            st.dataframe(pd.DataFrame(logs), use_container_width=True, hide_index=True)
        else:
            st.info("No agent logs recorded yet.")
    except Exception as exc:
        handle_api_error(exc, "Failed to load agent logs")
