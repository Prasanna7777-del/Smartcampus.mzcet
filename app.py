"""Main Streamlit entrypoint and role-based router for Smart Campus AI."""

from __future__ import annotations

import streamlit as st

from components.header import inject_custom_css
from components.sidebar import render_sidebar
from utils.session_manager import (
    get_config_value,
    get_user_role,
    init_session_state,
    is_authenticated,
)
from views.admin_dashboard import render_admin_dashboard
from views.agent_monitor import render_agent_monitor
from views.ai_assistant import render_ai_assistant
from views.attendance import render_attendance
from views.complaints import render_complaints_and_leave
from views.dataset_management import render_dataset_management
from views.document_center import render_document_center
from views.faculty_dashboard import render_faculty_dashboard
from views.hod_dashboard import render_hod_dashboard
from views.login import render_login
from views.model_evaluation import render_model_evaluation
from views.model_training import render_model_training
from views.profile_settings import render_profile_settings
from views.register import render_register
from views.student_dashboard import render_student_dashboard
from views.system_status import render_system_status
from views.timetable import render_timetable


def _render_dashboard_for_role(role: str) -> None:
    if role == "Admin":
        render_admin_dashboard()
    elif role == "Faculty":
        render_faculty_dashboard()
    elif role == "HOD":
        render_hod_dashboard()
    else:
        render_student_dashboard()


def main() -> None:
    app_title = str(get_config_value("APP_TITLE", "Smart Campus AI"))
    st.set_page_config(
        page_title=app_title,
        page_icon="🎓",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    init_session_state()
    inject_custom_css()

    if not is_authenticated():
        if st.session_state.get("auth_mode") == "register":
            render_register()
        else:
            render_login()
        return

    page = render_sidebar()
    role = get_user_role()

    routes = {
        "Dashboard": lambda: _render_dashboard_for_role(role),
        "AI Assistant": render_ai_assistant,
        "Document Center": render_document_center,
        "Dataset Management": render_dataset_management,
        "Model Training": render_model_training,
        "Model Evaluation": render_model_evaluation,
        "Attendance": render_attendance,
        "Timetable": render_timetable,
        "Complaints & Leave": render_complaints_and_leave,
        "Agent Monitor": render_agent_monitor,
        "System Status": render_system_status,
        "Profile & Settings": render_profile_settings,
    }

    handler = routes.get(page, lambda: _render_dashboard_for_role(role))
    handler()


if __name__ == "__main__":
    main()
