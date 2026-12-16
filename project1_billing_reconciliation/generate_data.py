"""Project 1 - generate SYNTHETIC telecom-style billing data with planted problems.
Run:  python generate_data.py
Creates: usage.csv, invoices.csv, payments.csv
(All data is synthetic and made for practice. Say so in your README.)
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N_USAGE = 5000
services = {"Voice Bundle": 8.0, "Data Bundle": 12.0, "SMS Pack": 2.5, "Enterprise Line": 30.0}

usage = pd.DataFrame({
    "usage_id": [f"U{100000+i}" for i in range(N_USAGE)],
    "customer_id": [f"C{rng.integers(1, 401):04d}" for _ in range(N_USAGE)],
    "service": rng.choice(list(services), N_USAGE, p=[0.35, 0.4, 0.15, 0.1]),
    "units": rng.integers(5, 200, N_USAGE),
    "usage_date": pd.to_datetime("2026-01-01") + pd.to_timedelta(rng.integers(0, 300, N_USAGE), unit="D"),
})
usage["rate"] = usage["service"].map(services)

# --- invoices: one per usage, then plant problems ---
inv = usage[["usage_id", "customer_id", "units", "rate", "usage_date"]].copy()
inv["amount"] = (inv["units"] * inv["rate"]).round(2)
inv["invoice_date"] = inv["usage_date"] + pd.to_timedelta(rng.integers(1, 6, N_USAGE), unit="D")
inv = inv.drop(columns=["units", "rate", "usage_date"])
inv.insert(0, "invoice_id", [f"INV{200000+i}" for i in range(N_USAGE)])

# Problem A: unbilled usage (leakage) - drop 110 invoices
unbilled_idx = rng.choice(inv.index, 110, replace=False)
inv = inv.drop(index=unbilled_idx)

# Problem B: wrong billing amount (under-billing) on 90 invoices
wrong_idx = rng.choice(inv.index, 90, replace=False)
inv.loc[wrong_idx, "amount"] = (inv.loc[wrong_idx, "amount"] * rng.uniform(0.5, 0.85, 90)).round(2)

# Problem C: duplicate invoices (same usage billed twice) - 45
dup = inv.sample(45, random_state=1).copy()
dup["invoice_id"] = [f"INV{900000+i}" for i in range(len(dup))]
inv = pd.concat([inv, dup], ignore_index=True)

# --- payments ---
pay = inv.drop_duplicates("usage_id")[["invoice_id", "amount", "invoice_date"]].copy()
# Problem D: 12% of invoices never paid
unpaid = pay.sample(frac=0.12, random_state=2).index
pay = pay.drop(index=unpaid)
pay["payment_date"] = pay["invoice_date"] + pd.to_timedelta(rng.integers(1, 40, len(pay)), unit="D")
# Problem E: short-payments on 70 invoices
short_idx = pay.sample(70, random_state=3).index
pay.loc[short_idx, "amount"] = (pay.loc[short_idx, "amount"] * 0.8).round(2)
pay.insert(0, "payment_id", [f"PAY{300000+i}" for i in range(len(pay))])
pay = pay.drop(columns=["invoice_date"])

usage.drop(columns=[]).to_csv("usage.csv", index=False, date_format="%Y-%m-%d")
inv.to_csv("invoices.csv", index=False, date_format="%Y-%m-%d")
pay.to_csv("payments.csv", index=False, date_format="%Y-%m-%d")
print("usage", len(usage), "invoices", len(inv), "payments", len(pay))
