from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Any

from .config import get_settings
from .documents import DOCUMENT_STORE, Document
from .functions import auto_functions
from .llm import generate_response


@dataclass(frozen=True)
class AgentResponse:
    response_id: str
    output: str
    used_documents: list[Document]
    function_enrichment: dict[str, Any]


class Agent:
    def __init__(self) -> None:
        self.settings = get_settings()

    def chat(self, message: str, session_id: str | None = None, metadata: dict[str, Any] | None = None) -> AgentResponse:
        session_id = session_id or ""
        metadata = metadata or {}
        docs = DOCUMENT_STORE.retrieve(message)
        enrichment = self._run_auto_functions()
        prompt = self._build_prompt(message, docs, enrichment, session_id, metadata)
        output = generate_response(prompt)
        return AgentResponse(
            response_id=str(uuid.uuid4()),
            output=output,
            used_documents=docs,
            function_enrichment=enrichment,
        )

    def _run_auto_functions(self) -> dict[str, Any]:
        payload: dict[str, Any] = {}
        for func in auto_functions():
            payload[func.name] = func.handler({})
        return payload

    def _build_prompt(
        self,
        message: str,
        docs: list[Document],
        enrichment: dict[str, Any],
        session_id: str,
        metadata: dict[str, Any],
    ) -> str:
        context_sections = []
        if docs:
            settings = get_settings()
            context = "\n\n".join(self._trim_doc(doc, settings.max_context_chars) for doc in docs)
            context_sections.append(f"Context documents:\n{context}")
        if enrichment:
            context_sections.append(f"Enrichment data:\n{enrichment}")
        if session_id:
            context_sections.append(f"Session id: {session_id}")
        if metadata:
            context_sections.append(f"Metadata: {metadata}")
        context_block = "\n\n".join(context_sections)

        if context_block:
            return f"You are an MCP agent. Use the context below to answer.\n\n{context_block}\n\nUser: {message}\nAssistant:"
        return f"You are an MCP agent.\n\nUser: {message}\nAssistant:"

    @staticmethod
    def _trim_doc(doc: Document, max_chars: int) -> str:
        content = doc.content
        if len(content) > max_chars:
            content = content[: max_chars - 3] + "..."
        return f"[{doc.title}]\n{content}"
