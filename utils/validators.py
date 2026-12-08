"""Input validation helpers for forms and uploads."""

from __future__ import annotations

import re

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_email(email: str) -> tuple[bool, str]:
    """Validate email format."""
    cleaned = (email or "").strip()
    if not cleaned:
        return False, "Email address is required."
    if not EMAIL_REGEX.match(cleaned):
        return False, "Please enter a valid email address."
    return True, ""


def validate_password(password: str, min_length: int = 8) -> tuple[bool, str]:
    """Validate password length and basic complexity."""
    if not password:
        return False, "Password is required."
    if len(password) < min_length:
        return False, f"Password must be at least {min_length} characters long."
    return True, ""


def validate_register_number(reg_no: str) -> tuple[bool, str]:
    """Validate student register number."""
    cleaned = (reg_no or "").strip()
    if len(cleaned) < 4:
        return False, "Register number must be at least 4 characters."
    if not re.match(r"^[A-Za-z0-9_-]+$", cleaned):
        return False, "Register number may only contain letters, numbers, '-' and '_'."
    return True, ""


def validate_required_text(value: str, label: str, min_len: int = 2) -> tuple[bool, str]:
    """Validate non-empty text field."""
    cleaned = (value or "").strip()
    if len(cleaned) < min_len:
        return False, f"{label} must be at least {min_len} characters."
    return True, ""
