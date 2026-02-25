"""
scripts/generate_sample_data.py
────────────────────────────────
Generates a sample transactions.xlsx file in the ./data directory.

Accounts included:
  ACC001      – Clean client (regular salary, routine spending)
  ACC002      – Clean client (freelancer, varied but traceable income)
  ACC003      – Clean client (student, small consistent transactions)
  ACC_ML001   – Money laundering suspect (large deposits, vague sources)
  ACC_ML002   – Money laundering suspect (structuring pattern - many just-under-threshold deposits)
  ACC_SE001   – Social engineering victim (new admin → unknown IBAN transfer)
  ACC_SE002   – Social engineering victim (multiple new admins → rapid draining)
  ACC004      – Suspicious: mixed fraud signals (unusual hours, foreign IBANs)
  ACC005      – Clean client (business owner, regular invoiced income)

Run: python scripts/generate_sample_data.py
"""

import os
import pandas as pd

os.makedirs("data", exist_ok=True)

records = [

    # ──────────────────────────────────────────────────────────────────────────
    # ACC001 – Clean client (salaried employee, predictable behaviour)
    # ──────────────────────────────────────────────────────────────────────────
    {"transaction_id": "T001", "account_id": "ACC001", "date": "2024-01-05", "amount":  3500,  "type": "credit", "description": "Monthly salary",          "iban_destination": None,              "income_source": "employer"},
    {"transaction_id": "T002", "account_id": "ACC001", "date": "2024-01-10", "amount":  -120,  "type": "debit",  "description": "Supermarket",              "iban_destination": "IBAN_SUPER01",    "income_source": "N/A"},
    {"transaction_id": "T003", "account_id": "ACC001", "date": "2024-01-15", "amount":  -800,  "type": "debit",  "description": "Rent payment",             "iban_destination": "IBAN_LANDLORD1",  "income_source": "N/A"},
    {"transaction_id": "T004", "account_id": "ACC001", "date": "2024-02-05", "amount":  3500,  "type": "credit", "description": "Monthly salary",           "iban_destination": None,              "income_source": "employer"},
    {"transaction_id": "T005", "account_id": "ACC001", "date": "2024-02-12", "amount":   -55,  "type": "debit",  "description": "Internet subscription",    "iban_destination": "IBAN_TELCO01",    "income_source": "N/A"},
    {"transaction_id": "T006", "account_id": "ACC001", "date": "2024-02-20", "amount":  -800,  "type": "debit",  "description": "Rent payment",             "iban_destination": "IBAN_LANDLORD1",  "income_source": "N/A"},
    {"transaction_id": "T007", "account_id": "ACC001", "date": "2024-03-05", "amount":  3500,  "type": "credit", "description": "Monthly salary",           "iban_destination": None,              "income_source": "employer"},
    {"transaction_id": "T008", "account_id": "ACC001", "date": "2024-03-18", "amount":  -200,  "type": "debit",  "description": "Restaurant",               "iban_destination": "IBAN_REST01",     "income_source": "N/A"},

    # ──────────────────────────────────────────────────────────────────────────
    # ACC002 – Clean client (freelancer, varied traceable income)
    # ──────────────────────────────────────────────────────────────────────────
    {"transaction_id": "T020", "account_id": "ACC002", "date": "2024-01-08", "amount":  2200,  "type": "credit", "description": "Invoice #INV-2024-001 – Web design project", "iban_destination": None,          "income_source": "client_payment"},
    {"transaction_id": "T021", "account_id": "ACC002", "date": "2024-01-20", "amount":  -450,  "type": "debit",  "description": "Adobe Creative Cloud annual",               "iban_destination": "IBAN_ADOBE",  "income_source": "N/A"},
    {"transaction_id": "T022", "account_id": "ACC002", "date": "2024-02-02", "amount":  3100,  "type": "credit", "description": "Invoice #INV-2024-002 – Mobile app UI",     "iban_destination": None,          "income_source": "client_payment"},
    {"transaction_id": "T023", "account_id": "ACC002", "date": "2024-02-15", "amount":  -600,  "type": "debit",  "description": "Rent payment",                              "iban_destination": "IBAN_LANDLORD2","income_source": "N/A"},
    {"transaction_id": "T024", "account_id": "ACC002", "date": "2024-03-10", "amount":  1800,  "type": "credit", "description": "Invoice #INV-2024-003 – Brand identity",   "iban_destination": None,          "income_source": "client_payment"},

    # ──────────────────────────────────────────────────────────────────────────
    # ACC003 – Clean client (student, small consistent transactions)
    # ──────────────────────────────────────────────────────────────────────────
    {"transaction_id": "T030", "account_id": "ACC003", "date": "2024-01-01", "amount":   800,  "type": "credit", "description": "Monthly allowance from parents", "iban_destination": None,           "income_source": "family"},
    {"transaction_id": "T031", "account_id": "ACC003", "date": "2024-01-05", "amount":   -90,  "type": "debit",  "description": "University canteen",             "iban_destination": "IBAN_UNI",     "income_source": "N/A"},
    {"transaction_id": "T032", "account_id": "ACC003", "date": "2024-01-12", "amount":   -35,  "type": "debit",  "description": "Bus pass",                       "iban_destination": "IBAN_TRANSIT", "income_source": "N/A"},
    {"transaction_id": "T033", "account_id": "ACC003", "date": "2024-02-01", "amount":   800,  "type": "credit", "description": "Monthly allowance from parents", "iban_destination": None,           "income_source": "family"},
    {"transaction_id": "T034", "account_id": "ACC003", "date": "2024-02-14", "amount":   -50,  "type": "debit",  "description": "Bookstore",                      "iban_destination": "IBAN_BOOKS",   "income_source": "N/A"},

    # ──────────────────────────────────────────────────────────────────────────
    # ACC_ML001 – Money laundering (large deposits, vague income sources)
    # ──────────────────────────────────────────────────────────────────────────
    {"transaction_id": "T040", "account_id": "ACC_ML001", "date": "2024-01-05", "amount":    500, "type": "credit", "description": "Small transaction",       "iban_destination": None,          "income_source": "employer"},
    {"transaction_id": "T041", "account_id": "ACC_ML001", "date": "2024-01-12", "amount":  52000, "type": "credit", "description": "Misc income",             "iban_destination": None,          "income_source": "unknown"},
    {"transaction_id": "T042", "account_id": "ACC_ML001", "date": "2024-01-20", "amount":  78000, "type": "credit", "description": "Business profit",         "iban_destination": None,          "income_source": "vague"},
    {"transaction_id": "T043", "account_id": "ACC_ML001", "date": "2024-02-03", "amount":  63000, "type": "credit", "description": "Investment return",       "iban_destination": None,          "income_source": "unclear"},
    {"transaction_id": "T044", "account_id": "ACC_ML001", "date": "2024-02-14", "amount":   -200, "type": "debit",  "description": "Coffee shop",             "iban_destination": "IBAN_CAFE",   "income_source": "N/A"},
    {"transaction_id": "T045", "account_id": "ACC_ML001", "date": "2024-03-01", "amount":  91000, "type": "credit", "description": "Unspecified deposit",     "iban_destination": None,          "income_source": "other"},
    {"transaction_id": "T046", "account_id": "ACC_ML001", "date": "2024-03-15", "amount":  47000, "type": "credit", "description": "Consulting fee",          "iban_destination": None,          "income_source": "vague"},

    # ──────────────────────────────────────────────────────────────────────────
    # ACC_ML002 – Money laundering (structuring: many deposits just under 10k)
    # ──────────────────────────────────────────────────────────────────────────
    {"transaction_id": "T050", "account_id": "ACC_ML002", "date": "2024-01-02", "amount":  9800, "type": "credit", "description": "Cash deposit",  "iban_destination": None, "income_source": "unknown"},
    {"transaction_id": "T051", "account_id": "ACC_ML002", "date": "2024-01-04", "amount":  9500, "type": "credit", "description": "Cash deposit",  "iban_destination": None, "income_source": "unknown"},
    {"transaction_id": "T052", "account_id": "ACC_ML002", "date": "2024-01-07", "amount":  9700, "type": "credit", "description": "Cash deposit",  "iban_destination": None, "income_source": "unknown"},
    {"transaction_id": "T053", "account_id": "ACC_ML002", "date": "2024-01-09", "amount":  9900, "type": "credit", "description": "Cash deposit",  "iban_destination": None, "income_source": "unknown"},
    {"transaction_id": "T054", "account_id": "ACC_ML002", "date": "2024-01-11", "amount":  9600, "type": "credit", "description": "Cash deposit",  "iban_destination": None, "income_source": "unknown"},
    {"transaction_id": "T055", "account_id": "ACC_ML002", "date": "2024-01-14", "amount":  9750, "type": "credit", "description": "Cash deposit",  "iban_destination": None, "income_source": "unknown"},
    {"transaction_id": "T056", "account_id": "ACC_ML002", "date": "2024-01-16", "amount": -58000,"type": "debit",  "description": "Wire transfer out", "iban_destination": "IBAN_OFFSHORE_442", "income_source": "N/A"},

    # ──────────────────────────────────────────────────────────────────────────
    # ACC_SE001 – Social engineering victim (new admin → unknown IBAN)
    # ──────────────────────────────────────────────────────────────────────────
    {"transaction_id": "T060", "account_id": "ACC_SE001", "date": "2024-01-01", "amount":  2800,  "type": "credit",       "description": "Salary",                                       "iban_destination": None,                  "income_source": "employer"},
    {"transaction_id": "T061", "account_id": "ACC_SE001", "date": "2024-01-10", "amount":  -350,  "type": "debit",        "description": "Utility bill",                                 "iban_destination": "IBAN_UTIL01",         "income_source": "N/A"},
    {"transaction_id": "T062", "account_id": "ACC_SE001", "date": "2024-01-18", "amount":     0,  "type": "admin_change", "description": "New admin added – user: john_doe_999",         "iban_destination": None,                  "income_source": "N/A"},
    {"transaction_id": "T063", "account_id": "ACC_SE001", "date": "2024-01-19", "amount": -47500, "type": "debit",        "description": "Wire transfer – urgent request",               "iban_destination": "IBAN_FOREIGN_XYZ_2024","income_source": "N/A"},
    {"transaction_id": "T064", "account_id": "ACC_SE001", "date": "2024-02-01", "amount":  2800,  "type": "credit",       "description": "Salary",                                       "iban_destination": None,                  "income_source": "employer"},

    # ──────────────────────────────────────────────────────────────────────────
    # ACC_SE002 – Social engineering victim (multiple admins, rapid draining)
    # ──────────────────────────────────────────────────────────────────────────
    {"transaction_id": "T070", "account_id": "ACC_SE002", "date": "2024-02-01", "amount":  5000,  "type": "credit",       "description": "Salary",                                    "iban_destination": None,               "income_source": "employer"},
    {"transaction_id": "T071", "account_id": "ACC_SE002", "date": "2024-02-05", "amount":  -200,  "type": "debit",        "description": "Pharmacy",                                  "iban_destination": "IBAN_PHARM",       "income_source": "N/A"},
    {"transaction_id": "T072", "account_id": "ACC_SE002", "date": "2024-02-10", "amount":     0,  "type": "admin_change", "description": "New admin added – user: support_agent_77",  "iban_destination": None,               "income_source": "N/A"},
    {"transaction_id": "T073", "account_id": "ACC_SE002", "date": "2024-02-11", "amount":     0,  "type": "admin_change", "description": "New admin added – user: admin_override_x",  "iban_destination": None,               "income_source": "N/A"},
    {"transaction_id": "T074", "account_id": "ACC_SE002", "date": "2024-02-12", "amount": -12000, "type": "debit",        "description": "Transfer – account upgrade fee",            "iban_destination": "IBAN_NEW_SCAM_001","income_source": "N/A"},
    {"transaction_id": "T075", "account_id": "ACC_SE002", "date": "2024-02-13", "amount": -18000, "type": "debit",        "description": "Transfer – tax compliance clearance",       "iban_destination": "IBAN_NEW_SCAM_002","income_source": "N/A"},
    {"transaction_id": "T076", "account_id": "ACC_SE002", "date": "2024-02-14", "amount":  -9000, "type": "debit",        "description": "Transfer – processing fee",                 "iban_destination": "IBAN_NEW_SCAM_003","income_source": "N/A"},

    # ──────────────────────────────────────────────────────────────────────────
    # ACC004 – Suspicious mixed signals (odd-hour transfers, foreign IBANs)
    # ──────────────────────────────────────────────────────────────────────────
    {"transaction_id": "T080", "account_id": "ACC004", "date": "2024-01-03", "amount":  3200,  "type": "credit", "description": "Salary",                              "iban_destination": None,              "income_source": "employer"},
    {"transaction_id": "T081", "account_id": "ACC004", "date": "2024-01-08", "amount": -8500,  "type": "debit",  "description": "Transfer at 03:14 AM – crypto exchange","iban_destination": "IBAN_CRYPTO_EX1", "income_source": "N/A"},
    {"transaction_id": "T082", "account_id": "ACC004", "date": "2024-01-15", "amount":  15000, "type": "credit", "description": "Payment received",                    "iban_destination": None,              "income_source": "unclear"},
    {"transaction_id": "T083", "account_id": "ACC004", "date": "2024-01-16", "amount": -14800, "type": "debit",  "description": "Transfer at 02:47 AM",                "iban_destination": "IBAN_FOREIGN_KY1","income_source": "N/A"},
    {"transaction_id": "T084", "account_id": "ACC004", "date": "2024-02-03", "amount":  22000, "type": "credit", "description": "Misc income",                         "iban_destination": None,              "income_source": "vague"},
    {"transaction_id": "T085", "account_id": "ACC004", "date": "2024-02-04", "amount": -21500, "type": "debit",  "description": "Immediate transfer",                  "iban_destination": "IBAN_FOREIGN_KY2","income_source": "N/A"},

    # ──────────────────────────────────────────────────────────────────────────
    # ACC005 – Clean client (business owner, invoiced income)
    # ──────────────────────────────────────────────────────────────────────────
    {"transaction_id": "T090", "account_id": "ACC005", "date": "2024-01-10", "amount":  12000, "type": "credit", "description": "Invoice #2024-Q1-001 – IT consulting retainer", "iban_destination": None,            "income_source": "business_revenue"},
    {"transaction_id": "T091", "account_id": "ACC005", "date": "2024-01-15", "amount":  -3500, "type": "debit",  "description": "Employee salary – J. Martin",                  "iban_destination": "IBAN_EMP_JM",   "income_source": "N/A"},
    {"transaction_id": "T092", "account_id": "ACC005", "date": "2024-01-20", "amount":  -1200, "type": "debit",  "description": "Office rent",                                  "iban_destination": "IBAN_OFFICE01", "income_source": "N/A"},
    {"transaction_id": "T093", "account_id": "ACC005", "date": "2024-02-10", "amount":  15000, "type": "credit", "description": "Invoice #2024-Q1-002 – Software project",      "iban_destination": None,            "income_source": "business_revenue"},
    {"transaction_id": "T094", "account_id": "ACC005", "date": "2024-02-15", "amount":  -3500, "type": "debit",  "description": "Employee salary – J. Martin",                  "iban_destination": "IBAN_EMP_JM",   "income_source": "N/A"},
    {"transaction_id": "T095", "account_id": "ACC005", "date": "2024-02-22", "amount":  -2000, "type": "debit",  "description": "Equipment purchase",                           "iban_destination": "IBAN_SUPPLIER1","income_source": "N/A"},
    {"transaction_id": "T096", "account_id": "ACC005", "date": "2024-03-10", "amount":   9500, "type": "credit", "description": "Invoice #2024-Q1-003 – Cloud migration",       "iban_destination": None,            "income_source": "business_revenue"},
]

df = pd.DataFrame(records)
df.to_excel("data/transactions.xlsx", index=False)

# Summary
summary = df.groupby("account_id").agg(
    transactions=("transaction_id", "count"),
    total_in=("amount", lambda x: x[x > 0].sum()),
    total_out=("amount", lambda x: x[x < 0].sum()),
).reset_index()

print(f"\n✓ Sample data written to data/transactions.xlsx ({len(df)} total transactions)\n")
print(summary.to_string(index=False))
print()
print("Account legend:")
print("  ACC001      → Clean  (salaried employee)")
print("  ACC002      → Clean  (freelancer)")
print("  ACC003      → Clean  (student)")
print("  ACC004      → Suspicious (mixed signals, odd-hour foreign transfers)")
print("  ACC005      → Clean  (business owner)")
print("  ACC_ML001   → Money Laundering (large vague deposits)")
print("  ACC_ML002   → Money Laundering (structuring pattern)")
print("  ACC_SE001   → Social Engineering victim (1 admin change)")
print("  ACC_SE002   → Social Engineering victim (multiple admins, rapid drain)")