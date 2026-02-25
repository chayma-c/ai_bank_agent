"""
mcp_server/server.py
─────────────────────
Lightweight MCP-compatible server that exposes Excel read/write tools
over HTTP (JSON-RPC 2.0 style).

This server wraps openpyxl/pandas so the main agent process never
imports them directly — keeping a clean MCP separation of concerns.

Run: uvicorn mcp_server.server:app --host 0.0.0.0 --port 8000
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional

import pandas as pd
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from openpyxl import Workbook, load_workbook
from openpyxl.utils import get_column_letter

app = FastAPI(title="Excel MCP Server", version="1.0.0")


# ─────────────────────────────────────────────────────────────────────────────
# Tool registry
# ─────────────────────────────────────────────────────────────────────────────

TOOLS: Dict[str, Any] = {}


def tool(name: str):
    def decorator(fn):
        TOOLS[name] = fn
        return fn
    return decorator


# ─────────────────────────────────────────────────────────────────────────────
# Tools
# ─────────────────────────────────────────────────────────────────────────────

@tool("read_sheet")
def read_sheet(path: str, sheet: Optional[str] = None) -> List[Dict]:
    """Read an Excel sheet and return rows as a list of dicts."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")
    df = pd.read_excel(path, sheet_name=sheet or 0, dtype=str)
    df = df.fillna("")
    return df.to_dict(orient="records")


@tool("write_sheet")
def write_sheet(
    path: str,
    sheet: str,
    data: List[Dict],
    overwrite: bool = False,
) -> Dict:
    """Write rows to an Excel sheet. Creates the file if it doesn't exist."""
    if os.path.exists(path) and not overwrite:
        wb = load_workbook(path)
    else:
        wb = Workbook()
        if wb.active:
            wb.remove(wb.active)

    if sheet in wb.sheetnames:
        ws = wb[sheet]
        for row in ws.iter_rows():
            for cell in row:
                cell.value = None
    else:
        ws = wb.create_sheet(sheet)

    if not data:
        wb.save(path)
        return {"success": True, "rows_written": 0}

    headers = list(data[0].keys())
    ws.append(headers)
    for row in data:
        ws.append([row.get(h, "") for h in headers])

    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    wb.save(path)
    return {"success": True, "rows_written": len(data)}


@tool("list_sheets")
def list_sheets(path: str) -> List[str]:
    """Return sheet names in an Excel file."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")
    wb = load_workbook(path, read_only=True)
    return wb.sheetnames


# ─────────────────────────────────────────────────────────────────────────────
# MCP endpoint
# ─────────────────────────────────────────────────────────────────────────────

@app.get("/health")
async def health():
    return {"status": "ok", "tools": list(TOOLS.keys())}


@app.post("/mcp")
async def mcp_handler(request: Request):
    body = await request.json()

    method = body.get("method")
    req_id = body.get("id", 1)

    # ── tools/list ────────────────────────────────────────────────────────────
    if method == "tools/list":
        return JSONResponse({
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "tools": [{"name": k} for k in TOOLS.keys()]
            }
        })

    # ── tools/call ────────────────────────────────────────────────────────────
    if method == "tools/call":
        params    = body.get("params", {})
        tool_name = params.get("name")
        arguments = params.get("arguments", {})

        if tool_name not in TOOLS:
            return JSONResponse({
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Tool '{tool_name}' not found."}
            })

        try:
            result = TOOLS[tool_name](**arguments)
            content_text = json.dumps(result)
        except Exception as exc:
            return JSONResponse({
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32000, "message": str(exc)}
            })

        return JSONResponse({
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [{"type": "text", "text": content_text}]
            }
        })

    # ── Unknown method ────────────────────────────────────────────────────────
    return JSONResponse({
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Unknown method: {method}"}
    })
