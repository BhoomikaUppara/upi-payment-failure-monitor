USE upi_monitor;

-- Overall success rate
SELECT COUNT(*) AS total_txns,
       ROUND(AVG(status='SUCCESS')*100, 2) AS success_rate
FROM transactions;

-- Bank-wise failure rate
SELECT bank, COUNT(*) AS total,
       ROUND(AVG(status='FAILED')*100, 2) AS failure_rate
FROM transactions
GROUP BY bank
ORDER BY failure_rate DESC;

-- City-wise failed amount
SELECT city, SUM(amount) AS failed_amount
FROM transactions
WHERE status='FAILED'
GROUP BY city
ORDER BY failed_amount DESC;
