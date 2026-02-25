"""
main.py
───────
FastAPI application exposing the banking agent as a REST chatbot endpoint.
"""

from __future__ import annotations

import logging
import sys
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langchain_core.messages import HumanMessage
from pydantic import BaseModel

from .agent.graph import compiled_graph, AgentState
from .config import settings

# ─────────────────────────────────────────────────────────────────────────────
# Logging
# ─────────────────────────────────────────────────────────────────────────────
logging.basicConfig(
    stream=sys.stdout,
    level=getattr(logging, settings.LOG_LEVEL, logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s – %(message)s",
)
logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# App lifecycle
# ─────────────────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Banking Agent starting up.")
    yield
    logger.info("Banking Agent shutting down.")


app = FastAPI(
    title="Banking Fraud Detection Agent",
    description="AI agent powered by LangGraph + Qwen3 (LM Studio) for client behaviour analysis.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────────────────────────────────────────
# Request / Response schemas
# ─────────────────────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"


class ChatResponse(BaseModel):
    reply: str
    report_path: str | None = None
    status: str | None = None
    risk_level: str | None = None
    error: str | None = None


# ─────────────────────────────────────────────────────────────────────────────
# Endpoints
# ─────────────────────────────────────────────────────────────────────────────

@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Accept a bank-agent prompt, run the LangGraph pipeline, and return the result.

    Example prompt:
        "Analyse the behaviour of account ACC_ML001"
    """
    logger.info("Received message: %s", request.message)

    initial_state: AgentState = {
        "messages": [HumanMessage(content=request.message)],
        "account_id": None,
        "transactions_raw": None,
        "analysis_result": None,
        "report_path": None,
        "error": None,
    }

    try:
        final_state = await compiled_graph.ainvoke(initial_state)
    except Exception as exc:
        logger.exception("Graph execution failed")
        raise HTTPException(status_code=500, detail=str(exc))

    # Extract the last AI message as the reply
    from langchain_core.messages import AIMessage
    ai_messages = [m for m in final_state["messages"] if isinstance(m, AIMessage)]
    reply = ai_messages[-1].content if ai_messages else "No response generated."

    analysis = final_state.get("analysis_result") or {}

    return ChatResponse(
        reply=reply,
        report_path=final_state.get("report_path"),
        status=analysis.get("status"),
        risk_level=analysis.get("risk_level"),
        error=final_state.get("error"),
    )


# ─────────────────────────────────────────────────────────────────────────────
# Entry point (for local dev: python -m src.main)
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    uvicorn.run(
        "src.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True,
        log_level=settings.LOG_LEVEL.lower(),
    )
