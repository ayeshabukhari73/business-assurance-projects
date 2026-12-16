"""ANSWER KEY - check your Excel results against these numbers AFTER you finish.
Run: python answer_key.py"""
import pandas as pd
s = pd.read_excel("commission_audit_data.xlsx", "Sales")
c = pd.read_excel("commission_audit_data.xlsx", "Commission_Paid")
r = pd.read_excel("commission_audit_data.xlsx", "Contract_Rates")
m = s.merge(r[["partner_id", "commission_rate"]], on="partner_id")
m["expected"] = (m["sale_amount"] * m["commission_rate"]).round(2)
m.loc[m["status"] != "Completed", "expected"] = 0
paid = c.groupby("sale_id")["commission_paid"].agg(["sum", "count"]).rename(columns={"sum": "paid", "count": "n"})
m = m.merge(paid, on="sale_id", how="left").fillna({"paid": 0, "n": 0})
print("Commission paid on cancelled/refunded sales:", int(((m["status"] != "Completed") & (m["paid"] > 0)).sum()), "sales, value", round(m.loc[m["status"] != "Completed", "paid"].sum(), 2))
print("Duplicate payments (sales paid more than once):", int((m["n"] > 1).sum()))
ok = m[(m["status"] == "Completed") & (m["n"] == 1)]
print("Wrong rate (over/under) on completed single-paid sales:", int(((ok["paid"] - ok["expected"]).abs() > 0.01).sum()))
print("Completed sales with no commission paid:", int(((m["status"] == "Completed") & (m["n"] == 0)).sum()), "expected value", round(m.loc[(m["status"] == "Completed") & (m["n"] == 0), "expected"].sum(), 2))
print("Total expected commission:", round(m["expected"].sum(), 2), "| Total paid:", round(c["commission_paid"].sum(), 2))

# Same priority order as the Excel IF formula in the guide
def issue(r):
    if r["status"] != "Completed" and r["paid"] > 0: return "1 Paid on cancelled/refunded"
    if r["n"] > 1: return "2 Duplicate payment"
    if r["status"] == "Completed" and r["n"] == 0: return "3 Missing payment"
    if abs(r["paid"] - r["expected"]) > 0.01: return "4 Wrong amount"
    return "5 OK"
m["issue"] = m.apply(issue, axis=1)
m["variance"] = (m["paid"] - m["expected"]).round(2)
print("\nBy issue type (using the IF-priority order from the guide):")
print(m.groupby("issue").agg(sales=("sale_id", "count"), net_variance=("variance", "sum")).round(2).to_string())
