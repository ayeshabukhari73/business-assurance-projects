"""Runs the five reconciliation checks with pandas and saves exception files + summary.
Run: python run_checks.py"""
import pandas as pd
u = pd.read_csv("usage.csv"); i = pd.read_csv("invoices.csv"); p = pd.read_csv("payments.csv")
u["expected"] = (u["units"] * u["rate"]).round(2)

# 1 unbilled usage
unbilled = u[~u["usage_id"].isin(i["usage_id"])].copy()
# 3 duplicates
cnt = i.groupby("usage_id").size()
dup_usage = cnt[cnt > 1].index
dups = i[i["usage_id"].isin(dup_usage)].sort_values("usage_id")
dup_extra = i[i["usage_id"].isin(dup_usage)].sort_values("invoice_id").drop_duplicates("usage_id", keep="last")
# 2 billing variance (exclude duplicate-invoice rows)
m = i[~i["usage_id"].isin(dup_usage)].merge(u[["usage_id", "expected"]], on="usage_id")
variance = m[(m["amount"] - m["expected"]).abs() > 0.01].copy()
variance["under_billed"] = (variance["expected"] - variance["amount"]).round(2)
# 4 unpaid
first = i.drop_duplicates("usage_id")
unpaid = first[~first["invoice_id"].isin(p["invoice_id"])]
# 5 short pay
sp = first.merge(p, on="invoice_id", suffixes=("_billed", "_paid"))
short = sp[(sp["amount_billed"] - sp["amount_paid"]) > 0.01].copy()
short["shortfall"] = (short["amount_billed"] - short["amount_paid"]).round(2)

for name, df in [("exc_unbilled_usage", unbilled), ("exc_billing_variance", variance), ("exc_duplicate_invoices", dups),
                 ("exc_unpaid_invoices", unpaid), ("exc_short_payments", short)]:
    df.to_csv(f"{name}.csv", index=False)

summary = pd.DataFrame([
    ["Unbilled usage", len(unbilled), unbilled["expected"].sum()],
    ["Under-billed invoices", len(variance), variance["under_billed"].sum()],
    ["Duplicate invoices (extra copies)", len(dup_extra), dup_extra["amount"].sum()],
    ["Unpaid invoices", len(unpaid), unpaid["amount"].sum()],
    ["Short payments", len(short), short["shortfall"].sum()],
], columns=["check", "exceptions", "value_pkr"])
summary["value_pkr"] = summary["value_pkr"].round(2)
summary.to_csv("summary_of_exceptions.csv", index=False)
print(summary.to_string(index=False))
