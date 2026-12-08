"""Login view for Smart Campus AI."""

from __future__ import annotations

import streamlit as st

from components.header import render_page_header
from components.status_indicator import render_health_badges
from services import auth_service
from utils.error_handler import format_api_error
from utils.session_manager import get_api_base_url, set_auth_session
from utils.validators import validate_email, validate_password


def render_login() -> None:
    """Render the login screen with backend connectivity status."""
    render_page_header(
        "Smart Campus AI",
        "Agentic AI-Based Smart Campus Digital Assistant • Mount Zion College of Engineering & Technology",
    )

    col_left, col_right = st.columns([1.2, 1.0], gap="large")

    with col_left:
        st.subheader("Sign In to Your Account")
        with st.form("login_form", clear_on_submit=False):
            email = st.text_input("Institutional Email", placeholder="user@mountzion.ac.in")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            submitted = st.form_submit_button("Sign In", type="primary", use_container_width=True)

        if submitted:
            ok_email, err_email = validate_email(email)
            ok_pwd, err_pwd = validate_password(password, min_length=6)
            if not ok_email:
                st.error(err_email)
            elif not ok_pwd:
                st.error(err_pwd)
            else:
                try:
                    with st.spinner("Authenticating with Smart Campus AI..."):
                        res = auth_service.login(email, password)
                    token = res.get("access_token")
                    user = res.get("user")
                    if token and user:
                        set_auth_session(token, user)
                        st.success(f"Welcome back, {user.get('full_name')}!")
                        st.rerun()
                    else:
                        st.error("Unexpected authentication response from backend.")
                except Exception as exc:
                    st.error(format_api_error(exc))

        st.divider()
        st.caption("New student at Mount Zion?")
        if st.button("Create Student Account", use_container_width=True):
            st.session_state["auth_mode"] = "register"
            st.rerun()

    with col_right:
        st.subheader("Platform Capabilities")
        st.markdown(
            """
            - **Multi-Agent AI Assistant** powered by LangGraph & Ollama (`qwen2.5:3b`)
            - **Institutional RAG Search** over academic & administrative documents
            - **Multimodal Intelligence** (Voice STT/TTS, Image OCR, PDF Analysis)
            - **ML Training Studio** for attendance, performance & query models
            - **Role-Based Portals** for Admin, Student, Faculty & HOD
            """
        )
        st.divider()
        st.caption(f"Connected Backend: `{get_api_base_url()}`")
        render_health_badges()
