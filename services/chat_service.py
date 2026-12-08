"""AI Assistant chat and Multimodal AI (Voice STT/TTS, Image OCR, PDF) service."""

from __future__ import annotations

from typing import Any

from services.api_client import api_client


def get_chat_status() -> dict[str, Any]:
    return api_client.get("/api/chat/status")


def get_chat_history(session_id: str | None = None, limit: int = 50) -> list[dict[str, Any]]:
    params: dict[str, Any] = {"limit": limit}
    if session_id:
        params["session_id"] = session_id
    return api_client.get("/api/chat/history", params=params)


def send_message(
    message: str,
    session_id: str,
    use_agents: bool = True,
    confirmed: bool = False,
    pending_action: dict[str, Any] | None = None,
) -> dict[str, Any]:
    payload = {
        "message": message,
        "session_id": session_id,
        "use_agents": use_agents,
        "confirmed": confirmed,
        "pending_action": pending_action,
    }
    return api_client.post("/api/chat/message", json_body=payload, timeout=120.0)


def transcribe_voice(
    audio_bytes: bytes,
    filename: str = "recording.wav",
    language: str = "auto",
) -> dict[str, Any]:
    files = {"file": (filename, audio_bytes)}
    data = {"language": language}
    return api_client.post("/api/voice/transcribe", data=data, files=files, timeout=120.0)


def speak_text(text: str) -> bytes:
    return api_client.post(
        "/api/voice/speak",
        json_body={"text": text},
        raw_response=True,
        timeout=60.0,
    )


def analyze_image(
    image_bytes: bytes,
    filename: str = "image.png",
    lang: str = "eng",
) -> dict[str, Any]:
    files = {"file": (filename, image_bytes)}
    data = {"lang": lang}
    return api_client.post("/api/image/analyze", data=data, files=files, timeout=90.0)


def analyze_pdf(
    pdf_bytes: bytes,
    filename: str = "document.pdf",
    index_to_rag: bool = False,
    title: str | None = None,
    access_role: str = "Public",
) -> dict[str, Any]:
    files = {"file": (filename, pdf_bytes)}
    data: dict[str, Any] = {
        "index_to_rag": str(index_to_rag).lower(),
        "access_role": access_role,
    }
    if title:
        data["title"] = title
    return api_client.post("/api/pdf/analyze", data=data, files=files, timeout=120.0)
