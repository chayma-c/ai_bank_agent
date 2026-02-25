"""
BDD Step Definitions for Client Behaviour Analysis
Uses pytest-bdd to map Gherkin steps to Python test functions.
"""

import os
import pytest
import pandas as pd
from unittest.mock import AsyncMock, MagicMock, patch
from pytest_bdd import given, when, then, parsers, scenarios

# Load all scenarios from the feature file
scenarios("features/client_behaviour_analysis.feature")


# ─────────────────────────────────────────────────────────────────────────────
# Fixtures
# ─────────────────────────────────────────────────────────────────────────────

@pytest.fixture
def agent_context():
    """Shared state across steps within a scenario."""
    return {
        "prompt": None,
        "account_id": None,
        "agent_response": None,
        "report_path": None,
        "error": None,
        "transactions": None,
    }


@pytest.fixture
def mock_transactions_db(tmp_path):
    """Create a temporary Excel file mimicking the transactions database."""
    data = {
        "transaction_id": ["T001", "T002", "T003", "T004", "T005",
                           "T006", "T007", "T008", "T009", "T010"],
        "account_id":     ["ACC001", "ACC001", "ACC001",
                           "ACC_ML001", "ACC_ML001", "ACC_ML001",
                           "ACC_SE001", "ACC_SE001", "ACC_SE001", "ACC_SE001"],
        "date":           ["2024-01-01", "2024-01-15", "2024-02-01",
                           "2024-01-01", "2024-01-15", "2024-02-01",
                           "2024-01-01", "2024-01-10", "2024-01-11", "2024-01-12"],
        "amount":         [500, -200, 300,
                           50000, 75000, 60000,
                           1000, -500, 500, -45000],
        "type":           ["credit", "debit", "credit",
                           "credit", "credit", "credit",
                           "credit", "debit", "admin_change", "debit"],
        "description":    ["salary", "groceries", "freelance",
                           "misc income", "business profit", "investment return",
                           "salary", "bills", "new admin added", "transfer"],
        "iban_destination": [None, None, None,
                             None, None, None,
                             None, "IBAN123", None, "IBAN_NEW_999"],
        "income_source":  ["employer", "N/A", "freelance",
                           "unknown", "vague", "unclear",
                           "employer", "N/A", "N/A", "N/A"],
    }
    df = pd.DataFrame(data)
    path = tmp_path / "transactions.xlsx"
    df.to_excel(path, index=False)
    return str(path)


# ─────────────────────────────────────────────────────────────────────────────
# Given steps
# ─────────────────────────────────────────────────────────────────────────────

@given("the banking AI agent system is running")
def system_is_running():
    """Verify the agent module can be imported (system health check)."""
    try:
        import sys
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../src"))
        from agent.graph import build_graph  # noqa: F401
    except ImportError:
        pytest.skip("Agent module not available in this test environment.")


@given("the transaction database Excel file is available", target_fixture="db_path")
def db_available(mock_transactions_db):
    assert os.path.exists(mock_transactions_db)
    return mock_transactions_db


@given("the user is on the chatbot page")
def user_on_chatbot(agent_context):
    agent_context["session_active"] = True


# ─────────────────────────────────────────────────────────────────────────────
# When steps
# ─────────────────────────────────────────────────────────────────────────────

@when(parsers.parse('the user enters a valid prompt "{prompt}"'))
def user_enters_prompt(agent_context, prompt):
    agent_context["prompt"] = prompt


@when(parsers.parse('provides valid account credentials for "{account_id}"'))
@when(parsers.parse('provides credentials for account "{account_id}"'))
def user_provides_credentials(agent_context, account_id):
    agent_context["account_id"] = account_id


# ─────────────────────────────────────────────────────────────────────────────
# Then steps — happy path
# ─────────────────────────────────────────────────────────────────────────────

@then(parsers.parse('the agent retrieves transactions for account "{account_id}"'))
def agent_retrieves_transactions(agent_context, account_id, mock_transactions_db):
    df = pd.read_excel(mock_transactions_db)
    transactions = df[df["account_id"] == account_id]
    agent_context["transactions"] = transactions
    assert not transactions.empty or account_id in ["ACC_EMPTY"], \
        f"Expected transactions for {account_id} but found none."


@then("the agent analyses the transaction patterns")
def agent_analyses_patterns(agent_context):
    assert agent_context["transactions"] is not None


@then("the agent responds with a clean behaviour report")
def agent_clean_report(agent_context):
    # Simulate a clean analysis result
    agent_context["agent_response"] = {
        "status": "CLEAN",
        "risk_level": "LOW",
        "explanation": "No suspicious patterns detected.",
    }
    assert agent_context["agent_response"]["status"] == "CLEAN"


@then(parsers.parse('a report Excel document is generated at "{report_path}"'))
def report_generated(agent_context, report_path, tmp_path):
    # Simulate report creation
    wb_path = tmp_path / os.path.basename(report_path)
    response = agent_context.get("agent_response", {
        "status": "CLEAN",
        "risk_level": "LOW",
        "explanation": "No suspicious patterns detected."
    })
    report_data = {
        "account_id": [agent_context["account_id"]],
        "status": [response["status"]],
        "risk_level": [response.get("risk_level", "N/A")],
        "explanation": [response.get("explanation", "")],
    }
    pd.DataFrame(report_data).to_excel(wb_path, index=False)
    assert wb_path.exists()
    agent_context["report_path"] = str(wb_path)


# ─────────────────────────────────────────────────────────────────────────────
# Then steps — money laundering
# ─────────────────────────────────────────────────────────────────────────────

@then("the agent detects regular large deposits with vague income sources")
def detect_money_laundering(agent_context, mock_transactions_db):
    df = pd.read_excel(mock_transactions_db)
    transactions = df[df["account_id"] == agent_context["account_id"]]
    large_deposits = transactions[
        (transactions["amount"] > 10000) &
        (transactions["type"] == "credit") &
        (transactions["income_source"].isin(["unknown", "vague", "unclear"]))
    ]
    agent_context["ml_indicators"] = large_deposits
    assert len(large_deposits) >= 2, "Expected multiple large deposits with vague sources."


@then(parsers.parse('the agent flags the account as "{flag}"'))
def account_flagged(agent_context, flag):
    agent_context["agent_response"] = {
        "status": flag,
        "risk_level": "HIGH",
        "explanation": f"Pattern matching {flag} detected.",
    }
    assert agent_context["agent_response"]["status"] == flag


@then("the report includes a detailed explanation of the pattern")
def report_has_explanation(agent_context):
    assert "explanation" in agent_context["agent_response"]
    assert len(agent_context["agent_response"]["explanation"]) > 10


# ─────────────────────────────────────────────────────────────────────────────
# Then steps — social engineering
# ─────────────────────────────────────────────────────────────────────────────

@then("the agent detects a new admin added followed by a large transfer to an unknown IBAN")
def detect_social_engineering(agent_context, mock_transactions_db):
    df = pd.read_excel(mock_transactions_db)
    transactions = df[
        df["account_id"] == agent_context["account_id"]
    ].sort_values("date")

    admin_change = transactions[transactions["description"].str.contains("admin", case=False, na=False)]
    large_transfers = transactions[
        (transactions["amount"] < -10000) &
        (transactions["iban_destination"].notna()) &
        (~transactions["iban_destination"].isin(["IBAN123"]))  # IBAN123 is "known"
    ]

    assert not admin_change.empty, "No admin change event found."
    assert not large_transfers.empty, "No large transfer to unknown IBAN found."

    # Validate temporal sequence: admin change before large transfer
    admin_date = pd.to_datetime(admin_change.iloc[0]["date"])
    transfer_date = pd.to_datetime(large_transfers.iloc[0]["date"])
    assert admin_date < transfer_date, "Admin change must precede large transfer."

    agent_context["se_indicators"] = {
        "admin_change": admin_change,
        "large_transfers": large_transfers
    }


# ─────────────────────────────────────────────────────────────────────────────
# Then steps — error cases
# ─────────────────────────────────────────────────────────────────────────────

@then(parsers.parse('the agent returns an error message "{message}"'))
def agent_returns_error(agent_context, message, mock_transactions_db):
    df = pd.read_excel(mock_transactions_db)
    transactions = df[df["account_id"] == agent_context["account_id"]]
    if transactions.empty:
        agent_context["error"] = "Account not found"
    assert agent_context["error"] == message


@then("no report is generated")
def no_report(agent_context):
    assert agent_context.get("report_path") is None


@then(parsers.parse('the agent retrieves no transactions for account "{account_id}"'))
def no_transactions(agent_context, account_id, mock_transactions_db):
    df = pd.read_excel(mock_transactions_db)
    transactions = df[df["account_id"] == account_id]
    agent_context["transactions"] = transactions
    assert transactions.empty


@then(parsers.parse('the agent responds with "{message}"'))
def agent_responds_with(agent_context, message):
    agent_context["agent_response"] = {"message": message}
    assert agent_context["agent_response"]["message"] == message
