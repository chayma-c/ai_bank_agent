"""
tools/report_writer.py
──────────────────────
Generates a professional Excel compliance report using openpyxl.
"""

from __future__ import annotations

import os
from datetime import datetime
from typing import Any, Dict, List

from openpyxl import Workbook
from openpyxl.styles import (
    Alignment, Border, Font, PatternFill, Side
)
from openpyxl.utils import get_column_letter


# ─────────────────────────────────────────────────────────────────────────────
# Colour palette
# ─────────────────────────────────────────────────────────────────────────────

COLOUR_HEADER_BG  = "1F3864"   # Dark navy
COLOUR_HEADER_FG  = "FFFFFF"
COLOUR_CLEAN      = "E2EFDA"   # Light green
COLOUR_SUSPICIOUS = "FCE4D6"   # Light red/orange
COLOUR_ROW_ALT    = "F2F2F2"
COLOUR_ACCENT     = "2E75B6"   # Blue accent


def _header_font(bold: bool = True) -> Font:
    return Font(name="Arial", bold=bold, color=COLOUR_HEADER_FG, size=11)


def _cell_font(bold: bool = False, color: str = "000000", size: int = 10) -> Font:
    return Font(name="Arial", bold=bold, color=color, size=size)


def _thin_border() -> Border:
    side = Side(style="thin", color="BFBFBF")
    return Border(left=side, right=side, top=side, bottom=side)


def _fill(hex_color: str) -> PatternFill:
    return PatternFill("solid", start_color=hex_color, fgColor=hex_color)


# ─────────────────────────────────────────────────────────────────────────────
# Public entry point
# ─────────────────────────────────────────────────────────────────────────────

async def write_behaviour_report(
    analysis: Dict[str, Any],
    transactions: List[Dict[str, Any]],
    output_dir: str = "reports",
) -> str:
    """
    Create a two-sheet Excel compliance report:
      Sheet 1 – Executive Summary
      Sheet 2 – Transaction Detail

    Returns the full path to the generated file.
    """
    os.makedirs(output_dir, exist_ok=True)

    account_id = analysis.get("account_id", "UNKNOWN")
    timestamp  = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename   = f"{account_id}_behaviour_report_{timestamp}.xlsx"
    filepath   = os.path.join(output_dir, filename)

    wb = Workbook()

    _build_summary_sheet(wb, analysis)
    _build_transaction_sheet(wb, transactions)

    wb.save(filepath)
    return filepath


# ─────────────────────────────────────────────────────────────────────────────
# Sheet builders
# ─────────────────────────────────────────────────────────────────────────────

def _build_summary_sheet(wb: Workbook, analysis: Dict) -> None:
    ws = wb.active
    ws.title = "Executive Summary"

    status     = analysis.get("status", "UNKNOWN")
    risk       = analysis.get("risk_level", "N/A")
    flags      = analysis.get("flags", [])
    narrative  = analysis.get("narrative", "")
    account_id = analysis.get("account_id", "N/A")
    is_clean   = not flags

    # ── Title row ─────────────────────────────────────────────────────────────
    ws.merge_cells("A1:F1")
    title_cell = ws["A1"]
    title_cell.value = "BANKING COMPLIANCE REPORT – CLIENT BEHAVIOUR ANALYSIS"
    title_cell.font  = Font(name="Arial", bold=True, color=COLOUR_HEADER_FG, size=14)
    title_cell.fill  = _fill(COLOUR_HEADER_BG)
    title_cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = 35

    # ── Metadata block ────────────────────────────────────────────────────────
    meta_rows = [
        ("Report Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        ("Account ID",       account_id),
        ("Status",           status),
        ("Risk Level",       risk),
        ("Flags Detected",   ", ".join(flags) if flags else "None"),
    ]

    status_bg = COLOUR_CLEAN if is_clean else COLOUR_SUSPICIOUS

    for i, (label, value) in enumerate(meta_rows, start=3):
        ws.merge_cells(f"A{i}:B{i}")
        ws.merge_cells(f"C{i}:F{i}")

        label_cell = ws[f"A{i}"]
        value_cell = ws[f"C{i}"]

        label_cell.value = label
        value_cell.value = value

        label_cell.font      = _cell_font(bold=True, size=10)
        value_cell.font      = _cell_font(
            bold=(label in ("Status", "Risk Level")),
            color="C00000" if (not is_clean and label == "Status") else "000000",
        )
        label_cell.fill      = _fill(COLOUR_ROW_ALT)
        value_cell.fill      = _fill(status_bg if label == "Status" else "FFFFFF")
        label_cell.border    = _thin_border()
        value_cell.border    = _thin_border()
        value_cell.alignment = Alignment(wrap_text=True)

    # ── Narrative / LLM analysis ──────────────────────────────────────────────
    narrative_start = len(meta_rows) + 4  # row offset
    ws.merge_cells(f"A{narrative_start}:F{narrative_start}")
    header = ws[f"A{narrative_start}"]
    header.value = "DETAILED ANALYSIS"
    header.font  = _header_font()
    header.fill  = _fill(COLOUR_ACCENT)
    header.alignment = Alignment(horizontal="left", vertical="center")

    text_row = narrative_start + 1
    ws.merge_cells(f"A{text_row}:F{text_row + 20}")
    text_cell = ws[f"A{text_row}"]
    text_cell.value = narrative
    text_cell.font  = _cell_font(size=10)
    text_cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[text_row].height = 300

    # ── Column widths ─────────────────────────────────────────────────────────
    ws.column_dimensions["A"].width = 22
    ws.column_dimensions["B"].width = 22
    for col in ("C", "D", "E", "F"):
        ws.column_dimensions[col].width = 24


def _build_transaction_sheet(wb: Workbook, transactions: List[Dict]) -> None:
    ws = wb.create_sheet("Transaction Detail")

    columns = [
        "transaction_id", "date", "type", "amount",
        "description", "iban_destination", "income_source",
    ]
    headers = [c.replace("_", " ").title() for c in columns]

    # ── Header row ────────────────────────────────────────────────────────────
    for col_idx, header in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font      = _header_font()
        cell.fill      = _fill(COLOUR_HEADER_BG)
        cell.border    = _thin_border()
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 22

    # ── Data rows ─────────────────────────────────────────────────────────────
    for row_idx, tx in enumerate(transactions, start=2):
        row_fill = _fill(COLOUR_ROW_ALT) if row_idx % 2 == 0 else _fill("FFFFFF")
        for col_idx, key in enumerate(columns, start=1):
            cell = ws.cell(row=row_idx, column=col_idx, value=tx.get(key, ""))
            cell.font      = _cell_font(size=9)
            cell.fill      = row_fill
            cell.border    = _thin_border()
            cell.alignment = Alignment(horizontal="left")

    # ── Column widths ─────────────────────────────────────────────────────────
    widths = [18, 14, 12, 14, 30, 28, 20]
    for col_idx, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    # ── Auto-filter ───────────────────────────────────────────────────────────
    ws.auto_filter.ref = f"A1:{get_column_letter(len(columns))}1"
    ws.freeze_panes = "A2"
