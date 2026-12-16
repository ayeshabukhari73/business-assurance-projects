"""Project 2 - generate SYNTHETIC mobile-wallet transactions with planted fraud patterns.
Run:  python generate_data.py
Creates: transactions.csv
(All data is synthetic and made for practice. Say so in your README.)
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
N = 20000
types = ["cash_in", "cash_out", "p2p_transfer", "bill_payment"]

df = pd.DataFrame({
    "account_id": [f"A{rng.integers(1, 1501):05d}" for _ in range(N)],
    "txn_type": rng.choice(types, N, p=[0.25, 0.25, 0.3, 0.2]),
    "amount": np.round(rng.lognormal(7.6, 0.9, N), 0).clip(100, 45000),
    "timestamp": pd.to_datetime("2026-10-01") + pd.to_timedelta(rng.integers(0, 60*24*60, N), unit="m"),
    "channel": rng.choice(["app", "agent", "ussd"], N, p=[0.5, 0.3, 0.2]),
})
df["device_id"] = "D" + df["account_id"].str[1:]          # normally 1 device per account
df["agent_id"] = np.where(df["channel"] == "agent", [f"AG{rng.integers(1, 61):03d}" for _ in range(N)], "")
# normal behaviour: avoid the middle of the night
night = df["timestamp"].dt.hour < 5
df.loc[night, "timestamp"] += pd.to_timedelta(rng.integers(6, 12, night.sum()), unit="h")

extra = []
# Pattern 1: velocity bursts - 8 accounts, 15 transfers each in ~10 minutes
for k in range(8):
    acc = f"A9{k:04d}"; start = pd.Timestamp("2026-10-05") + pd.Timedelta(days=k*5, hours=14)
    for j in range(15):
        extra.append((acc, "p2p_transfer", rng.integers(8000, 20000), start + pd.Timedelta(minutes=int(rng.integers(0, 10))), "app", "D"+acc[1:], ""))
# Pattern 2: structuring - 6 accounts, many cash-ins just below the 50,000 reporting limit
for k in range(6):
    acc = f"A8{k:04d}"
    for j in range(10):
        extra.append((acc, "cash_in", rng.integers(47000, 49900), pd.Timestamp("2026-10-10") + pd.Timedelta(days=k*6+j//3, hours=10+j), "agent", "D"+acc[1:], f"AG{rng.integers(1,61):03d}"))
# Pattern 3: device farming - one device used by 25 different accounts
for k in range(25):
    acc = f"A7{k:04d}"
    for j in range(3):
        extra.append((acc, "cash_out", rng.integers(5000, 30000), pd.Timestamp("2026-10-20") + pd.Timedelta(days=j, hours=k % 10), "app", "DSHARED01", ""))
# Pattern 4: night-time large cash-outs - 30 txns between 01:00 and 04:00
for k in range(30):
    acc = f"A6{k:04d}"
    extra.append((acc, "cash_out", rng.integers(40000, 100000), pd.Timestamp("2026-10-15") + pd.Timedelta(days=k % 20, hours=int(rng.integers(1, 4)), minutes=int(rng.integers(0, 59))), "agent", "D"+acc[1:], f"AG{rng.integers(1,61):03d}"))
# Pattern 5: suspicious agent AG099 - huge cash-in volume
for k in range(120):
    acc = f"A5{k:04d}"
    extra.append((acc, "cash_in", rng.integers(20000, 45000), pd.Timestamp("2026-10-25") + pd.Timedelta(minutes=int(rng.integers(0, 3000))), "agent", "D"+acc[1:], "AG099"))

ex = pd.DataFrame(extra, columns=["account_id","txn_type","amount","timestamp","channel","device_id","agent_id"])
df = pd.concat([df, ex], ignore_index=True).sort_values("timestamp").reset_index(drop=True)
df.insert(0, "txn_id", [f"T{500000+i}" for i in range(len(df))])
df.to_csv("transactions.csv", index=False)
print("transactions", len(df))
