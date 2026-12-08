"""Student registration view with dynamic department and semester selection."""

from __future__ import annotations

import streamlit as st

from components.header import render_page_header
from services import auth_service
from utils.error_handler import format_api_error
from utils.session_manager import set_auth_session
from utils.validators import (
    validate_email,
    validate_password,
    validate_register_number,
    validate_required_text,
)


def render_register() -> None:
    """Render student self-registration form backed by /api/auth/departments."""
    render_page_header(
        "Student Registration",
        "Register your institutional student account to access Smart Campus AI.",
    )

    try:
        departments = auth_service.get_departments()
    except Exception as exc:
        st.error(f"Unable to load departments: {format_api_error(exc)}")
        if st.button("Back to Login"):
            st.session_state["auth_mode"] = "login"
            st.rerun()
        return

    if not departments:
        st.warning("No departments are currently configured. Please contact an administrator.")
        return

    dept_map = {f"{d['code']} — {d['name']}": d for d in departments}
    selected_dept_label = st.selectbox("Department", options=list(dept_map.keys()))
    selected_dept = dept_map[selected_dept_label]
    max_sem = int(selected_dept.get("max_semester") or 8)

    with st.form("register_form"):
        col1, col2 = st.columns(2)
        with col1:
            full_name = st.text_input("Full Name", placeholder="e.g., Arun Kumar")
            email = st.text_input("Email Address", placeholder="student@mountzion.ac.in")
            register_number = st.text_input("Register Number", placeholder="e.g., MZ2026CSE001")
        with col2:
            semester = st.selectbox("Semester", options=list(range(1, max_sem + 1)))
            section = st.selectbox("Section", options=["A", "B", "C", "D"])
            batch_year = st.number_input("Batch Year", min_value=2018, max_value=2035, value=2026, step=1)

        password = st.text_input("Password", type="password", placeholder="Minimum 8 characters")
        confirm_password = st.text_input("Confirm Password", type="password")
        submitted = st.form_submit_button("Register & Sign In", type="primary", use_container_width=True)

    if submitted:
        checks = [
            validate_required_text(full_name, "Full Name", 2),
            validate_email(email),
            validate_register_number(register_number),
            validate_password(password, min_length=8),
        ]
        failed = [msg for ok, msg in checks if not ok]
        if password != confirm_password:
            failed.append("Passwords do not match.")

        if failed:
            for msg in failed:
                st.error(msg)
        else:
            payload = {
                "full_name": full_name.strip(),
                "email": email.strip(),
                "register_number": register_number.strip().upper(),
                "department_id": selected_dept["id"],
                "semester": int(semester),
                "section": section,
                "batch_year": int(batch_year),
                "password": password,
            }
            try:
                with st.spinner("Creating your student account..."):
                    res = auth_service.register_student(payload)
                token = res.get("access_token")
                user = res.get("user")
                if token and user:
                    set_auth_session(token, user)
                    st.success("Account created! Redirecting to dashboard...")
                    st.rerun()
                else:
                    st.success("Registration successful. Please sign in.")
                    st.session_state["auth_mode"] = "login"
                    st.rerun()
            except Exception as exc:
                st.error(format_api_error(exc))

    if st.button("← Back to Sign In"):
        st.session_state["auth_mode"] = "login"
        st.rerun()
