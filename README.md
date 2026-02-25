# 🏦 Banking AI Fraud Detection Agent

An AI-powered banking compliance agent built with **LangGraph + Qwen3 (LM Studio)** that analyses client transaction behaviour and detects patterns indicative of **money laundering**, **social engineering**, or **fraud**.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        Docker Network                           │
│                                                                 │
│  ┌──────────────┐   OpenAI API   ┌─────────────────────────┐   │
│  │   LM Studio  │◄───────────────│    Banking Agent         │   │
│  │  (Qwen3-8B)  │   compatible   │  FastAPI + LangGraph     │   │
│  └──────────────┘                │                          │   │
│                                  │  Graph Flow:             │   │
│  ┌──────────────┐  JSON-RPC MCP  │  validate_input          │   │
│  │  Excel MCP   │◄───────────────│  → fetch_transactions    │   │
│  │   Server     │                │  → analyse_behaviour     │   │
│  │ (openpyxl)   │                │  → generate_report       │   │
│  └──────────────┘                └─────────────────────────┘   │
│         │                                   │                   │
│    /data/transactions.xlsx            /reports/*.xlsx           │
└─────────────────────────────────────────────────────────────────┘
```

### LangGraph State Machine

```
START → validate_input ──(error)──► handle_error → END
              │
              ▼
      fetch_transactions ──(error)──► handle_error → END
              │
              ▼
      analyse_behaviour ──(error)──► handle_error → END
              │
              ▼
       generate_report → END
```

---

## Project Structure

```
banking-agent/
├── src/
│   ├── agent/
│   │   └── graph.py          # LangGraph state machine
│   ├── tools/
│   │   ├── excel_mcp.py      # MCP client for Excel access
│   │   └── report_writer.py  # Excel report generator (openpyxl)
│   ├── utils/
│   │   └── patterns.py       # Fraud heuristic detectors
│   ├── config.py             # Settings (env vars)
│   └── main.py               # FastAPI application
├── mcp_server/
│   └── server.py             # Excel MCP server (JSON-RPC 2.0)
├── tests/
│   ├── features/
│   │   └── client_behaviour_analysis.feature   # BDD Gherkin scenarios
│   └── test_client_behaviour_steps.py          # pytest-bdd step definitions
├── scripts/
│   └── generate_sample_data.py   # Creates sample transactions.xlsx
├── docker/
│   ├── Dockerfile.agent
│   └── Dockerfile.mcp
├── docker-compose.yml
├── requirements.agent.txt
├── requirements.mcp.txt
├── requirements.test.txt
└── .env.example
```

---

## Prerequisites

| Tool | Version | Purpose |
|------|---------|---------|
| Docker Desktop | ≥ 4.x | Container orchestration |
| LM Studio | ≥ 0.3 | Run Qwen3 locally |
| Python | ≥ 3.11 | Local test runner |

---

## Setup Instructions

### Step 1 – Download Qwen3 in LM Studio

1. Open **LM Studio**
2. Search for `qwen3-8b` (or `qwen3-4b` for lower VRAM)
3. Download the GGUF model
4. Note the model identifier (e.g., `qwen3-8b-instruct`)
5. In LM Studio → **Local Server** tab → Start server on port `1234`

> The server exposes an OpenAI-compatible API at `http://localhost:1234/v1`

### Step 2 – Prepare the environment

```bash
git clone <repo-url>
cd banking-agent

# Copy environment config
cp .env.example .env

# Edit .env if needed (defaults work with Docker Compose)
```

### Step 3 – Generate sample data

```bash
pip install pandas openpyxl
python scripts/generate_sample_data.py
# → Creates data/transactions.xlsx
```

The sample data includes three scenarios:
- **ACC001** – Clean client (normal salary + routine spending)
- **ACC_ML001** – Money laundering suspect (repeated large deposits, vague sources)
- **ACC_SE001** – Social engineering victim (admin change → large unknown IBAN transfer)

### Step 4 – Start all services

```bash
docker compose up --build
```

This starts:
| Service | Port | Description |
|---------|------|-------------|
| `lmstudio` | 1234 | Qwen3 inference server |
| `excel-mcp` | 8000 | Excel read/write MCP server |
| `agent` | 8080 | Banking agent API |

> **If LM Studio is running natively** (not in Docker), update `.env`:
> ```
> LM_STUDIO_BASE_URL=http://host.docker.internal:1234/v1
> ```

---

## Usage

### API Endpoint

```http
POST http://localhost:8080/chat
Content-Type: application/json

{
  "message": "Analyse the behaviour of account ACC_ML001",
  "session_id": "agent-session-001"
}
```

### Example Response

```json
{
  "reply": "STATUS: SUSPICIOUS - MONEY LAUNDERING\nRISK LEVEL: HIGH\n\nFINDINGS:\n• 4 large deposits (≥10,000) detected with vague income sources...\n\nRECOMMENDATION: Escalate to compliance team immediately.",
  "report_path": "/reports/ACC_ML001_behaviour_report_20240301_143022.xlsx",
  "status": "SUSPICIOUS - MONEY LAUNDERING",
  "risk_level": "HIGH",
  "error": null
}
```

### Health check

```bash
curl http://localhost:8080/health
curl http://localhost:8000/health
```

---

## Fraud Detection Patterns

### Money Laundering
Triggers when **2 or more** of the following are present:
- Transaction amount ≥ 10,000 (configurable)
- Transaction type is credit/deposit
- Income source is `unknown`, `vague`, `unclear`, `misc`, `other`, or blank

### Social Engineering Victim
Triggers when **all** of the following occur in sequence:
1. An admin change event appears in transactions (`type = admin_change`)
2. Within **30 days** of the admin change, a large outward transfer (≥ 5,000) occurs
3. The destination IBAN was **not seen** in the account's transaction history before the admin change

---

## Running Tests

```bash
# Install test dependencies
pip install -r requirements.test.txt

# Run BDD tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --tb=short
```

### Test Scenarios (Gherkin)

| Scenario | Expected Outcome |
|----------|-----------------|
| Clean client (ACC001) | Status: CLEAN, Risk: LOW |
| Money laundering (ACC_ML001) | Status: SUSPICIOUS – MONEY LAUNDERING |
| Social engineering (ACC_SE001) | Status: SUSPICIOUS – SOCIAL ENGINEERING VICTIM |
| Invalid account | Error: "Account not found" |
| Empty account | Message: "No transactions found" |

---

## Report Output

Each analysis generates a two-sheet Excel report in `/reports/`:

**Sheet 1 – Executive Summary**
- Report metadata (date, account, status, risk level)
- Flags detected
- Full LLM narrative analysis with findings and recommendations

**Sheet 2 – Transaction Detail**
- All transactions for the account
- Auto-filter enabled for easy review
- Color-coded rows (alternating)

---

## Configuration Reference

| Environment Variable | Default | Description |
|---------------------|---------|-------------|
| `LM_STUDIO_BASE_URL` | `http://lmstudio:1234/v1` | LM Studio API endpoint |
| `MODEL_NAME` | `qwen3-8b` | Model identifier in LM Studio |
| `MCP_SERVER_URL` | `http://excel-mcp:8000` | Excel MCP server URL |
| `TRANSACTIONS_FILE` | `/data/transactions.xlsx` | Input transactions file |
| `REPORTS_DIR` | `/reports` | Output directory for reports |
| `LOG_LEVEL` | `INFO` | Logging verbosity |

---

## Extending the System

### Adding new fraud patterns
Edit `src/utils/patterns.py` and add a new detection function following the same signature:
```python
def detect_new_pattern(transactions: List[Dict]) -> Dict:
    return {"detected": bool, "summary": str, ...}
```
Then call it in `src/agent/graph.py` → `analyse_behaviour` node.

### Switching to a different model
Update `MODEL_NAME` in `.env`. Any model served by LM Studio via its OpenAI-compatible endpoint will work.

### Connecting a real database
Replace `ExcelMCPClient.read_sheet()` in `src/tools/excel_mcp.py` with a SQL/API call while keeping the same return type (`List[Dict]`).
