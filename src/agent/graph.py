"""
agent/graph.py
──────────────
LangGraph state machine for the Banking Fraud Detection Agent.

Flow:
  START → validate_input → fetch_transactions → analyse_behaviour → generate_report → END
                ↓ (error)
              handle_error → END
"""

from __future__ import annotations

import logging
from typing import Annotated, Any, Dict, List, Optional, TypedDict

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI  # LM Studio exposes an OpenAI-compatible API
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

from ..tools.excel_mcp import ExcelMCPClient
from ..tools.report_writer import write_behaviour_report
from ..utils.patterns import detect_money_laundering, detect_social_engineering
from ..config import settings

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# State schema
# ─────────────────────────────────────────────────────────────────────────────

class AgentState(TypedDict):
    """Shared state passed between graph nodes."""
    messages: Annotated[List[Any], add_messages]
    account_id: Optional[str]
    transactions_raw: Optional[List[Dict]]
    analysis_result: Optional[Dict]
    report_path: Optional[str]
    error: Optional[str]


# ─────────────────────────────────────────────────────────────────────────────
# LLM client (LM Studio / Qwen3 via OpenAI-compatible endpoint)
# ─────────────────────────────────────────────────────────────────────────────

def _get_llm() -> ChatOpenAI:
    return ChatOpenAI(
        base_url=settings.LM_STUDIO_BASE_URL,  # e.g. http://lmstudio:1234/v1
        api_key="lm-studio",                    # LM Studio does not validate the key
        model=settings.MODEL_NAME,              # e.g. "qwen3-8b"
        temperature=0.1,
        max_tokens=2048,
    )


# ─────────────────────────────────────────────────────────────────────────────
# Node implementations
# ─────────────────────────────────────────────────────────────────────────────

async def validate_input(state: AgentState) -> AgentState:
    """Extract and validate the account ID from the latest human message."""
    last_human = next(
        (m for m in reversed(state["messages"]) if isinstance(m, HumanMessage)),
        None,
    )
    if not last_human:
        return {**state, "error": "No user message found."}

    llm = _get_llm()
    extraction_prompt = [
        SystemMessage(content=(
            "You are a banking assistant. Extract the account ID from the user's message. "
            "Reply with ONLY the account ID (e.g. ACC001). "
            "If no account ID is present, reply with 'NONE'."
        )),
        HumanMessage(content=last_human.content),
    ]
    response = await llm.ainvoke(extraction_prompt)
    account_id = response.content.strip()

    if account_id == "NONE" or not account_id:
        return {**state, "error": "Could not extract a valid account ID from the prompt."}

    logger.info("Extracted account_id=%s", account_id)
    return {**state, "account_id": account_id, "error": None}


async def fetch_transactions(state: AgentState) -> AgentState:
    """Use the Excel MCP tool to retrieve transactions for the given account."""
    if state.get("error"):
        return state

    async with ExcelMCPClient() as mcp:
        transactions = await mcp.get_transactions_for_account(
            file_path=settings.TRANSACTIONS_FILE,
            account_id=state["account_id"],
        )

    if transactions is None:
        return {**state, "error": f"Account '{state['account_id']}' not found."}
    if len(transactions) == 0:
        return {**state, "error": f"No transactions found for account '{state['account_id']}'."}

    logger.info("Fetched %d transactions for %s", len(transactions), state["account_id"])
    return {**state, "transactions_raw": transactions}


async def analyse_behaviour(state: AgentState) -> AgentState:
    """
    Run pattern detection heuristics, then ask the LLM to produce
    a structured, human-readable analysis.
    """
    if state.get("error"):
        return state

    transactions = state["transactions_raw"]

    # ── Heuristic pattern detection ──────────────────────────────────────────
    ml_result  = detect_money_laundering(transactions)
    se_result  = detect_social_engineering(transactions)

    flags: List[str] = []
    if ml_result["detected"]:
        flags.append("MONEY LAUNDERING")
    if se_result["detected"]:
        flags.append("SOCIAL ENGINEERING VICTIM")

    status = "SUSPICIOUS - " + " & ".join(flags) if flags else "CLEAN"
    risk   = "HIGH" if flags else "LOW"

    # ── LLM narrative generation ──────────────────────────────────────────────
    llm = _get_llm()
    tx_summary = "\n".join(
        f"- {t['date']} | {t['type']} | {t['amount']} | {t['description']} | IBAN: {t.get('iban_destination','N/A')} | Source: {t.get('income_source','N/A')}"
        for t in transactions[:50]  # truncate for context window safety
    )

    analysis_prompt = [
        SystemMessage(content=(
            "You are a senior banking compliance analyst. "
            "Given the following transaction history, produce a concise compliance report. "
            "Identify any suspicious patterns: sudden large deposits with vague income, "
            "new admin additions followed by large transfers to unknown IBANs. "
            "Be factual, structured, and reference specific transactions. "
            "Format your response as:\n"
            "STATUS: <CLEAN|SUSPICIOUS - ...>\n"
            "RISK LEVEL: <LOW|MEDIUM|HIGH>\n"
            "FINDINGS:\n<bullet points>\n"
            "RECOMMENDATION:\n<text>"
        )),
        HumanMessage(content=(
            f"Account ID: {state['account_id']}\n"
            f"Heuristic flags: {flags or ['None']}\n\n"
            f"Transaction History:\n{tx_summary}"
        )),
    ]

    llm_response = await llm.ainvoke(analysis_prompt)
    narrative = llm_response.content.strip()

    analysis_result = {
        "account_id": state["account_id"],
        "status": status,
        "risk_level": risk,
        "flags": flags,
        "ml_details": ml_result,
        "se_details": se_result,
        "narrative": narrative,
    }

    return {
        **state,
        "analysis_result": analysis_result,
        "messages": state["messages"] + [AIMessage(content=narrative)],
    }


async def generate_report(state: AgentState) -> AgentState:
    """Write the analysis to a professional Excel report."""
    if state.get("error"):
        return state

    report_path = await write_behaviour_report(
        analysis=state["analysis_result"],
        transactions=state["transactions_raw"],
        output_dir=settings.REPORTS_DIR,
    )
    logger.info("Report generated at %s", report_path)
    return {**state, "report_path": report_path}


async def handle_error(state: AgentState) -> AgentState:
    """Produce a user-facing error message."""
    error_msg = state.get("error", "An unknown error occurred.")
    return {
        **state,
        "messages": state["messages"] + [
            AIMessage(content=f"⚠️  {error_msg}")
        ],
    }


# ─────────────────────────────────────────────────────────────────────────────
# Routing
# ─────────────────────────────────────────────────────────────────────────────

def _route_after_validate(state: AgentState) -> str:
    return "handle_error" if state.get("error") else "fetch_transactions"


def _route_after_fetch(state: AgentState) -> str:
    return "handle_error" if state.get("error") else "analyse_behaviour"


def _route_after_analyse(state: AgentState) -> str:
    return "handle_error" if state.get("error") else "generate_report"


# ─────────────────────────────────────────────────────────────────────────────
# Graph assembly
# ─────────────────────────────────────────────────────────────────────────────

def build_graph() -> StateGraph:
    """Construct and compile the LangGraph state machine."""
    graph = StateGraph(AgentState)

    # Nodes
    graph.add_node("validate_input",     validate_input)
    graph.add_node("fetch_transactions", fetch_transactions)
    graph.add_node("analyse_behaviour",  analyse_behaviour)
    graph.add_node("generate_report",    generate_report)
    graph.add_node("handle_error",       handle_error)

    # Edges
    graph.add_edge(START, "validate_input")
    graph.add_conditional_edges("validate_input",     _route_after_validate)
    graph.add_conditional_edges("fetch_transactions", _route_after_fetch)
    graph.add_conditional_edges("analyse_behaviour",  _route_after_analyse)
    graph.add_edge("generate_report", END)
    graph.add_edge("handle_error",    END)

    return graph.compile()


# Singleton compiled graph
compiled_graph = build_graph()
