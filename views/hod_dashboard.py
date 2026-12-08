"""HOD Dashboard view."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.header import render_page_header
from services import campus_service
from utils.error_handler import handle_api_error


def render_hod_dashboard() -> None:
    """Render HOD department overview, metrics, and student roster."""
    render_page_header(
        "Head of Department (HOD) Portal",
        "Department-scoped student, faculty, and academic oversight.",
    )

    try:
        overview = campus_service.get_hod_department()
        dept = overview.get("department", {})
        st.subheader(f"{dept.get('code', '')} — {dept.get('name', 'Department')}")

        c1, c2, c3 = st.columns(3)
        c1.metric("Total Students", overview.get("total_students", 0))
        c2.metric("Total Faculty", overview.get("total_faculty", 0))
        c3.metric("Total Subjects", overview.get("total_subjects", 0))

        students = overview.get("students", [])
        if students:
            st.markdown("#### Department Students")
            st.dataframe(pd.DataFrame(students), use_container_width=True, hide_index=True)
        else:
            st.info("No students registered in this department yet.")
    except Exception as exc:
        handle_api_error(exc, "Unable to load department overview")
