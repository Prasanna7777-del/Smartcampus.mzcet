"""AI Assistant view with Multi-Agent Chat, Voice STT/TTS, Image OCR, and PDF Intelligence."""

from __future__ import annotations

import uuid

import streamlit as st

from components.header import render_page_header
from services import chat_service
from utils.error_handler import handle_api_error


def render_ai_assistant() -> None:
    """Render conversational AI Assistant and multimodal intelligence tools."""
    render_page_header(
        "Smart Campus AI Assistant",
        "Multi-Agent LangGraph Orchestrator • Ollama Qwen2.5:3B • RAG & Multimodal Intelligence",
    )

    tab_chat, tab_voice, tab_image, tab_pdf = st.tabs(
        ["💬 Chat Assistant", "🎙️ Voice STT / TTS", "🖼️ Image OCR", "📄 PDF Intelligence"]
    )

    with tab_chat:
        col_ctrl1, col_ctrl2, col_ctrl3 = st.columns([1.2, 1.2, 1.0])
        with col_ctrl1:
            use_agents = st.toggle("Enable Multi-Agent Routing", value=True)
        with col_ctrl2:
            if st.button("Load Recent History", use_container_width=True):
                try:
                    history = chat_service.get_chat_history(
                        session_id=st.session_state["chat_session_id"], limit=30
                    )
                    loaded = []
                    for msg in history:
                        loaded.append(
                            {
                                "role": msg.get("role", "assistant"),
                                "content": msg.get("content", ""),
                                "agent": msg.get("agent_name"),
                                "sources": msg.get("sources", []),
                            }
                        )
                    st.session_state["chat_messages"] = loaded
                    st.rerun()
                except Exception as exc:
                    handle_api_error(exc, "Failed to load chat history")
        with col_ctrl3:
            if st.button("New Conversation", use_container_width=True):
                st.session_state["chat_session_id"] = f"st-{uuid.uuid4().hex[:12]}"
                st.session_state["chat_messages"] = []
                st.session_state["pending_action"] = None
                st.rerun()

        # Render existing messages
        for idx, msg in enumerate(st.session_state.get("chat_messages", [])):
            role = msg.get("role", "assistant")
            with st.chat_message("user" if role == "user" else "assistant"):
                if msg.get("agent"):
                    st.caption(f"Agent: `{msg['agent']}`")
                st.markdown(msg.get("content", ""))
                sources = msg.get("sources") or []
                if sources:
                    with st.expander("Sources & Citations"):
                        for src in sources:
                            st.write(f"- {src}")
                if role == "assistant" and msg.get("content"):
                    if st.button("🔊 Speak", key=f"tts_btn_{idx}"):
                        try:
                            wav_bytes = chat_service.speak_text(msg["content"][:500])
                            st.audio(wav_bytes, format="audio/wav")
                        except Exception as exc:
                            handle_api_error(exc, "TTS synthesis failed")

        # Handle pending confirmation action if any
        pending = st.session_state.get("pending_action")
        if pending:
            st.warning(f"Action Confirmation Required: {pending.get('message', 'Proceed?')}")
            c_yes, c_no = st.columns(2)
            if c_yes.button("✅ Confirm Action", type="primary", use_container_width=True):
                try:
                    res = chat_service.send_message(
                        message="Confirm",
                        session_id=st.session_state["chat_session_id"],
                        use_agents=use_agents,
                        confirmed=True,
                        pending_action=pending,
                    )
                    st.session_state["pending_action"] = None
                    st.session_state["chat_messages"].append(
                        {
                            "role": "assistant",
                            "content": res.get("response", res.get("reply", "")),
                            "agent": res.get("agent_used") or res.get("agent"),
                            "sources": res.get("sources", []),
                        }
                    )
                    st.rerun()
                except Exception as exc:
                    handle_api_error(exc, "Failed to confirm action")
            if c_no.button("❌ Cancel", use_container_width=True):
                st.session_state["pending_action"] = None
                st.rerun()

        prompt = st.chat_input("Ask anything about academics, campus, coding, or support...")
        if prompt:
            st.session_state["chat_messages"].append({"role": "user", "content": prompt})
            try:
                with st.spinner("Thinking with Smart Campus AI..."):
                    res = chat_service.send_message(
                        message=prompt,
                        session_id=st.session_state["chat_session_id"],
                        use_agents=use_agents,
                    )
                reply_text = res.get("response") or res.get("reply") or res.get("answer") or ""
                st.session_state["chat_messages"].append(
                    {
                        "role": "assistant",
                        "content": reply_text,
                        "agent": res.get("agent_used") or res.get("agent"),
                        "sources": res.get("sources", []),
                    }
                )
                if res.get("requires_confirmation") and res.get("pending_action"):
                    st.session_state["pending_action"] = res["pending_action"]
                st.rerun()
            except Exception as exc:
                handle_api_error(exc, "Chat request failed")

    with tab_voice:
        st.subheader("Speech-to-Text (Faster-Whisper)")
        lang = st.selectbox("Language", options=["auto", "en", "ta"])
        audio_file = st.file_uploader(
            "Upload audio file (WAV, MP3, WEBM, M4A)",
            type=["wav", "mp3", "webm", "m4a", "ogg"],
        )
        if audio_file and st.button("Transcribe Audio", type="primary"):
            try:
                with st.spinner("Transcribing audio..."):
                    res = chat_service.transcribe_voice(audio_file.read(), audio_file.name, lang)
                st.success("Transcription complete!")
                st.text_area("Transcribed Text", value=res.get("text", ""), height=140)
            except Exception as exc:
                handle_api_error(exc, "Voice transcription failed")

        st.divider()
        st.subheader("Text-to-Speech (Piper TTS)")
        tts_text = st.text_area("Enter text to synthesize", max_chars=500)
        if st.button("Generate Speech") and tts_text.strip():
            try:
                with st.spinner("Synthesizing audio..."):
                    wav = chat_service.speak_text(tts_text.strip())
                st.audio(wav, format="audio/wav")
            except Exception as exc:
                handle_api_error(exc, "Speech synthesis failed")

    with tab_image:
        st.subheader("Notice & Timetable Image OCR")
        ocr_lang = st.selectbox("OCR Language", options=["eng", "tam", "eng+tam"])
        img_file = st.file_uploader("Upload image", type=["png", "jpg", "jpeg", "webp"])
        if img_file:
            st.image(img_file, caption=img_file.name, width=400)
            if st.button("Analyze Image", type="primary"):
                try:
                    with st.spinner("Running OpenCV + Tesseract OCR..."):
                        res = chat_service.analyze_image(img_file.getvalue(), img_file.name, ocr_lang)
                    st.text_area("Extracted Text", value=res.get("extracted_text", ""), height=180)
                    if res.get("summary"):
                        st.info(res["summary"])
                except Exception as exc:
                    handle_api_error(exc, "Image analysis failed")

    with tab_pdf:
        st.subheader("PDF Summary & Date Extraction")
        pdf_file = st.file_uploader("Upload PDF", type=["pdf"])
        index_rag = st.checkbox("Also index into RAG knowledge base (Admin)", value=False)
        pdf_title = st.text_input("Document Title (optional)")
        if pdf_file and st.button("Analyze PDF", type="primary"):
            try:
                with st.spinner("Analyzing PDF document..."):
                    res = chat_service.analyze_pdf(
                        pdf_file.getvalue(),
                        pdf_file.name,
                        index_to_rag=index_rag,
                        title=pdf_title or None,
                    )
                st.markdown("#### Summary")
                st.write(res.get("summary", ""))
                if res.get("key_dates"):
                    st.markdown("#### Key Dates")
                    st.write(res["key_dates"])
            except Exception as exc:
                handle_api_error(exc, "PDF analysis failed")
