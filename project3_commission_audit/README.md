# Project 3: Partner Commission & Settlement Audit

**Tools:** Microsoft Excel (XLOOKUP/VLOOKUP, SUMIFS, COUNTIFS, IF, pivot tables, conditional formatting)
**Data:** Synthetic practice data (3,000 sales, 30 partners) created with `generate_data.py`. No real company data.

## Objective
Recalculate the commission owed on every sale from contract rates, compare with commission actually paid, and quantify overpayment and underpayment.

## Findings
| Issue | Sales | Net variance (PKR) |
|-------|-------|--------------------|
| Commission paid on cancelled/refunded sales | 295 | 151,310 overpaid |
| Duplicate payments | 33 | 17,285 overpaid |
| Completed sales never paid | 50 | 29,980 underpaid |
| Wrong amount paid (rate error) | 54 | 16,736 net overpaid |

Total expected commission PKR 1,392,274 vs paid PKR 1,547,624.

## Recommended controls
- Block commission payment unless sale status is "Completed".
- Duplicate-payment check on sale_id before settlement.
- Monthly reconciliation of expected vs paid commission by partner.

## Files
`commission_audit_data.xlsx` | your completed `commission_audit_workbook.xlsx` | `answer_key.py`
