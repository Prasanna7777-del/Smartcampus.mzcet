"""ML Model Evaluation, Registry Lifecycle & Inference Playground view."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.charts import confusion_matrix_heatmap
from components.header import render_page_header
from services import training_service
from utils.error_handler import handle_api_error


def render_model_evaluation() -> None:
    """Render ML model registry, evaluation metrics, lifecycle actions, and predictions."""
    render_page_header(
        "Model Evaluation & Registry",
        "Inspect model metrics, confusion matrices, activate/rollback versions, and run live predictions.",
    )

    tab_registry, tab_predict = st.tabs(["📦 Model Registry & Metrics", "⚡ Live Inference Playground"])

    with tab_registry:
        try:
            dash = training_service.get_dashboard()
            stats = dash.get("stats", dash)
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Total Models", stats.get("total_models", 0))
            c2.metric("Active Models", stats.get("active_models", 0))
            c3.metric("Total Jobs", stats.get("total_jobs", 0))
            c4.metric("Validated Datasets", stats.get("validated_datasets", 0))
        except Exception as exc:
            handle_api_error(exc, "Failed to load ML dashboard")

        try:
            models = training_service.list_models()
            if not models:
                st.info("No trained models in registry yet.")
            else:
                df_m = pd.DataFrame(models)
                cols = [
                    c for c in ["id", "name", "version", "task_type", "algorithm", "status", "is_active", "accuracy"]
                    if c in df_m.columns
                ]
                st.dataframe(df_m[cols] if cols else df_m, use_container_width=True, hide_index=True)

                m_map = {f"#{m['id']} — {m.get('name', 'Model')} v{m.get('version', '1.0')} ({m.get('status', '')})": m["id"] for m in models}
                selected = st.selectbox("Select Model", options=list(m_map.keys()))
                m_id = m_map[selected]

                b1, b2, b3, b4, b5 = st.columns(5)
                if b1.button("✅ Approve", use_container_width=True):
                    try:
                        training_service.approve_model(m_id)
                        st.success("Model approved.")
                        st.rerun()
                    except Exception as exc:
                        handle_api_error(exc, "Approve failed")
                if b2.button("🚀 Activate", use_container_width=True):
                    try:
                        training_service.activate_model(m_id)
                        st.success("Model activated.")
                        st.rerun()
                    except Exception as exc:
                        handle_api_error(exc, "Activate failed")
                if b3.button("⏸️ Deactivate", use_container_width=True):
                    try:
                        training_service.deactivate_model(m_id)
                        st.info("Model deactivated.")
                        st.rerun()
                    except Exception as exc:
                        handle_api_error(exc, "Deactivate failed")
                if b4.button("⏪ Rollback", use_container_width=True):
                    try:
                        training_service.rollback_model(m_id)
                        st.info("Rolled back.")
                        st.rerun()
                    except Exception as exc:
                        handle_api_error(exc, "Rollback failed")
                if b5.button("🗑️ Delete", use_container_width=True):
                    try:
                        training_service.delete_model(m_id)
                        st.warning("Model deleted.")
                        st.rerun()
                    except Exception as exc:
                        handle_api_error(exc, "Delete failed")

                try:
                    metrics = training_service.get_model_metrics(m_id)
                    st.subheader("Evaluation Metrics")
                    st.json(metrics)
                    cm = metrics.get("confusion_matrix")
                    if isinstance(cm, list) and cm:
                        st.plotly_chart(
                            confusion_matrix_heatmap(cm, metrics.get("labels")),
                            use_container_width=True,
                        )
                except Exception as exc:
                    handle_api_error(exc, "Unable to load model metrics")
        except Exception as exc:
            handle_api_error(exc, "Failed to list models")

    with tab_predict:
        pred_type = st.selectbox(
            "Inference Task",
            options=["Query Classification", "Complaint Classification", "Attendance Risk", "Student Performance"],
        )
        if pred_type in {"Query Classification", "Complaint Classification"}:
            text = st.text_area("Input Text", placeholder="Enter a campus query or complaint description...")
            if st.button("Run Classification", type="primary") and text.strip():
                try:
                    res = (
                        training_service.classify_query(text.strip())
                        if pred_type == "Query Classification"
                        else training_service.classify_complaint(text.strip())
                    )
                    st.json(res)
                except Exception as exc:
                    handle_api_error(exc, "Classification failed")
        elif pred_type == "Attendance Risk":
            col1, col2 = st.columns(2)
            att_pct = col1.number_input("Attendance %", min_value=0.0, max_value=100.0, value=78.0)
            missed = col2.number_input("Classes Missed", min_value=0, max_value=100, value=6)
            if st.button("Predict Attendance Risk", type="primary"):
                try:
                    res = training_service.predict_attendance(
                        {"attendance_percentage": att_pct, "classes_missed": int(missed)}
                    )
                    st.json(res)
                except Exception as exc:
                    handle_api_error(exc, "Prediction failed")
        else:
            col1, col2 = st.columns(2)
            att_pct = col1.number_input("Attendance %", min_value=0.0, max_value=100.0, value=85.0)
            internal = col2.number_input("Internal Marks (out of 50)", min_value=0.0, max_value=50.0, value=40.0)
            if st.button("Predict Performance", type="primary"):
                try:
                    res = training_service.predict_performance(
                        {"attendance_percentage": att_pct, "internal_marks": internal}
                    )
                    st.json(res)
                except Exception as exc:
                    handle_api_error(exc, "Prediction failed")
