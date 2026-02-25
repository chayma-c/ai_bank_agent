"""
tools/excel_mcp.py
──────────────────
MCP (Model Context Protocol) client that communicates with the
excel-mcp-server over stdio/SSE.

The excel-mcp-server exposes Excel read/write capabilities without
embedding openpyxl directly in the agent code.

Reference server: https://github.com/haris-musa/excel-mcp-server
Docker image   : ghcr.io/haris-musa/excel-mcp-server:latest
"""

from __future__ import annotations

import json
import logging
from typing import Any, Dict, List, Optional

import httpx

from ..config import settings

logger = logging.getLogger(__name__)

# Column names we expect in the transactions Excel file
REQUIRED_COLUMNS = {
    "transaction_id", "account_id", "date", "amount",
    "type", "description", "iban_destination", "income_source",
}


class ExcelMCPClient:
    """
    Async context-manager wrapper around the excel-mcp-server REST/SSE API.

    The excel-mcp-server exposes the following relevant tools via HTTP POST:
      POST /tools/read_sheet   → { file, sheet? }  → rows[]
    """

    def __init__(self):
        self._client: Optional[httpx.AsyncClient] = None

    async def __aenter__(self) -> "ExcelMCPClient":
        self._client = httpx.AsyncClient(
            base_url=settings.MCP_SERVER_URL,  # e.g. http://excel-mcp:8000
            timeout=30.0,
        )
        return self

    async def __aexit__(self, *args):
        if self._client:
            await self._client.aclose()

    # ──────────────────────────────────────────────────────────────────────────

    async def _call_tool(self, tool_name: str, arguments: Dict) -> Any:
        """Send a JSON-RPC style tool call to the MCP server."""
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments,
            },
        }
        response = await self._client.post("/mcp", json=payload)
        response.raise_for_status()
        data = response.json()

        if "error" in data:
            raise RuntimeError(f"MCP error: {data['error']}")

        # The result content is typically a list of TextContent blocks
        result = data.get("result", {})
        content = result.get("content", [])
        if content and content[0].get("type") == "text":
            return json.loads(content[0]["text"])
        return content

    # ──────────────────────────────────────────────────────────────────────────

    async def read_sheet(self, file_path: str, sheet_name: Optional[str] = None) -> List[Dict]:
        """Read all rows from an Excel sheet via MCP."""
        args: Dict = {"path": file_path}
        if sheet_name:
            args["sheet"] = sheet_name
        rows = await self._call_tool("read_sheet", args)
        logger.debug("Read %d rows from %s", len(rows), file_path)
        return rows

    async def get_transactions_for_account(
        self,
        file_path: str,
        account_id: str,
        sheet_name: Optional[str] = None,
    ) -> Optional[List[Dict]]:
        """
        Filter transactions from the Excel file for a specific account.

        Returns:
            List of transaction dicts, or None if no rows exist for the account.
        """
        all_rows = await self.read_sheet(file_path, sheet_name)

        if not all_rows:
            return []

        # Normalise keys to lowercase stripped strings
        normalised = [
            {k.strip().lower(): v for k, v in row.items()}
            for row in all_rows
        ]

        filtered = [
            row for row in normalised
            if str(row.get("account_id", "")).strip() == account_id.strip()
        ]

        return filtered  # empty list → account exists but no transactions

    async def write_sheet(
        self,
        file_path: str,
        sheet_name: str,
        data: List[Dict],
        overwrite: bool = False,
    ) -> bool:
        """Write rows to an Excel sheet via MCP."""
        result = await self._call_tool("write_sheet", {
            "path": file_path,
            "sheet": sheet_name,
            "data": data,
            "overwrite": overwrite,
        })
        return result.get("success", False)
