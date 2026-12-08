"""Authentication, registration, and profile REST service."""

from __future__ import annotations

from typing import Any

from services.api_client import api_client


def get_departments() -> list[dict[str, Any]]:
    """Fetch active departments with dynamic max_semester from backend."""
    return api_client.get("/api/auth/departments")


def login(email: str, password: str) -> dict[str, Any]:
    """Authenticate user and return JWT access token + user summary."""
    return api_client.post(
        "/api/auth/login",
        json_body={"email": email.strip(), "password": password},
    )


def register_student(payload: dict[str, Any]) -> dict[str, Any]:
    """Register a new student account."""
    return api_client.post("/api/auth/register", json_body=payload)


def logout() -> dict[str, Any]:
    """Notify backend of logout."""
    return api_client.post("/api/auth/logout")


def get_me() -> dict[str, Any]:
    """Fetch current authenticated user summary."""
    return api_client.get("/api/auth/me")


def update_profile(full_name: str, phone: str | None = None) -> dict[str, Any]:
    """Update authenticated user's full name and phone."""
    return api_client.put(
        "/api/auth/profile",
        json_body={"full_name": full_name.strip(), "phone": phone},
    )


def change_password(current_password: str, new_password: str) -> dict[str, Any]:
    """Change authenticated user's password."""
    return api_client.post(
        "/api/auth/change-password",
        json_body={
            "current_password": current_password,
            "new_password": new_password,
        },
    )
