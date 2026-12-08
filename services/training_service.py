"""ML model training, job monitoring, registry lifecycle, and inference service."""

from __future__ import annotations

from typing import Any

from services.api_client import api_client


def get_metadata() -> dict[str, Any]:
    return api_client.get("/api/ml/metadata")


def get_dashboard() -> dict[str, Any]:
    return api_client.get("/api/ml/dashboard")


def start_training(payload: dict[str, Any]) -> dict[str, Any]:
    return api_client.post("/api/ml/training/start", json_body=payload, timeout=120.0)


def list_jobs(status: str | None = None) -> list[dict[str, Any]]:
    params = {"status": status} if status else None
    return api_client.get("/api/ml/training/jobs", params=params)


def get_job_status(job_id: int) -> dict[str, Any]:
    return api_client.get(f"/api/ml/training/status/{job_id}")


def get_job_logs(job_id: int) -> dict[str, Any]:
    return api_client.get(f"/api/ml/training/logs/{job_id}")


def cancel_job(job_id: int) -> dict[str, Any]:
    return api_client.post(f"/api/ml/training/cancel/{job_id}")


def retry_job(job_id: int) -> dict[str, Any]:
    return api_client.post(f"/api/ml/training/retry/{job_id}")


def get_job_report(job_id: int) -> dict[str, Any]:
    return api_client.get(f"/api/ml/training/report/{job_id}")


def list_models() -> list[dict[str, Any]]:
    return api_client.get("/api/ml/models")


def get_model(model_id: int) -> dict[str, Any]:
    return api_client.get(f"/api/ml/models/{model_id}")


def get_model_metrics(model_id: int) -> dict[str, Any]:
    return api_client.get(f"/api/ml/models/{model_id}/metrics")


def approve_model(model_id: int) -> dict[str, Any]:
    return api_client.post(f"/api/ml/models/{model_id}/approve")


def activate_model(model_id: int) -> dict[str, Any]:
    return api_client.post(f"/api/ml/models/{model_id}/activate")


def deactivate_model(model_id: int) -> dict[str, Any]:
    return api_client.post(f"/api/ml/models/{model_id}/deactivate")


def rollback_model(model_id: int) -> dict[str, Any]:
    return api_client.post(f"/api/ml/models/{model_id}/rollback")


def delete_model(model_id: int) -> dict[str, Any]:
    return api_client.delete(f"/api/ml/models/{model_id}")


def predict_attendance(payload: dict[str, Any]) -> dict[str, Any]:
    return api_client.post("/api/ml/attendance/predict", json_body=payload)


def predict_performance(payload: dict[str, Any]) -> dict[str, Any]:
    return api_client.post("/api/ml/performance/predict", json_body=payload)


def classify_query(query: str) -> dict[str, Any]:
    return api_client.post("/api/ml/query/classify", json_body={"text": query})


def classify_complaint(text: str) -> dict[str, Any]:
    return api_client.post("/api/ml/complaints/classify", json_body={"text": text})


def llm_hardware_check() -> dict[str, Any]:
    return api_client.get("/api/ml/llm/hardware-check")
