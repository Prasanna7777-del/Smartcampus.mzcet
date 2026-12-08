"""Complaints, Leave Requests & Faculty Appointments view."""

from __future__ import annotations

from datetime import date

import pandas as pd
import streamlit as st

from components.header import render_page_header
from services import campus_service
from utils.error_handler import handle_api_error
from utils.session_manager import get_user_role


def render_complaints_and_leave() -> None:
    """Render Complaints, Leave Requests, and Faculty Appointments workflows."""
    render_page_header(
        "Campus Automation: Complaints, Leave & Appointments",
        "Submit and track complaints, leave requests, and faculty appointments with confirmation.",
    )

    role = get_user_role()
    tab_cmp, tab_leave, tab_appt = st.tabs(
        ["🛠️ Complaints", "🏖️ Leave Requests", "📅 Faculty Appointments"]
    )

    with tab_cmp:
        with st.expander("➕ Submit New Complaint", expanded=False):
            with st.form("complaint_form"):
                title = st.text_input("Complaint Title", placeholder="e.g., Lab Projector Not Working")
                category = st.selectbox("Category", ["Infrastructure", "Academic", "Hostel", "IT Support", "Other"])
                priority = st.selectbox("Priority", ["Low", "Medium", "High", "Urgent"])
                location = st.text_input("Location", value="Campus General")
                description = st.text_area("Description")
                confirmed = st.checkbox("I confirm submission of this complaint", value=True)
                submit_cmp = st.form_submit_button("Submit Complaint", type="primary")

            if submit_cmp:
                if len(title.strip()) < 3 or len(description.strip()) < 5:
                    st.error("Please provide a valid title and description.")
                else:
                    try:
                        res = campus_service.create_complaint(
                            {
                                "title": title.strip(),
                                "category": category,
                                "priority": priority,
                                "location": location.strip(),
                                "description": description.strip(),
                                "confirmed": confirmed,
                            }
                        )
                        if res.get("complaint_code"):
                            st.success(f"Complaint submitted: {res['complaint_code']}")
                        else:
                            st.info(res.get("message", "Preview generated."))
                    except Exception as exc:
                        handle_api_error(exc, "Failed to submit complaint")

        try:
            items = (
                campus_service.list_all_complaints()
                if role in {"Admin", "HOD"}
                else campus_service.list_my_complaints()
            )
            if items:
                st.dataframe(pd.DataFrame(items), use_container_width=True, hide_index=True)
                if role == "Admin":
                    cmp_map = {f"#{c['id']} — {c.get('complaint_code', '')}: {c.get('title', '')}": c["id"] for c in items}
                    sel = st.selectbox("Update Complaint Status (Admin)", options=list(cmp_map.keys()))
                    new_status = st.selectbox("New Status", ["Submitted", "In Progress", "Resolved", "Closed"])
                    notes = st.text_input("Resolution Notes")
                    if st.button("Update Complaint", type="primary"):
                        try:
                            campus_service.update_complaint(
                                cmp_map[sel],
                                {"status": new_status, "resolution_notes": notes, "confirmed": True},
                            )
                            st.success("Complaint updated.")
                            st.rerun()
                        except Exception as exc:
                            handle_api_error(exc, "Update failed")
            else:
                st.info("No complaints found.")
        except Exception as exc:
            handle_api_error(exc, "Failed to load complaints")

    with tab_leave:
        with st.expander("➕ Submit Leave Request", expanded=False):
            with st.form("leave_form"):
                leave_type = st.selectbox("Leave Type", ["Medical", "Personal", "On-Duty", "Academic"])
                start_d = st.date_input("Start Date", value=date.today())
                end_d = st.date_input("End Date", value=date.today())
                reason = st.text_area("Reason")
                submit_lv = st.form_submit_button("Submit Leave Request", type="primary")

            if submit_lv:
                if len(reason.strip()) < 5:
                    st.error("Please enter a valid reason.")
                else:
                    try:
                        res = campus_service.create_leave_request(
                            {
                                "leave_type": leave_type,
                                "start_date": start_d.isoformat(),
                                "end_date": end_d.isoformat(),
                                "reason": reason.strip(),
                                "confirmed": True,
                            }
                        )
                        st.success(f"Leave request submitted (#{res.get('id', '')}).")
                    except Exception as exc:
                        handle_api_error(exc, "Failed to submit leave request")

        try:
            leaves = (
                campus_service.list_all_leave_requests()
                if role in {"Admin", "HOD"}
                else campus_service.list_my_leave_requests()
            )
            if leaves:
                st.dataframe(pd.DataFrame(leaves), use_container_width=True, hide_index=True)
                if role in {"Admin", "HOD"}:
                    lv_map = {f"#{l['id']} — {l.get('leave_type', '')} ({l.get('status', '')})": l["id"] for l in leaves}
                    sel_lv = st.selectbox("Review Leave Request", options=list(lv_map.keys()))
                    decision = st.selectbox("Decision", ["Approved", "Rejected"])
                    if st.button("Submit Leave Decision", type="primary"):
                        try:
                            campus_service.review_leave_request(
                                lv_map[sel_lv],
                                {"status": decision, "confirmed": True},
                            )
                            st.success("Leave decision saved.")
                            st.rerun()
                        except Exception as exc:
                            handle_api_error(exc, "Review failed")
            else:
                st.info("No leave requests found.")
        except Exception as exc:
            handle_api_error(exc, "Failed to load leave requests")

    with tab_appt:
        try:
            appts = campus_service.list_my_appointments()
            if appts:
                st.dataframe(pd.DataFrame(appts), use_container_width=True, hide_index=True)
            else:
                st.info("No appointments scheduled.")
        except Exception as exc:
            handle_api_error(exc, "Failed to load appointments")
