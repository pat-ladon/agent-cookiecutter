from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .agent import Agent
from .documents import DOCUMENT_STORE
from .functions import call_function, list_functions

app = FastAPI(title="MCP FastAPI Boilerplate")
agent = Agent()
logger = logging.getLogger(__name__)


class ChatRequest(BaseModel):
    input: str
    session_id: str | None = None
    metadata: dict[str, Any] | None = None


class ChatResponse(BaseModel):
    response_id: str
    output: str
    used_documents: list[dict[str, Any]]
    function_enrichment: dict[str, Any]


class ToolCallRequest(BaseModel):
    arguments: dict[str, Any] | None = None


@app.get("/health")
async def health() -> dict[str, Any]:
    return {"status": "ok", "time": datetime.now(timezone.utc).isoformat()}


@app.on_event("startup")
async def load_documents() -> None:
    DOCUMENT_STORE.load()
    logger.info("Loaded %d documents", len(DOCUMENT_STORE.list_documents()))


@app.get("/mcp/tools")
async def mcp_tools() -> list[dict[str, Any]]:
    return [
        {
            "name": func.name,
            "description": func.description,
            "parameters": func.parameters,
            "auto": func.auto,
        }
        for func in list_functions()
    ]


@app.post("/mcp/tools/{tool_name}")
async def call_tool(tool_name: str, payload: ToolCallRequest) -> dict[str, Any]:
    try:
        return call_function(tool_name, payload.arguments or {})
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/mcp/documents")
async def list_documents() -> list[dict[str, Any]]:
    docs = DOCUMENT_STORE.list_documents()
    return [
        {
            "doc_id": doc.doc_id,
            "title": doc.title,
            "source_path": doc.source_path,
        }
        for doc in docs
    ]


@app.post("/mcp")
@app.post("/mcp/chat")
async def mcp_chat(payload: ChatRequest) -> ChatResponse:
    response = agent.chat(payload.input, payload.session_id, payload.metadata)
    return ChatResponse(
        response_id=response.response_id,
        output=response.output,
        used_documents=[
            {
                "doc_id": doc.doc_id,
                "title": doc.title,
                "source_path": doc.source_path,
            }
            for doc in response.used_documents
        ],
        function_enrichment=response.function_enrichment,
    )
