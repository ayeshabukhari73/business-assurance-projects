# Project 2: Fraud Health Check on Mobile Wallet Transactions

**Tools:** Python (pandas, scikit-learn), Power BI
**Data:** Synthetic practice data (about 20,400 transactions) created with `generate_data.py`. No real customer data.

## Objective
Run a fraud health check combining rule-based red flags with an Isolation Forest anomaly model, and risk-rate transactions.

## Rules used
| Rule | Logic | Result |
|------|-------|--------|
| Velocity | 10+ transactions by one account within 15 minutes | 8 accounts |
| Structuring | 5+ cash-ins between 90% and 100% of the 50,000 limit | 6 accounts |
| Device sharing | One device used by 5+ accounts | 1 device |
| Night large cash-out | Cash-out of 40,000+ between 00:00 and 05:00 | 30 transactions |
| Agent concentration | Agent cash-in volume above mean + 3 std | 1 agent |
| ML anomaly | Isolation Forest (2% contamination) | 409 transactions |

Transactions are rated Low / Medium / High from the number of flags raised.

## Recommended controls
- Velocity limits per account and per device.
- Alert on repeated transactions just below reporting limits.
- Device-to-account linking limits and review of shared devices.
- Enhanced due diligence for agents with abnormal volume.

## Files
`generate_data.py` | `run_checks.py` | `transactions_flagged.csv` | Power BI dashboard screenshot in `/screenshots`
