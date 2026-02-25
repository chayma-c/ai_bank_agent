"""
scripts/generate_sample_data.py
────────────────────────────────
Generates a sample transactions.xlsx file in the ./data directory
with realistic scenarios for:
  - Clean client (ACC001)
  - Money laundering suspect (ACC_ML001)
  - Social engineering victim (ACC_SE001)
  - Empty account (ACC_EMPTY)

Run: python scripts/generate_sample_data.py
"""

import os
import pandas as pd

os.makedirs("data", exist_ok=True)

records = [
    # ── ACC001: Clean client ──────────────────────────────────────────────────
    {"transaction_id": "T001", "account_id": "ACC001", "date": "2024-01-10", "amount": 3500,   "type": "credit", "description": "Monthly salary",      "iban_destination": None,           "income_source": "employer"},
    {"transaction_id": "T002", "account_id": "ACC001", "date": "2024-01-15", "amount": -120,   "type": "debit",  "description": "Supermarket",          "iban_destination": "IBAN_SUPER01",  "income_source": "N/A"},
    {"transaction_id": "T003", "account_id": "ACC001", "date": "2024-01-20", "amount": -800,   "type": "debit",  "description": "Rent payment",         "iban_destination": "IBAN_LANDLORD", "income_source": "N/A"},
    {"transaction_id": "T004", "account_id": "ACC001", "date": "2024-02-10", "amount": 3500,   "type": "credit", "description": "Monthly salary",       "iban_destination": None,           "income_source": "employer"},
    {"transaction_id": "T005", "account_id": "ACC001", "date": "2024-02-18", "amount": -55,    "type": "debit",  "description": "Internet subscription", "iban_destination": "IBAN_TELCO",   "income_source": "N/A"},

    # ── ACC_ML001: Money laundering suspect ───────────────────────────────────
    {"transaction_id": "T010", "account_id": "ACC_ML001", "date": "2024-01-05", "amount": 500,    "type": "credit", "description": "Small transaction",     "iban_destination": None,     "income_source": "employer"},
    {"transaction_id": "T011", "account_id": "ACC_ML001", "date": "2024-01-12", "amount": 52000,  "type": "credit", "description": "Misc income",           "iban_destination": None,     "income_source": "unknown"},
    {"transaction_id": "T012", "account_id": "ACC_ML001", "date": "2024-01-20", "amount": 78000,  "type": "credit", "description": "Business profit",       "iban_destination": None,     "income_source": "vague"},
    {"transaction_id": "T013", "account_id": "ACC_ML001", "date": "2024-02-03", "amount": 63000,  "type": "credit", "description": "Investment return",     "iban_destination": None,     "income_source": "unclear"},
    {"transaction_id": "T014", "account_id": "ACC_ML001", "date": "2024-02-14", "amount": -200,   "type": "debit",  "description": "Coffee shop",           "iban_destination": "IBAN_CAFE", "income_source": "N/A"},
    {"transaction_id": "T015", "account_id": "ACC_ML001", "date": "2024-03-01", "amount": 91000,  "type": "credit", "description": "Unspecified deposit",   "iban_destination": None,     "income_source": "other"},

    # ── ACC_SE001: Social engineering victim ──────────────────────────────────
    {"transaction_id": "T020", "account_id": "ACC_SE001", "date": "2024-01-01", "amount": 2800,   "type": "credit", "description": "Salary",               "iban_destination": None,           "income_source": "employer"},
    {"transaction_id": "T021", "account_id": "ACC_SE001", "date": "2024-01-10", "amount": -350,   "type": "debit",  "description": "Utility bill",          "iban_destination": "IBAN_UTIL01",  "income_source": "N/A"},
    {"transaction_id": "T022", "account_id": "ACC_SE001", "date": "2024-01-18", "amount": 0,      "type": "admin_change", "description": "New admin added – user: john_doe_999", "iban_destination": None, "income_source": "N/A"},
    {"transaction_id": "T023", "account_id": "ACC_SE001", "date": "2024-01-19", "amount": -47500, "type": "debit",  "description": "Wire transfer",         "iban_destination": "IBAN_FOREIGN_XYZ_2024", "income_source": "N/A"},
    {"transaction_id": "T024", "account_id": "ACC_SE001", "date": "2024-02-01", "amount": 2800,   "type": "credit", "description": "Salary",               "iban_destination": None,           "income_source": "employer"},
]

df = pd.DataFrame(records)
df.to_excel("data/transactions.xlsx", index=False)
print(f"✓ Sample data written to data/transactions.xlsx ({len(df)} rows)")