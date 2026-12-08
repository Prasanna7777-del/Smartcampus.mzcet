"""ML Model Training Studio view (Admin)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.header import render_page_header
from services import dataset_service, training_service
from utils.error_handler import handle_api_error


def render_model_training() -> None:
    """Render ML training job configuration, launcher, and live job monitor."""
    render_page_header(
        "ML Model Training Studio",
        "Train classification & prediction models on registered datasets and monitor job logs.",
    )

    tab_train, tab_jobs, tab_hw = st.tabs(
        ["🚀 Launch Training Job", "📋 Training Jobs & Logs", "🖥️ Hardware Check"]
    )

    with tab_train:
        try:
            meta = training_service.get_metadata()
            datasets = dataset_service.list_datasets()
        except Exception as exc:
            handle_api_error(exc, "Unable to load training metadata")
            return

        if not datasets:
            st.warning("No datasets registered. Upload or import a dataset first.")
            return

        ds_map = {
            f"#{d['id']} — {d.get('dataset_name') or d.get('name', 'Dataset')} ({d.get('row_count', 0)} rows)": d
            for d in datasets
        }
        tasks = meta.get("tasks") or meta.get("supported_tasks") or [
            "attendance_risk",
            "student_performance",
            "query_classification",
            "complaint_classification",
        ]
        algos = meta.get("algorithms") or meta.get("supported_algorithms") or [
            "random_forest",
            "logistic_regression",
            "gradient_boosting",
            "xgboost",
            "svm",
        ]

        with st.form("start_training_form"):
            col1, col2 = st.columns(2)
            with col1:
                ds_label = st.selectbox("Dataset", options=list(ds_map.keys()))
                task_type = st.selectbox("Task Type", options=tasks)
                algorithm = st.selectbox("Algorithm", options=algos)
            with col2:
                model_name = st.text_input("Model Name", value="campus_ml_model")
                target_column = st.text_input("Target Column (optional if auto-detected)")
                test_size = st.slider("Test Split Ratio", min_value=0.1, max_value=0.4, value=0.2, step=0.05)

            submitted = st.form_submit_button("Start Training Job", type="primary", use_container_width=True)

        if submitted:
            payload = {
                "dataset_id": ds_map[ds_label]["id"],
                "task_type": task_type,
                "algorithm": algorithm,
                "model_name": model_name.strip() or "campus_ml_model",
                "test_size": float(test_size),
            }
            if target_column.strip():
                payload["target_column"] = target_column.strip()

            try:
                with st.spinner("Submitting ML training job..."):
                    job = training_service.start_training(payload)
                st.success(f"Training job #{job.get('id')} started (status: {job.get('status')}).")
            except Exception as exc:
                handle_api_error(exc, "Failed to start training job")

    with tab_jobs:
        if st.button("🔄 Refresh Jobs"):
            st.rerun()
        try:
            jobs = training_service.list_jobs()
            if not jobs:
                st.info("No training jobs found.")
            else:
                df_jobs = pd.DataFrame(jobs)
                cols = [
                    c for c in ["id", "model_name", "task_type", "algorithm", "status", "progress", "created_at"]
                    if c in df_jobs.columns
                ]
                st.dataframe(df_jobs[cols] if cols else df_jobs, use_container_width=True, hide_index=True)

                job_map = {f"Job #{j['id']} — {j.get('model_name', '')} ({j.get('status', '')})": j["id"] for j in jobs}
                selected_job = st.selectbox("Inspect Job", options=list(job_map.keys()))
                job_id = job_map[selected_job]

                c1, c2, c3, c4 = st.columns(4)
                if c1.button("📜 View Logs", use_container_width=True):
                    try:
                        logs = training_service.get_job_logs(job_id)
                        st.json(logs)
                    except Exception as exc:
                        handle_api_error(exc, "Failed to fetch logs")
                if c2.button("📊 View Report", use_container_width=True):
                    try:
                        report = training_service.get_job_report(job_id)
                        st.json(report)
                    except Exception as exc:
                        handle_api_error(exc, "Failed to fetch report")
                if c3.button("🔁 Retry", use_container_width=True):
                    try:
                        training_service.retry_job(job_id)
                        st.success("Retry triggered.")
                        st.rerun()
                    except Exception as exc:
                        handle_api_error(exc, "Retry failed")
                if c4.button("🛑 Cancel", use_container_width=True):
                    try:
                        training_service.cancel_job(job_id)
                        st.warning("Cancel requested.")
                        st.rerun()
                    except Exception as exc:
                        handle_api_error(exc, "Cancel failed")
        except Exception as exc:
            handle_api_error(exc, "Failed to load training jobs")

    with tab_hw:
        if st.button("Run Hardware Compatibility Check"):
            try:
                hw = training_service.llm_hardware_check()
                st.json(hw)
            except Exception as exc:
                handle_api_error(exc, "Hardware check failed")
