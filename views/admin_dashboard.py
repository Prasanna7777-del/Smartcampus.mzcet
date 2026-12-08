"""Administrator Dashboard & User Management view."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.charts import bar_chart, pie_chart
from components.header import render_page_header
from components.status_indicator import render_health_badges
from services import auth_service, campus_service
from utils.error_handler import handle_api_error
from utils.validators import validate_email, validate_password, validate_required_text


def render_admin_dashboard() -> None:
    """Render Admin overview metrics, department analytics, and user provisioning."""
    render_page_header(
        "Administrator Command Center",
        "Campus-wide analytics, department distribution, user provisioning, and live system telemetry.",
    )

    render_health_badges()
    st.divider()

    tab_overview, tab_users, tab_create = st.tabs(
        ["📊 Campus Analytics", "👥 User Directory", "➕ Provision User"]
    )

    with tab_overview:
        try:
            analytics = campus_service.get_analytics()
        except Exception as exc:
            handle_api_error(exc, "Failed to load campus analytics")
            analytics = {}

        if analytics:
            c1, c2, c3, c4, c5 = st.columns(5)
            c1.metric("Students", analytics.get("total_students", 0))
            c2.metric("Faculty", analytics.get("total_faculty", 0))
            c3.metric("Departments", analytics.get("total_departments", 0))
            c4.metric("Documents", analytics.get("total_documents", 0))
            c5.metric("Open Complaints", analytics.get("open_complaints", 0))

            dept_items = analytics.get("departments", [])
            if dept_items:
                df_dept = pd.DataFrame(dept_items)
                col_a, col_b = st.columns(2)
                with col_a:
                    if {"department_code", "student_count"}.issubset(df_dept.columns):
                        st.plotly_chart(
                            bar_chart(df_dept, "department_code", "student_count", "Students by Department"),
                            use_container_width=True,
                        )
                with col_b:
                    if {"department_code", "faculty_count"}.issubset(df_dept.columns):
                        st.plotly_chart(
                            pie_chart(df_dept, "department_code", "faculty_count", "Faculty Distribution"),
                            use_container_width=True,
                        )
                st.dataframe(df_dept, use_container_width=True, hide_index=True)

    with tab_users:
        try:
            users = campus_service.list_users()
            if users:
                df_users = pd.DataFrame(users)
                display_cols = [
                    c for c in ["id", "full_name", "email", "role", "department_code", "is_active"]
                    if c in df_users.columns
                ]
                role_filter = st.multiselect(
                    "Filter by Role",
                    options=sorted(df_users["role"].dropna().unique().tolist()) if "role" in df_users else [],
                )
                if role_filter:
                    df_users = df_users[df_users["role"].isin(role_filter)]
                st.dataframe(df_users[display_cols], use_container_width=True, hide_index=True)
            else:
                st.info("No user records found.")
        except Exception as exc:
            handle_api_error(exc, "Failed to load users")

    with tab_create:
        try:
            depts = auth_service.get_departments()
        except Exception as exc:
            handle_api_error(exc, "Failed to load departments")
            depts = []

        dept_options = {f"{d['code']} — {d['name']}": d["id"] for d in depts}
        with st.form("admin_create_user_form"):
            col1, col2 = st.columns(2)
            with col1:
                full_name = st.text_input("Full Name")
                email = st.text_input("Email")
                role = st.selectbox("Role", options=["Student", "Faculty", "HOD", "Admin"])
                password = st.text_input("Initial Password", type="password")
            with col2:
                dept_label = st.selectbox(
                    "Department (required for non-Admin)",
                    options=["None"] + list(dept_options.keys()),
                )
                register_number = st.text_input("Register Number (Student only, optional)")
                employee_id = st.text_input("Employee ID (Faculty/HOD only, optional)")
                phone = st.text_input("Phone (optional)")

            submitted = st.form_submit_button("Create Account", type="primary")

        if submitted:
            ok_name, err_name = validate_required_text(full_name, "Full Name", 2)
            ok_email, err_email = validate_email(email)
            ok_pwd, err_pwd = validate_password(password, 8)
            if not (ok_name and ok_email and ok_pwd):
                for ok, err in [(ok_name, err_name), (ok_email, err_email), (ok_pwd, err_pwd)]:
                    if not ok:
                        st.error(err)
            elif role != "Admin" and dept_label == "None":
                st.error("Department is required for Student, Faculty, and HOD accounts.")
            else:
                payload = {
                    "full_name": full_name.strip(),
                    "email": email.strip(),
                    "role": role,
                    "password": password,
                    "department_id": dept_options.get(dept_label) if dept_label != "None" else None,
                    "register_number": register_number.strip() or None,
                    "employee_id": employee_id.strip() or None,
                    "phone": phone.strip() or None,
                }
                try:
                    created = campus_service.create_user(payload)
                    st.success(f"Created {created.get('role')} account for {created.get('email')}.")
                except Exception as exc:
                    handle_api_error(exc, "Failed to create user")
