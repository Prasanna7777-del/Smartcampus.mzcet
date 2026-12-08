"""Student Dashboard view."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.charts import bar_chart
from components.header import render_page_header
from services import campus_service
from utils.error_handler import handle_api_error


def render_student_dashboard() -> None:
    """Render Student academic summary, attendance overview, and notifications."""
    render_page_header(
        "Student Academic Portal",
        "Your personalized attendance, timetable, and campus notifications.",
    )

    col_profile, col_notif = st.columns([2, 1], gap="large")

    with col_profile:
        try:
            profile = campus_service.get_student_me()
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Register No", profile.get("register_number", "-"))
            c2.metric("Department", profile.get("department_code", "-"))
            c3.metric("Semester", f"Sem {profile.get('semester', '-')} ({profile.get('section', '-')})")
            cgpa = profile.get("cgpa")
            c4.metric("CGPA", f"{cgpa:.2f}" if cgpa is not None else "N/A")
        except Exception as exc:
            handle_api_error(exc, "Unable to load student profile")

        try:
            att = campus_service.get_attendance_me()
            overall = att.get("overall_percentage", 0.0)
            st.metric("Overall Attendance", f"{overall:.1f}%")
            subjects = att.get("subjects", [])
            if subjects:
                df_sub = pd.DataFrame(subjects)
                if {"subject_code", "percentage"}.issubset(df_sub.columns):
                    st.plotly_chart(
                        bar_chart(df_sub, "subject_code", "percentage", "Subject-wise Attendance (%)"),
                        use_container_width=True,
                    )
            else:
                st.info("No attendance records available yet.")
        except Exception as exc:
            handle_api_error(exc, "Unable to load attendance summary")

    with col_notif:
        st.subheader("🔔 Notifications")
        try:
            notifications = campus_service.list_notifications()
            if not notifications:
                st.info("No new notifications.")
            for item in notifications[:8]:
                is_read = item.get("is_read", False)
                prefix = "✓ " if is_read else "• "
                with st.expander(f"{prefix}{item.get('title', 'Notice')}", expanded=not is_read):
                    st.write(item.get("message", ""))
                    if not is_read:
                        if st.button("Mark as Read", key=f"notif_read_{item['id']}"):
                            campus_service.mark_notification_read(item["id"])
                            st.rerun()
        except Exception as exc:
            handle_api_error(exc, "Unable to load notifications")
