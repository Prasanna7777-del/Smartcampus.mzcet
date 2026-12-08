"""Faculty Dashboard view."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.header import render_page_header
from services import campus_service
from utils.error_handler import handle_api_error


def render_faculty_dashboard() -> None:
    """Render Faculty profile, assigned classes, and student roster."""
    render_page_header(
        "Faculty Teaching Portal",
        "Manage assigned subjects, view student rosters, and review appointments.",
    )

    try:
        profile = campus_service.get_faculty_me()
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Employee ID", profile.get("employee_id", "-"))
        c2.metric("Department", profile.get("department_code", "-"))
        c3.metric("Designation", profile.get("designation", "-"))
        c4.metric("Office", profile.get("office_room") or "N/A")
    except Exception as exc:
        handle_api_error(exc, "Unable to load faculty profile")

    st.divider()
    st.subheader("Assigned Subjects & Student Rosters")
    try:
        classes = campus_service.get_faculty_classes()
        if not classes:
            st.info("No subjects are currently assigned to your account.")
            return

        df_classes = pd.DataFrame(classes)
        st.dataframe(df_classes, use_container_width=True, hide_index=True)

        subject_map = {f"{s['code']} — {s['name']} (Sem {s['semester']})": s["id"] for s in classes}
        selected = st.selectbox("View Students in Subject", options=list(subject_map.keys()))
        if selected:
            students = campus_service.get_subject_students(subject_map[selected])
            if students:
                st.dataframe(pd.DataFrame(students), use_container_width=True, hide_index=True)
            else:
                st.info("No enrolled students found for this subject.")
    except Exception as exc:
        handle_api_error(exc, "Unable to load assigned classes")
