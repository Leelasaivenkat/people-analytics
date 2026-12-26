-- Eligible hires: at least 90 calendar days of follow-up by each reporting month end.
-- A departure on day 90 counts; hire dates outside the preceding 12 months are excluded.
WITH RECURSIVE months(month_start) AS (
    SELECT DATE('2024-01-01')
    UNION ALL
    SELECT DATE(month_start, '+1 month') FROM months WHERE month_start < '2025-12-01'
),
departments(department) AS (
    VALUES ('All departments'), ('Customer Operations'), ('Engineering'), ('Finance'), ('People'), ('Sales')
),
cohorts AS (
    SELECT m.month_start, d.department,
           SUM(CASE WHEN e.employee_id IS NOT NULL THEN 1 ELSE 0 END) AS eligible_hires,
           SUM(CASE WHEN e.termination_date IS NOT NULL
                     AND JULIANDAY(e.termination_date)-JULIANDAY(e.hire_date) <= 90 THEN 1 ELSE 0 END) AS early_exits
      FROM months m CROSS JOIN departments d
      LEFT JOIN employment e ON (d.department='All departments' OR d.department=e.department)
         AND e.hire_date >= MAX('2024-01-01', DATE(m.month_start, '-11 months'))
         AND DATE(e.hire_date, '+90 days') <= DATE(m.month_start, '+1 month', '-1 day')
      GROUP BY m.month_start,d.department
)
SELECT *, CASE WHEN eligible_hires > 0 THEN ROUND(100.0*early_exits/eligible_hires,2) END AS exit_90d_pct
FROM cohorts ORDER BY month_start,department;
