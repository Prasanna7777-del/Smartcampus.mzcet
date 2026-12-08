"""Dataset Management, Validation, Preprocessing & Bulk Import view (Admin)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.header import render_page_header
from services import dataset_service
from utils.error_handler import handle_api_error


def render_dataset_management() -> None:
    """Render Admin dataset upload, validation, preprocessing, and C:\\All Datasets import."""
    render_page_header(
        "Dataset Management & Bulk Import",
        "Upload, validate, preprocess, and import institutional datasets for ML training.",
    )

    tab_list, tab_upload, tab_import = st.tabs(
        ["🗂️ Registered Datasets", "📤 Upload Dataset", "📥 Bulk Folder Import"]
    )

    with tab_list:
        try:
            datasets = dataset_service.list_datasets()
            if not datasets:
                st.info("No datasets registered yet.")
            else:
                df = pd.DataFrame(datasets)
                cols = [
                    c for c in ["id", "dataset_uid", "dataset_name", "dataset_type", "row_count", "column_count", "validation_status", "created_at"]
                    if c in df.columns
                ]
                st.dataframe(df[cols] if cols else df, use_container_width=True, hide_index=True)

                ds_map = {
                    f"#{d['id']} — {d.get('dataset_name') or d.get('name', 'Dataset')} ({d.get('dataset_type', 'custom')})": d["id"]
                    for d in datasets
                }
                selected = st.selectbox("Select Dataset to Inspect or Process", options=list(ds_map.keys()))
                ds_id = ds_map[selected]

                c1, c2, c3, c4 = st.columns(4)
                if c1.button("👁️ Preview Rows", use_container_width=True):
                    try:
                        prev = dataset_service.preview_dataset(ds_id, limit=25)
                        rows = prev.get("rows") or prev.get("data") or []
                        st.dataframe(pd.DataFrame(rows), use_container_width=True)
                    except Exception as exc:
                        handle_api_error(exc, "Preview failed")

                if c2.button("✅ Validate", use_container_width=True):
                    try:
                        res = dataset_service.validate_dataset(ds_id)
                        st.success("Validation completed.")
                        st.json(res)
                    except Exception as exc:
                        handle_api_error(exc, "Validation failed")

                if c3.button("🧹 Preprocess", use_container_width=True):
                    try:
                        res = dataset_service.preprocess_dataset(ds_id)
                        st.success("Preprocessing completed.")
                        st.json(res)
                    except Exception as exc:
                        handle_api_error(exc, "Preprocessing failed")

                if c4.button("🗑️ Delete", use_container_width=True):
                    try:
                        dataset_service.delete_dataset(ds_id)
                        st.success("Dataset deleted.")
                        st.rerun()
                    except Exception as exc:
                        handle_api_error(exc, "Delete failed")
        except Exception as exc:
            handle_api_error(exc, "Failed to load datasets")

    with tab_upload:
        with st.form("dataset_upload_form"):
            name = st.text_input("Dataset Name", placeholder="e.g., Attendance Records 2026")
            ds_type = st.selectbox(
                "Dataset Type",
                options=["attendance", "performance", "query_classification", "complaint_classification", "custom"],
            )
            description = st.text_area("Description (optional)")
            file = st.file_uploader("Upload CSV, XLSX, or JSON", type=["csv", "xlsx", "json"])
            submit_ds = st.form_submit_button("Upload Dataset", type="primary")

        if submit_ds:
            if not file or len(name.strip()) < 2:
                st.error("Please enter a dataset name and select a file.")
            else:
                try:
                    with st.spinner("Uploading and profiling dataset..."):
                        res = dataset_service.upload_dataset(
                            file.getvalue(),
                            file.name,
                            name.strip(),
                            ds_type,
                            description.strip(),
                        )
                    st.success(f"Uploaded dataset #{res.get('id')} ({res.get('row_count', '?')} rows).")
                    st.rerun()
                except Exception as exc:
                    handle_api_error(exc, "Dataset upload failed")

    with tab_import:
        st.subheader("Scan & Import from Local Dataset Source")
        if st.button("🔍 Scan Import Folder"):
            try:
                scan = dataset_service.scan_import_folder()
                st.session_state["scan_result"] = scan
            except Exception as exc:
                handle_api_error(exc, "Folder scan failed")

        scan_res = st.session_state.get("scan_result")
        if scan_res:
            st.json(scan_res)

        if st.button("📥 Import All Discovered Datasets", type="primary"):
            try:
                with st.spinner("Importing datasets into MySQL..."):
                    res = dataset_service.import_all_datasets()
                st.success("Bulk import completed.")
                st.json(res)
            except Exception as exc:
                handle_api_error(exc, "Bulk import failed")

        try:
            jobs = dataset_service.get_import_jobs()
            if jobs:
                st.markdown("#### Recent Import Jobs")
                st.dataframe(pd.DataFrame(jobs), use_container_width=True, hide_index=True)
        except Exception as exc:
            handle_api_error(exc, "Failed to load import jobs")
