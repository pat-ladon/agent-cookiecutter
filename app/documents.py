from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

from .config import get_settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Document:
    doc_id: str
    title: str
    content: str
    source_path: str


class DocumentStore:
    def __init__(self) -> None:
        self._docs: list[Document] = []
        self._loaded = False

    def load(self, force: bool = False) -> None:
        if self._loaded and not force:
            return
        settings = get_settings()
        extensions = self._parse_extensions(settings.documents_extensions)
        docs: list[Document] = []

        if settings.documents_dir:
            docs_dir = Path(settings.documents_dir).expanduser()
            if docs_dir.exists():
                for path in docs_dir.rglob("*"):
                    if path.is_file() and path.suffix.lower() in extensions:
                        docs.append(self._read_doc(path))
            else:
                logger.warning("DOCUMENTS_DIR not found: %s", docs_dir)

        if settings.documents_paths:
            for raw_path in settings.documents_paths.split(","):
                path = Path(raw_path.strip()).expanduser()
                if path.is_file():
                    docs.append(self._read_doc(path))
                else:
                    logger.warning("DOCUMENTS_PATHS entry not found: %s", path)

        self._docs = docs
        self._loaded = True

    def list_documents(self) -> list[Document]:
        if not self._loaded:
            self.load()
        return list(self._docs)

    def retrieve(self, query: str, top_k: int | None = None) -> list[Document]:
        if not self._loaded:
            self.load()
        if not query.strip():
            return []
        settings = get_settings()
        limit = top_k or settings.top_k
        scored = []
        query_terms = self._tokenize(query)
        for doc in self._docs:
            doc_terms = self._tokenize(doc.content)
            score = len(query_terms.intersection(doc_terms))
            if score:
                scored.append((score, doc))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [doc for _, doc in scored[:limit]]

    @staticmethod
    def _parse_extensions(raw: str) -> set[str]:
        return {ext.strip().lower() for ext in raw.split(",") if ext.strip()}

    @staticmethod
    def _read_doc(path: Path) -> Document:
        content = path.read_text(encoding="utf-8", errors="ignore")
        return Document(
            doc_id=path.stem,
            title=path.name,
            content=content,
            source_path=str(path),
        )

    @staticmethod
    def _tokenize(text: str) -> set[str]:
        clean = "".join(ch.lower() if ch.isalnum() else " " for ch in text)
        return {token for token in clean.split() if token}


DOCUMENT_STORE = DocumentStore()
