"""Timetable view for Student, Faculty, and HOD."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.header import render_page_header
from services import campus_service
from utils.error_handler import handle_api_error


def render_timetable() -> None:
    """Render authenticated user's class/teaching timetable."""
    render_page_header(
        "Class & Teaching Timetable",
        "Your weekly schedule retrieved from the institutional database.",
    )

    try:
        slots = campus_service.get_timetable_me()
    except Exception as exc:
        handle_api_error(exc, "Failed to load timetable")
        return

    if not slots:
        st.info("No timetable slots assigned yet.")
        return

    df = pd.DataFrame(slots)
    if "day_of_week" in df.columns:
        days = ["All"] + sorted(df["day_of_week"].dropna().unique().tolist())
        selected_day = st.selectbox("Filter by Day", options=days)
        if selected_day != "All":
            df = df[df["day_of_week"] == selected_day]

    st.dataframe(df, use_container_width=True, hide_index=True)
