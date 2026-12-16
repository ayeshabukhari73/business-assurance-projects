-- Project 1: Billing reconciliation checks (SQLite / any SQL engine)
-- Tables: usage(usage_id, customer_id, service, units, usage_date, rate)
--         invoices(invoice_id, usage_id, customer_id, amount, invoice_date)
--         payments(payment_id, invoice_id, amount, payment_date)

-- CHECK 1: Unbilled usage (revenue leakage): usage with no invoice
SELECT u.usage_id, u.customer_id, u.service, u.units * u.rate AS expected_amount
FROM usage u
LEFT JOIN invoices i ON i.usage_id = u.usage_id
WHERE i.invoice_id IS NULL;

-- CHECK 2: Billing variance: invoice amount different from units x rate
SELECT i.invoice_id, i.usage_id, i.amount AS billed, ROUND(u.units * u.rate, 2) AS expected,
       ROUND(u.units * u.rate - i.amount, 2) AS under_billed
FROM invoices i
JOIN usage u ON u.usage_id = i.usage_id
WHERE ABS(i.amount - u.units * u.rate) > 0.01
  AND i.usage_id NOT IN (SELECT usage_id FROM invoices GROUP BY usage_id HAVING COUNT(*) > 1);

-- CHECK 3: Duplicate invoices: same usage billed more than once
SELECT usage_id, COUNT(*) AS times_billed, SUM(amount) AS total_billed
FROM invoices GROUP BY usage_id HAVING COUNT(*) > 1;

-- CHECK 4: Invoices with no payment
SELECT i.invoice_id, i.customer_id, i.amount, i.invoice_date
FROM invoices i
LEFT JOIN payments p ON p.invoice_id = i.invoice_id
WHERE p.payment_id IS NULL
  AND i.invoice_id IN (SELECT MIN(invoice_id) FROM invoices GROUP BY usage_id);  -- ignore the duplicate copies (they are Check 3)

-- CHECK 5: Short payments: paid less than billed
SELECT i.invoice_id, i.amount AS billed, p.amount AS paid, ROUND(i.amount - p.amount, 2) AS shortfall
FROM invoices i JOIN payments p ON p.invoice_id = i.invoice_id
WHERE i.amount - p.amount > 0.01;
