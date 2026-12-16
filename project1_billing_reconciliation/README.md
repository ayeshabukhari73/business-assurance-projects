# Project 1: Billing Reconciliation & Revenue Leakage Analysis

**Tools:** SQL, Python (pandas), Power BI
**Data:** Synthetic practice data (5,000 usage records, invoices, payments) created with `generate_data.py`. No real company data.

## Objective
Reconcile usage -> invoices -> payments to detect revenue leakage and billing errors, quantify the exposure and recommend controls.

## Checks performed
| # | Check | Exceptions found | Value (PKR) |
|---|-------|-----------------|-------------|
| 1 | Unbilled usage (leakage) | 110 | 104,692 |
| 2 | Under-billed invoices | 88 | 30,862 |
| 3 | Duplicate invoices (extra copies) | 45 | 59,833 |
| 4 | Unpaid invoices | 587 | 657,345 |
| 5 | Short payments | 70 | 16,314 |

## Recommended controls
- **Preventive:** Block invoice creation when billed amount differs from units x rate.
- **Detective:** Daily automated usage-to-invoice match; alert on unbilled usage older than 3 days.
- **Detective:** Duplicate-invoice check on usage_id before invoices are released.
- **Corrective:** Aged-receivables follow-up for unpaid invoices over 30 days.

## Files
`generate_data.py` (data) | `checks.sql` (SQL checks) | `run_checks.py` (pandas checks + exception files) | Power BI dashboard screenshot in `/screenshots`
