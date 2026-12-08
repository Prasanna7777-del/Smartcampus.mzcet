"""Document Center & RAG Knowledge Base view."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.header import render_page_header
from services import campus_service
from utils.error_handler import handle_api_error
from utils.session_manager import get_user_role


def render_document_center() -> None:
    """Render institutional RAG document search, listing, and Admin upload/indexing."""
    render_page_header(
        "Document Center & RAG Knowledge Base",
        "Semantic search over institutional policies, circulars, syllabi, and handbooks.",
    )

    role = get_user_role()
    tab_search, tab_docs = st.tabs(["🔎 Semantic RAG Search", "📁 Indexed Documents"])

    with tab_search:
        query = st.text_input("Ask a question across institutional documents", placeholder="e.g., exam attendance rules")
        top_k = st.slider("Top matching passages", min_value=1, max_value=10, value=5)
        if st.button("Search Knowledge Base", type="primary") and query.strip():
            try:
                with st.spinner("Retrieving relevant passages..."):
                    res = campus_service.query_documents(query.strip(), top_k=top_k)
                answer = res.get("answer")
                if answer:
                    st.markdown("#### Synthesized Answer")
                    st.info(answer)
                matches = res.get("matches") or res.get("results") or []
                if matches:
                    st.markdown("#### Retrieved Passages")
                    for idx, m in enumerate(matches, start=1):
                        title = m.get("title") or m.get("document_title") or f"Match {idx}"
                        score = m.get("score")
                        score_str = f" (score: {score:.3f})" if isinstance(score, (int, float)) else ""
                        with st.expander(f"{idx}. {title}{score_str}", expanded=(idx == 1)):
                            st.write(m.get("content") or m.get("text") or m)
                elif not answer:
                    st.info("No matching passages found for your role.")
            except Exception as exc:
                handle_api_error(exc, "Document query failed")

    with tab_docs:
        if role == "Admin":
            with st.expander("📤 Upload & Index New Document (Admin)", expanded=False):
                with st.form("upload_doc_form"):
                    title = st.text_input("Document Title")
                    access_role = st.selectbox(
                        "Access Role",
                        options=["Public", "Student", "Faculty", "HOD", "Admin"],
                    )
                    uploaded = st.file_uploader("Select PDF, DOCX, or TXT", type=["pdf", "docx", "txt"])
                    submit_doc = st.form_submit_button("Upload & Index", type="primary")

                if submit_doc:
                    if not uploaded or len(title.strip()) < 2:
                        st.error("Please provide a valid title and file.")
                    else:
                        try:
                            with st.spinner("Extracting, chunking, and indexing into ChromaDB..."):
                                doc = campus_service.upload_document(
                                    uploaded.getvalue(),
                                    uploaded.name,
                                    title.strip(),
                                    access_role=access_role,
                                )
                            st.success(f"Indexed '{doc.get('title')}' successfully.")
                            st.rerun()
                        except Exception as exc:
                            handle_api_error(exc, "Document upload failed")

        try:
            docs = campus_service.list_documents()
            if not docs:
                st.info("No documents available for your role.")
                return

            df_docs = pd.DataFrame(docs)
            cols = [c for c in ["id", "title", "file_name", "access_role", "chunk_count", "created_at"] if c in df_docs.columns]
            st.dataframe(df_docs[cols] if cols else df_docs, use_container_width=True, hide_index=True)

            if role == "Admin":
                doc_map = {f"#{d['id']} — {d['title']}": d["id"] for d in docs}
                selected_doc = st.selectbox("Manage Document", options=list(doc_map.keys()))
                c1, c2 = st.columns(2)
                if c1.button("🔄 Re-index Selected", use_container_width=True):
                    try:
                        campus_service.reindex_document(doc_map[selected_doc])
                        st.success("Document re-indexed.")
                        st.rerun()
                    except Exception as exc:
                        handle_api_error(exc, "Re-index failed")
                if c2.button("🗑️ Delete Selected", use_container_width=True):
                    try:
                        campus_service.delete_document(doc_map[selected_doc])
                        st.success("Document deleted.")
                        st.rerun()
                    except Exception as exc:
                        handle_api_error(exc, "Delete failed")
        except Exception as exc:
            handle_api_error(exc, "Failed to list documents")
