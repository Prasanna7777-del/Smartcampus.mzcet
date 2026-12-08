"""Global CSS theme and page header component."""

from __future__ import annotations

import streamlit as st

from utils.session_manager import get_current_user


def inject_custom_css() -> None:
    """Apply clean modern academic blue/indigo theme styling."""
    st.markdown(
        """
        <style>
        .main .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2.5rem;
            max-width: 1280px;
        }
        .campus-hero {
            background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 60%, #6366F1 100%);
            color: #FFFFFF;
            padding: 1.4rem 1.8rem;
            border-radius: 14px;
            margin-bottom: 1.25rem;
            box-shadow: 0 8px 20px rgba(30, 58, 138, 0.14);
        }
        .campus-hero h1 {
            margin: 0;
            font-size: 1.65rem;
            font-weight: 700;
            color: #FFFFFF;
        }
        .campus-hero p {
            margin: 0.35rem 0 0 0;
            font-size: 0.95rem;
            color: #E0E7FF;
        }
        .role-pill {
            display: inline-block;
            padding: 0.2rem 0.7rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            background: rgba(255, 255, 255, 0.2);
            color: #FFFFFF;
            margin-top: 0.5rem;
        }
        div[data-testid="stMetric"] {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 0.9rem 1rem;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str = "") -> None:
    """Render a consistent branded page banner."""
    user = get_current_user()
    role_badge = ""
    if user:
        role = user.get("role", "User")
        dept = user.get("department_code")
        dept_txt = f" • {dept}" if dept else ""
        role_badge = f'<span class="role-pill">{role}{dept_txt}</span>'

    sub_html = f"<p>{subtitle}</p>" if subtitle else ""
    st.markdown(
        f"""
        <div class="campus-hero">
            <h1>{title}</h1>
            {sub_html}
            {role_badge}
        </div>
        """,
        unsafe_allow_html=True,
    )
