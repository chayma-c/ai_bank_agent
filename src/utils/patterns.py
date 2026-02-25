"""
utils/patterns.py
─────────────────
Heuristic pattern-matching for common financial crime indicators.

These rules act as pre-filters before the LLM analysis, ensuring
that specific red flags are always checked programmatically.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# Configuration thresholds (tune per regulatory requirements)
# ─────────────────────────────────────────────────────────────────────────────

ML_LARGE_DEPOSIT_THRESHOLD = 10_000        # Amount that triggers scrutiny (currency units)
ML_MIN_LARGE_DEPOSITS       = 2            # Minimum occurrences to flag
VAGUE_INCOME_SOURCES        = {"unknown", "vague", "unclear", "misc", "other", ""}

SE_ADMIN_EVENTS             = {"admin_change", "new admin", "admin added", "administrator added"}
SE_LARGE_TRANSFER_THRESHOLD = 5_000        # Large outward transfer after admin change
SE_WINDOW_DAYS              = 30           # Days after admin change to look for transfers
SE_KNOWN_IBANS_SAMPLE       = set()        # In production, populate from account history


# ─────────────────────────────────────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────────────────────────────────────

def detect_money_laundering(transactions: List[Dict[str, Any]]) -> Dict:
    """
    Detect money laundering pattern:
      Regular large deposits with vague/unknown income sources.

    Returns:
        {
          "detected": bool,
          "large_deposit_count": int,
          "flagged_transactions": list,
          "summary": str
        }
    """
    flagged = []

    for tx in transactions:
        amount      = _parse_amount(tx.get("amount", 0))
        tx_type     = str(tx.get("type", "")).lower()
        source      = str(tx.get("income_source", "")).strip().lower()
        description = str(tx.get("description", "")).strip().lower()

        is_credit   = tx_type == "credit" or amount > 0
        is_large    = amount >= ML_LARGE_DEPOSIT_THRESHOLD
        is_vague    = source in VAGUE_INCOME_SOURCES or any(
            word in description for word in ("misc", "unknown", "unclear", "vague")
        )

        if is_credit and is_large and is_vague:
            flagged.append(tx)
            logger.debug("ML flag: %s – amount=%.2f source=%s", tx.get("transaction_id"), amount, source)

    detected = len(flagged) >= ML_MIN_LARGE_DEPOSITS

    return {
        "detected": detected,
        "large_deposit_count": len(flagged),
        "flagged_transactions": flagged,
        "summary": (
            f"Found {len(flagged)} large deposit(s) with vague income sources "
            f"(threshold ≥ {ML_LARGE_DEPOSIT_THRESHOLD:,})."
        ) if detected else "No money laundering pattern detected.",
    }


def detect_social_engineering(transactions: List[Dict[str, Any]]) -> Dict:
    """
    Detect social engineering victim pattern:
      New admin added → large transfer to a previously unseen IBAN
      within SE_WINDOW_DAYS days.

    Returns:
        {
          "detected": bool,
          "admin_events": list,
          "suspicious_transfers": list,
          "summary": str
        }
    """
    admin_events = []
    transfers_after_admin = []

    # Collect known IBANs BEFORE any admin event (baseline)
    sorted_txs = sorted(transactions, key=lambda t: _parse_date(t.get("date", "1970-01-01")))

    seen_ibans: set = set()
    admin_dates: List[datetime] = []

    for tx in sorted_txs:
        tx_type     = str(tx.get("type", "")).lower()
        description = str(tx.get("description", "")).strip().lower()
        iban_dest   = tx.get("iban_destination")
        amount      = _parse_amount(tx.get("amount", 0))
        tx_date     = _parse_date(tx.get("date", "1970-01-01"))

        # Track admin change events
        is_admin = tx_type in SE_ADMIN_EVENTS or any(
            keyword in description for keyword in ("admin", "administrator", "new user")
        )
        if is_admin:
            admin_events.append(tx)
            admin_dates.append(tx_date)
            logger.debug("SE admin event: %s on %s", tx.get("transaction_id"), tx_date)
            continue

        # Record IBANs used before any admin change
        if iban_dest and not admin_dates:
            seen_ibans.add(str(iban_dest).strip())

        # Check outward transfer AFTER admin event to unknown IBAN
        if admin_dates and iban_dest:
            is_new_iban     = str(iban_dest).strip() not in seen_ibans
            is_large        = abs(amount) >= SE_LARGE_TRANSFER_THRESHOLD
            within_window   = any(
                tx_date <= ad + timedelta(days=SE_WINDOW_DAYS)
                for ad in admin_dates
            )

            if is_new_iban and is_large and within_window:
                transfers_after_admin.append(tx)
                logger.debug("SE flag: transfer %s to new IBAN %s", tx.get("transaction_id"), iban_dest)

    detected = bool(admin_events and transfers_after_admin)

    return {
        "detected": detected,
        "admin_events": admin_events,
        "suspicious_transfers": transfers_after_admin,
        "summary": (
            f"Admin change detected on {[str(a.get('date')) for a in admin_events]}, "
            f"followed by {len(transfers_after_admin)} large transfer(s) to previously unseen IBAN(s)."
        ) if detected else "No social engineering pattern detected.",
    }


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def _parse_amount(value: Any) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _parse_date(value: Any) -> datetime:
    if isinstance(value, datetime):
        return value
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(str(value), fmt)
        except ValueError:
            continue
    return datetime(1970, 1, 1)
