"""User Profile & Password Settings view."""

from __future__ import annotations

import streamlit as st

from components.header import render_page_header
from services import auth_service
from utils.error_handler import handle_api_error
from utils.session_manager import get_current_user
from utils.validators import validate_password, validate_required_text


def render_profile_settings() -> None:
    """Render user profile update and password change forms."""
    render_page_header(
        "Profile & Security Settings",
        "Manage your personal details and update your account password.",
    )

    user = get_current_user() or {}

    col1, col2 = st.columns(2, gap="large")
    with col1:
        st.subheader("Account Profile")
        with st.form("profile_update_form"):
            full_name = st.text_input("Full Name", value=user.get("full_name", ""))
            phone = st.text_input("Phone", value=user.get("phone") or "")
            st.text_input("Email", value=user.get("email", ""), disabled=True)
            st.text_input("Role", value=user.get("role", ""), disabled=True)
            save_profile = st.form_submit_button("Save Profile", type="primary")

        if save_profile:
            ok, err = validate_required_text(full_name, "Full Name", 2)
            if not ok:
                st.error(err)
            else:
                try:
                    updated = auth_service.update_profile(full_name.strip(), phone.strip() or None)
                    st.session_state["user"] = updated
                    st.success("Profile updated successfully.")
                    st.rerun()
                except Exception as exc:
                    handle_api_error(exc, "Profile update failed")

    with col2:
        st.subheader("Change Password")
        with st.form("change_password_form"):
            current_pw = st.text_input("Current Password", type="password")
            new_pw = st.text_input("New Password", type="password")
            confirm_pw = st.text_input("Confirm New Password", type="password")
            save_pw = st.form_submit_button("Update Password", type="primary")

        if save_pw:
            ok, err = validate_password(new_pw, 8)
            if not current_pw:
                st.error("Current password is required.")
            elif not ok:
                st.error(err)
            elif new_pw != confirm_pw:
                st.error("New passwords do not match.")
            else:
                try:
                    auth_service.change_password(current_pw, new_pw)
                    st.success("Password changed successfully.")
                except Exception as exc:
                    handle_api_error(exc, "Password change failed")
