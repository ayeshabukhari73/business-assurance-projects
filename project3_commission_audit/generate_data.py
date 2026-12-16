"""Project 3 - generate SYNTHETIC partner sales / commission data with planted errors (for Excel).
Run:  python generate_data.py
Creates: commission_audit_data.xlsx  with sheets: Sales, Contract_Rates, Commission_Paid
(All data is synthetic and made for practice. Say so in your README.)
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(11)
partners = [f"P{i:03d}" for i in range(1, 31)]
tiers = rng.choice(["Gold", "Silver", "Bronze"], 30, p=[0.2, 0.4, 0.4])
rate_map = {"Gold": 0.10, "Silver": 0.07, "Bronze": 0.04}
contract = pd.DataFrame({"partner_id": partners, "tier": tiers})
contract["commission_rate"] = contract["tier"].map(rate_map)

N = 3000
sales = pd.DataFrame({
    "sale_id": [f"S{700000+i}" for i in range(N)],
    "partner_id": rng.choice(partners, N),
    "product": rng.choice(["SIM Activation", "Device Bundle", "Broadband", "Wallet Signup"], N),
    "sale_amount": rng.integers(500, 15000, N),
    "sale_date": pd.to_datetime("2026-07-01") + pd.to_timedelta(rng.integers(0, 150, N), unit="D"),
    "status": rng.choice(["Completed", "Cancelled", "Refunded"], N, p=[0.9, 0.06, 0.04]),
})

comm = sales.merge(contract[["partner_id", "commission_rate"]], on="partner_id")
comm["commission_paid"] = (comm["sale_amount"] * comm["commission_rate"]).round(2)
comm["payment_date"] = comm["sale_date"] + pd.to_timedelta(rng.integers(5, 30, len(comm)), unit="D")
comm["payment_ref"] = [f"CP{800000+i}" for i in range(len(comm))]
comm = comm[["payment_ref", "sale_id", "partner_id", "commission_paid", "payment_date"]]

# Planted errors
# 1. Commission paid on cancelled/refunded sales: already present (all sales got paid) -> ~10% of sales
# 2. Wrong (inflated) commission on 60 sales
idx = comm.sample(60, random_state=1).index
comm.loc[idx, "commission_paid"] = (comm.loc[idx, "commission_paid"] * 1.6).round(2)
# 3. Duplicate commission payments - 35
dup = comm.sample(35, random_state=2).copy()
dup["payment_ref"] = [f"CP{990000+i}" for i in range(len(dup))]
comm = pd.concat([comm, dup], ignore_index=True)
# 4. Completed sales with NO commission paid - 50 (under-payment)
completed_ids = sales.loc[sales["status"] == "Completed", "sale_id"]
missing = completed_ids.sample(50, random_state=3)
comm = comm[~((comm["sale_id"].isin(missing)) & (~comm["payment_ref"].str.startswith("CP99")))]
comm = comm.sample(frac=1, random_state=5).reset_index(drop=True)

with pd.ExcelWriter("commission_audit_data.xlsx", engine="openpyxl") as w:
    sales.assign(sale_date=sales["sale_date"].dt.date).to_excel(w, "Sales", index=False)
    contract.to_excel(w, "Contract_Rates", index=False)
    comm.assign(payment_date=comm["payment_date"].dt.date).to_excel(w, "Commission_Paid", index=False)
    for ws in w.book.worksheets:
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width = 18
print("sales", len(sales), "commission rows", len(comm))
