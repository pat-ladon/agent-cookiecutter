from __future__ import annotations

from google import genai

from .config import get_settings

_CLIENT: genai.Client | None = None


def get_client() -> genai.Client:
    global _CLIENT
    if _CLIENT is None:
        settings = get_settings()
        if not settings.google_cloud_project or not settings.google_cloud_location:
            raise RuntimeError("GOOGLE_CLOUD_PROJECT and GOOGLE_CLOUD_LOCATION are required for Vertex AI.")
        _CLIENT = genai.Client(
            vertexai=True,
            project=settings.google_cloud_project,
            location=settings.google_cloud_location,
        )
    return _CLIENT


def generate_response(prompt: str) -> str:
    settings = get_settings()
    client = get_client()
    response = client.models.generate_content(
        model=settings.model_name,
        contents=prompt,
    )
    return response.text or ""
