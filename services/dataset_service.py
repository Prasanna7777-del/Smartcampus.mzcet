"""Dataset management, validation, preprocessing, and bulk import service."""

from __future__ import annotations

from typing import Any

from services.api_client import api_client


def list_datasets(dataset_type: str | None = None, page_size: int = 100) -> list[dict[str, Any]]:
    params: dict[str, Any] = {"page_size": page_size}
    if dataset_type:
        params["dataset_type"] = dataset_type
    res = api_client.get("/api/datasets", params=params)
    if isinstance(res, dict):
        return list(res.get("items", []))
    return list(res)


def upload_dataset(
    file_bytes: bytes,
    filename: str,
    name: str,
    dataset_type: str,
    description: str = "",
) -> dict[str, Any]:
    files = {"file": (filename, file_bytes)}
    data = {
        "name": name,
        "dataset_type": dataset_type,
        "description": description,
    }
    return api_client.post("/api/datasets/upload", data=data, files=files, timeout=120.0)


def get_dataset(dataset_id: int) -> dict[str, Any]:
    return api_client.get(f"/api/datasets/{dataset_id}")


def preview_dataset(dataset_id: int, limit: int = 25) -> dict[str, Any]:
    return api_client.get(f"/api/datasets/{dataset_id}/preview", params={"limit": limit})


def get_dataset_columns(dataset_id: int) -> dict[str, Any]:
    return api_client.get(f"/api/datasets/{dataset_id}/columns")


def get_validation_report(dataset_id: int) -> dict[str, Any]:
    return api_client.get(f"/api/datasets/{dataset_id}/validation-report")


def validate_dataset(dataset_id: int) -> dict[str, Any]:
    return api_client.post(f"/api/datasets/{dataset_id}/validate")


def preprocess_dataset(dataset_id: int, options: dict[str, Any] | None = None) -> dict[str, Any]:
    return api_client.post(
        f"/api/datasets/{dataset_id}/preprocess",
        json_body=options or {},
        timeout=120.0,
    )


def delete_dataset(dataset_id: int) -> dict[str, Any]:
    return api_client.delete(f"/api/datasets/{dataset_id}")


def download_dataset(dataset_id: int) -> bytes:
    return api_client.get(f"/api/datasets/{dataset_id}/download", raw_response=True)


def scan_import_folder() -> dict[str, Any]:
    return api_client.get("/api/datasets/import/scan")


def import_all_datasets() -> dict[str, Any]:
    return api_client.post("/api/datasets/import/all", timeout=180.0)


def import_selected_datasets(filenames: list[str]) -> dict[str, Any]:
    return api_client.post(
        "/api/datasets/import/selected",
        json_body={"filenames": filenames},
        timeout=180.0,
    )


def get_import_jobs() -> list[dict[str, Any]]:
    return api_client.get("/api/datasets/import/jobs")


def get_resources() -> dict[str, Any]:
    return api_client.get("/api/datasets/resources")
