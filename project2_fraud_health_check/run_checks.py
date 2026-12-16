"""Fraud health check: rule-based red flags + Isolation Forest anomaly score.
Run: python run_checks.py   (needs pandas, scikit-learn)"""
import pandas as pd
from sklearn.ensemble import IsolationForest

df = pd.read_csv("transactions.csv", parse_dates=["timestamp"])
LIMIT = 50000

flags = pd.DataFrame(index=df.index)
# R1 velocity: >=10 txns by one account within 15 minutes
df = df.sort_values(["account_id", "timestamp"]).reset_index(drop=True)
df["rolling_cnt"] = df.groupby("account_id").rolling("15min", on="timestamp")["amount"].count().to_numpy()
vel_accounts = set(df.loc[df["rolling_cnt"] >= 10, "account_id"])
# R2 structuring: >=5 cash-ins between 90% and 100% of limit per account
near = df[(df["txn_type"] == "cash_in") & (df["amount"] >= 0.9 * LIMIT) & (df["amount"] < LIMIT)]
struct_accounts = set(near.groupby("account_id").size().loc[lambda s: s >= 5].index)
# R3 shared device: one device used by >=5 accounts
dev = df.groupby("device_id")["account_id"].nunique()
shared_devices = set(dev[dev >= 5].index)
# R4 night-time large cash-out: 00:00-05:00, amount >= 40,000
night = df[(df["txn_type"] == "cash_out") & (df["timestamp"].dt.hour < 5) & (df["amount"] >= 40000)]
# R5 agent concentration: agent cash-in volume > mean + 3 std
ag = df[(df["txn_type"] == "cash_in") & (df["agent_id"].fillna("") != "")].groupby("agent_id")["amount"].sum()
bad_agents = set(ag[ag > ag.mean() + 3 * ag.std()].index)

df["flag_velocity"] = df["account_id"].isin(vel_accounts)
df["flag_structuring"] = df["account_id"].isin(struct_accounts)
df["flag_shared_device"] = df["device_id"].isin(shared_devices)
df["flag_night_large_cashout"] = df["txn_id"].isin(night["txn_id"])
df["flag_agent_concentration"] = df["agent_id"].isin(bad_agents)

# Isolation Forest on simple features (ML anomaly detection)
feat = pd.DataFrame({
    "amount": df["amount"],
    "hour": df["timestamp"].dt.hour,
    "txns_15min": df["rolling_cnt"],
    "accounts_on_device": df["device_id"].map(dev),
})
iso = IsolationForest(contamination=0.02, random_state=42).fit(feat)
df["anomaly_score"] = -iso.score_samples(feat)
df["flag_ml_anomaly"] = iso.predict(feat) == -1

rule_cols = [c for c in df.columns if c.startswith("flag_") and c != "flag_ml_anomaly"]
df["rule_flags"] = df[rule_cols].sum(axis=1)
df["risk_level"] = pd.cut(df["rule_flags"] + df["flag_ml_anomaly"].astype(int), bins=[-1, 0, 1, 10], labels=["Low", "Medium", "High"])
df.drop(columns=["rolling_cnt"]).to_csv("transactions_flagged.csv", index=False)

summary = pd.Series({
    "Velocity accounts": len(vel_accounts), "Structuring accounts": len(struct_accounts),
    "Shared devices": len(shared_devices), "Night large cash-outs": len(night),
    "Agents with abnormal volume": len(bad_agents), "ML anomalies": int(df["flag_ml_anomaly"].sum()),
    "High-risk transactions": int((df["risk_level"] == "High").sum()),
})
summary.to_csv("fraud_summary.csv", header=["count"], index_label="red_flag")
print(summary.to_string())
print("Bad agents:", bad_agents, "| Shared devices:", shared_devices)
