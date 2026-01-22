import os
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    google_cloud_project: str
    google_cloud_location: str
    model_name: str
    documents_dir: str
    documents_paths: str
    documents_extensions: str
    max_context_chars: int
    top_k: int


_SETTINGS: Settings | None = None


def get_settings() -> Settings:
    global _SETTINGS
    if _SETTINGS is None:
        load_dotenv()
        _SETTINGS = Settings(
            google_cloud_project=os.getenv("GOOGLE_CLOUD_PROJECT", "").strip(),
            google_cloud_location=os.getenv("GOOGLE_CLOUD_LOCATION", "").strip(),
            model_name=os.getenv("MODEL_NAME", "gemini-2.5-flash").strip(),
            documents_dir=os.getenv("DOCUMENTS_DIR", "app/data").strip(),
            documents_paths=os.getenv("DOCUMENTS_PATHS", "").strip(),
            documents_extensions=os.getenv("DOCUMENTS_EXTENSIONS", ".md,.txt,.csv").strip(),
            max_context_chars=int(os.getenv("MAX_CONTEXT_CHARS", "4000")),
            top_k=int(os.getenv("TOP_K", "3")),
        )
    return _SETTINGS


def reset_settings() -> None:
    global _SETTINGS
    _SETTINGS = None
