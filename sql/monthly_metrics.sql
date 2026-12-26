-- Month-end workforce stocks and in-month flows, by department and company.
-- Exit effective on termination_date; the episode is no longer active on that date.
WITH RECURSIVE months(month_start) AS (
    VALUES ('2024-01-01')
    UNION ALL
    SELECT date(month_start, '+1 month') FROM months WHERE month_start < '2025-12-01'
), periods AS (
    SELECT month_start,
           date(month_start, '+1 month', '-1 day') AS month_end,
           date(month_start, '-1 day') AS prior_end
    FROM months
), dimensions AS (
    SELECT DISTINCT department FROM employment
    UNION ALL SELECT 'All departments'
), aggregates AS (
    SELECT p.month_start, d.department,
        COUNT(CASE WHEN e.hire_date <= p.prior_end
                   AND (e.termination_date IS NULL OR e.termination_date > p.prior_end) THEN 1 END) AS opening_hc,
        COUNT(CASE WHEN e.hire_date BETWEEN p.month_start AND p.month_end THEN 1 END) AS hires,
        COUNT(CASE WHEN e.termination_date BETWEEN p.month_start AND p.month_end THEN 1 END) AS exits,
        COUNT(CASE WHEN e.termination_date BETWEEN p.month_start AND p.month_end
                   AND e.exit_type = 'Voluntary' THEN 1 END) AS voluntary_exits,
        COUNT(CASE WHEN e.termination_date BETWEEN p.month_start AND p.month_end
                   AND julianday(e.termination_date)-julianday(e.hire_date) < 365 THEN 1 END) AS exits_under_year,
        COUNT(CASE WHEN e.hire_date <= p.month_end
                   AND (e.termination_date IS NULL OR e.termination_date > p.month_end) THEN 1 END) AS closing_hc
    FROM periods p CROSS JOIN dimensions d
    LEFT JOIN employment e ON d.department = 'All departments' OR e.department = d.department
    GROUP BY p.month_start, d.department
), rates AS (
    SELECT *, (opening_hc+closing_hc)/2.0 AS avg_hc
    FROM aggregates
)
SELECT month_start, department, opening_hc, hires, exits, voluntary_exits, exits_under_year, closing_hc,
       avg_hc,
       ROUND(100.0 * exits / NULLIF(avg_hc,0),2) AS monthly_exit_pct,
       CASE WHEN COUNT(*) OVER rolling = 12
            THEN ROUND(100.0 * SUM(exits) OVER rolling / NULLIF(AVG(avg_hc) OVER rolling,0), 2)
       END AS trailing_12m_exit_pct,
       CASE WHEN COUNT(*) OVER rolling = 12
            THEN SUM(exits) OVER rolling
       END AS trailing_12m_exits,
       CASE WHEN COUNT(*) OVER rolling = 12
            THEN SUM(voluntary_exits) OVER rolling
       END AS trailing_12m_voluntary_exits,
       CASE WHEN COUNT(*) OVER rolling = 12
            THEN SUM(exits_under_year) OVER rolling
       END AS trailing_12m_exits_under_year
FROM rates
WINDOW rolling AS (PARTITION BY department ORDER BY month_start ROWS BETWEEN 11 PRECEDING AND CURRENT ROW)
ORDER BY department, month_start;
