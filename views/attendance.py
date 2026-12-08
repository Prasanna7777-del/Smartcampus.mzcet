"""Student Attendance view."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.charts import bar_chart
from components.header import render_page_header
from services import campus_service
from utils.error_handler import handle_api_error


def render_attendance() -> None:
    """Render authenticated student's subject-wise and daily attendance."""
    render_page_header(
        "My Attendance",
        "Track your subject-wise attendance percentage and recent class records.",
    )

    try:
        data = campus_service.get_attendance_me()
    except Exception as exc:
        handle_api_error(exc, "Failed to load attendance")
        return

    overall = data.get("overall_percentage", 0.0)
    st.metric("Overall Attendance Percentage", f"{overall:.1f}%")

    subjects = data.get("subjects", [])
    if subjects:
        df_sub = pd.DataFrame(subjects)
        if {"subject_code", "percentage"}.issubset(df_sub.columns):
            st.plotly_chart(
                bar_chart(df_sub, "subject_code", "percentage", "Attendance % by Subject"),
                use_container_width=True,
            )
        st.subheader("Subject Summary")
        st.dataframe(df_sub, use_container_width=True, hide_index=True)

    records = data.get("records", [])
    if records:
        st.subheader("Recent Attendance Records")
        st.dataframe(pd.DataFrame(records), use_container_width=True, hide_index=True)
    elif not subjects:
        st.info("No attendance records found yet.")
