"""Role-based sidebar navigation component."""

from __future__ import annotations

import streamlit as st

from services import auth_service
from utils.session_manager import (
    clear_auth_session,
    get_api_base_url,
    get_current_user,
    get_user_role,
    navigate_to,
)

ROLE_MENUS: dict[str, list[tuple[str, str]]] = {
    "Admin": [
        ("Dashboard", "📊"),
        ("AI Assistant", "🤖"),
        ("Document Center", "📚"),
        ("Dataset Management", "🗂️"),
        ("Model Training", "🧠"),
        ("Model Evaluation", "📈"),
        ("Complaints & Leave", "📝"),
        ("Agent Monitor", "🛰️"),
        ("System Status", "🩺"),
        ("Profile & Settings", "⚙️"),
    ],
    "Student": [
        ("Dashboard", "📊"),
        ("AI Assistant", "🤖"),
        ("Attendance", "✅"),
        ("Timetable", "🗓️"),
        ("Document Center", "📚"),
        ("Complaints & Leave", "📝"),
        ("Profile & Settings", "⚙️"),
    ],
    "Faculty": [
        ("Dashboard", "📊"),
        ("AI Assistant", "🤖"),
        ("Timetable", "🗓️"),
        ("Document Center", "📚"),
        ("Complaints & Leave", "📝"),
        ("Profile & Settings", "⚙️"),
    ],
    "HOD": [
        ("Dashboard", "📊"),
        ("AI Assistant", "🤖"),
        ("Timetable", "🗓️"),
        ("Document Center", "📚"),
        ("Complaints & Leave", "📝"),
        ("Agent Monitor", "🛰️"),
        ("Profile & Settings", "⚙️"),
    ],
}


def get_menu_for_role(role: str) -> list[tuple[str, str]]:
    """Return navigation items permitted for the given role."""
    return ROLE_MENUS.get(role, ROLE_MENUS["Student"])


def render_sidebar() -> str:
    """Render sidebar user card, role navigation, and logout button."""
    user = get_current_user() or {}
    role = get_user_role() or "Student"
    menu_items = get_menu_for_role(role)
    allowed_pages = [item[0] for item in menu_items]

    if st.session_state.get("current_page") not in allowed_pages:
        st.session_state["current_page"] = allowed_pages[0]

    with st.sidebar:
        st.markdown("### 🎓 Smart Campus AI")
        st.caption("Mount Zion Institutional Assistant")
        st.divider()

        st.markdown(f"**{user.get('full_name', 'User')}**")
        st.caption(f"{user.get('email', '')}")
        dept = user.get("department_code")
        st.caption(f"Role: `{role}`" + (f" | Dept: `{dept}`" if dept else ""))

        st.divider()
        st.markdown("#### Navigation")
        current_page = st.session_state.get("current_page", "Dashboard")
        for page_name, icon in menu_items:
            btn_type = "primary" if page_name == current_page else "secondary"
            if st.button(
                f"{icon}  {page_name}",
                key=f"nav_{page_name}",
                use_container_width=True,
                type=btn_type,
            ):
                navigate_to(page_name)
                st.rerun()

        st.divider()
        st.caption(f"API: `{get_api_base_url()}`")
        if st.button("🚪 Sign Out", use_container_width=True):
            try:
                auth_service.logout()
            except Exception:
                pass
            clear_auth_session()
            st.rerun()

    return str(st.session_state.get("current_page", "Dashboard"))
