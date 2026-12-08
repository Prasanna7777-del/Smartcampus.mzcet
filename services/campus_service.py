"""Campus domain services: dashboards, attendance, timetable, RAG docs, complaints, agents."""

from __future__ import annotations

from typing import Any

from services.api_client import api_client


# --- Health & System Status ---
def get_health() -> dict[str, Any]:
    return api_client.get("/api/health", timeout=10.0)


def get_system_status() -> dict[str, Any]:
    return api_client.get("/api/system/status", timeout=15.0)


# --- Admin ---
def list_users() -> list[dict[str, Any]]:
    return api_client.get("/api/admin/users")


def create_user(payload: dict[str, Any]) -> dict[str, Any]:
    return api_client.post("/api/admin/users", json_body=payload)


def list_admin_departments() -> list[dict[str, Any]]:
    return api_client.get("/api/admin/departments")


def get_analytics(department_id: int | None = None) -> dict[str, Any]:
    params = {"department_id": department_id} if department_id is not None else None
    return api_client.get("/api/admin/analytics", params=params)


# --- Student / Faculty / HOD ---
def get_student_me() -> dict[str, Any]:
    return api_client.get("/api/students/me")


def get_attendance_me() -> dict[str, Any]:
    return api_client.get("/api/attendance/me")


def get_timetable_me() -> list[dict[str, Any]]:
    return api_client.get("/api/timetable/me")


def get_faculty_me() -> dict[str, Any]:
    return api_client.get("/api/faculty/me")


def get_faculty_classes() -> list[dict[str, Any]]:
    return api_client.get("/api/faculty/classes")


def get_subject_students(subject_id: int) -> list[dict[str, Any]]:
    return api_client.get(f"/api/faculty/subjects/{subject_id}/students")


def get_hod_department() -> dict[str, Any]:
    return api_client.get("/api/hod/department")


def get_hod_department_students(department_id: int) -> list[dict[str, Any]]:
    return api_client.get(f"/api/hod/departments/{department_id}/students")


# --- Documents & RAG ---
def list_documents() -> list[dict[str, Any]]:
    return api_client.get("/api/documents")


def upload_document(
    file_bytes: bytes,
    filename: str,
    title: str,
    access_role: str = "Public",
    department_id: int | None = None,
) -> dict[str, Any]:
    files = {"file": (filename, file_bytes)}
    data: dict[str, Any] = {"title": title, "access_role": access_role}
    if department_id is not None:
        data["department_id"] = str(department_id)
    return api_client.post("/api/documents/upload", data=data, files=files, timeout=120.0)


def delete_document(document_id: int) -> dict[str, Any]:
    return api_client.delete(f"/api/documents/{document_id}")


def reindex_document(document_id: int) -> dict[str, Any]:
    return api_client.post(f"/api/documents/{document_id}/reindex", timeout=120.0)


def query_documents(query: str, top_k: int = 5) -> dict[str, Any]:
    return api_client.post("/api/documents/query", json_body={"query": query, "top_k": top_k})


# --- Complaints ---
def create_complaint(payload: dict[str, Any]) -> dict[str, Any]:
    return api_client.post("/api/complaints", json_body=payload)


def list_my_complaints() -> list[dict[str, Any]]:
    return api_client.get("/api/complaints/me")


def list_all_complaints() -> list[dict[str, Any]]:
    return api_client.get("/api/complaints")


def update_complaint(complaint_id: int, payload: dict[str, Any]) -> dict[str, Any]:
    return api_client.patch(f"/api/complaints/{complaint_id}", json_body=payload)


# --- Leave Requests ---
def create_leave_request(payload: dict[str, Any]) -> dict[str, Any]:
    return api_client.post("/api/leave-requests", json_body=payload)


def list_my_leave_requests() -> list[dict[str, Any]]:
    return api_client.get("/api/leave-requests/me")


def list_all_leave_requests() -> list[dict[str, Any]]:
    return api_client.get("/api/leave-requests")


def review_leave_request(leave_id: int, payload: dict[str, Any]) -> dict[str, Any]:
    return api_client.patch(f"/api/leave-requests/{leave_id}", json_body=payload)


# --- Faculty Directory & Appointments ---
def get_faculty_directory() -> list[dict[str, Any]]:
    return api_client.get("/api/faculty/directory")


def create_appointment(payload: dict[str, Any]) -> dict[str, Any]:
    return api_client.post("/api/appointments", json_body=payload)


def list_my_appointments() -> list[dict[str, Any]]:
    return api_client.get("/api/appointments/me")


def review_appointment(appointment_id: int, payload: dict[str, Any]) -> dict[str, Any]:
    return api_client.patch(f"/api/appointments/{appointment_id}", json_body=payload)


# --- Notifications ---
def list_notifications() -> list[dict[str, Any]]:
    return api_client.get("/api/notifications/me")


def mark_notification_read(notification_id: int) -> dict[str, Any]:
    return api_client.patch(f"/api/notifications/{notification_id}/read")


# --- Agents ---
def get_agents_status() -> dict[str, Any]:
    return api_client.get("/api/agents/status")


def get_agent_logs(limit: int = 50) -> list[dict[str, Any]]:
    return api_client.get("/api/agents/logs", params={"limit": limit})
