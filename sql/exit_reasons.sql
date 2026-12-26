-- Counts by month, department, exit type and reason, for filtered dashboard views.
SELECT substr(termination_date, 1, 7) || '-01' AS month_start,
       department, exit_type, exit_reason, COUNT(*) AS exits
FROM employment WHERE termination_date BETWEEN '2024-01-01' AND '2025-12-31'
GROUP BY month_start, department, exit_type, exit_reason
ORDER BY month_start, department, exit_type, exit_reason;
