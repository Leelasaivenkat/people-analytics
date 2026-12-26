# Workforce movement & retention

A standalone HR analytics portfolio case study: build a monthly workforce report that reconciles headcount, spots retention pressure, and gives HR operations a defensible starting point for investigation.

This is a **new practice project using entirely synthetic data**, not work performed for a former employer or a report about real employees. The scenario describes a fictional organization with five departments, starting with 635 active employees at the end of 2023.

![Static summary of the December 2025 synthetic scenario](reports/summary.png)

Development note: this portfolio demonstration was built with AI-assisted tooling and verified using the reproducible checks documented below.

## Try the project

Python 3.10+ with SQLite window-function support is recommended. No database server, API key, or third-party Python package is needed for the core pipeline.

1. Clone or download this repository.
2. In its folder, run:

   ```bash
   python3 -m src.generate_data
   python3 -m src.build
   ```

3. Open `reports/dashboard.html` in a browser (on macOS, `open reports/dashboard.html`). The report is fully self-contained and works offline. GitHub displays source HTML, so download or clone the file rather than expecting GitHub's file viewer to execute the dashboard.
4. Select a month or department, review trend charts and exit reasons, and compare departments. Use the CSVs in `reports/` for further analysis or import into Power BI/Excel.

A generated dashboard and example CSVs are included. The screenshot above is a separate static summary that can be regenerated with `python3 -m src.preview` if matplotlib is installed.

## Business question

HR leadership sees growing staffing needs alongside turnover. Which teams deserve a closer retention review? Can monthly hires, exits and ending headcount be reconciled before discussing attrition?

The solution reports monthly movements, rolling 12-month exit rates, voluntary/involuntary mix, early-tenure exits and reported exit reasons, using the same data model across departments and the organization.

## Data model and method

The seeded generator creates **1,108 fictional employment episodes** across Customer Operations, Engineering, Finance, People and Sales. Data contains no names, contact details or other personal information.

| Source field | Definition |
|---|---|
| `employee_id` | Synthetic unique episode identifier; one episode per employee |
| `department` | Department at hire; assumed constant throughout |
| `site`, `job_level` | Simulated attributes, available for future analysis |
| `hire_date` | Effective first employment date |
| `termination_date` | Effective date of departure; blank for active employees |
| `exit_type` | Voluntary or involuntary, blank for active employees |
| `exit_reason` | Simulated categorical reason associated with exit type |

Workflow:

1. Generate reproducible employment events with seed 42 and documented hiring/exit probability assumptions.
2. Validate IDs, categories and dates; reject invalid input rather than silently dropping it.
3. Load into SQLite with constraints and indices.
4. Generate a full month-and-department grid in SQL, calculate headcount and movements, then use rolling window functions for 12-month measures.
5. Reconcile opening + hires − exits = closing for every department and month; confirm company totals agree with department totals.
6. Export analysis-ready metric and exit-reason CSV files and render an offline browser dashboard.

### KPI definitions

- **Opening headcount:** employees hired before the first of the month who have not terminated before that date.
- **Closing headcount:** employees hired on or before month end whose termination is blank or later than month end.
- **Hires / exits:** event dates within the selected month (inclusive).
- **Average headcount:** (opening + closing) / 2.
- **Monthly exit rate:** monthly exits / average headcount × 100.
- **Rolling annual exit rate:** sum of exits over the most recent 12 months / mean of the 12 monthly average headcounts × 100. Partial periods or zero denominators return no rate instead of zero.
- **Early-tenure exit:** termination within 365 days of hire (strictly less than 365 days); share of exits, not the turnover rate of all new hires.

Exit rate is a workforce-flow ratio, not a probability that a particular employee will leave. It can exceed 100%.

## Findings from the included scenario

These results are calculated, not hard-coded to represent real-world outcomes. Regenerate with the default seed to reproduce them.

| Metric | Result |
|---|---:|
| December 2025 closing headcount | 774 |
| December 2025 reconciliation | 773 + 18 − 17 = 774 |
| 2025 total exits | 189 |
| Rolling exit rate, Dec 2024 → Dec 2025 | 21.0% → 24.8% |
| Customer Operations rolling rate, Dec 2025 | 47.5% |
| Voluntary share of 2025 exits | 151 / 189 (79.9%) |
| Exits in under 365 days, 2025 | 80 / 189 (42.3%) |

**Operational interpretation:** Customer Operations contributed 98 of the 189 exits. A sensible first response would be to review the actual reasons for departures in that team and compare onboarding outcomes for hire cohorts. Compensation was the most frequent simulated reason company-wide (49 exits), followed by work-life balance (39). That is a lead for investigation, not proof of a compensation problem or a reason to make individual retention predictions.

**Limitations:** The generator deliberately includes higher turnover probability in Customer Operations, a 2025 scenario multiplier and higher early-tenure risk; the analysis detects the effects of those assumptions. The fictional reasons are sampled, not survey findings. There are no department transfers, rehires, mid-month hires who leave the same month in the generator, or day-weighted/FTE headcount. No real-world benchmark, causal inference, forecast, employee risk score or protected-attribute analysis is claimed.

## Code layout

| Path | Purpose |
|---|---|
| `src/generate_data.py` | Reproducible synthetic source |
| `src/analytics.py` | Data quality checks, SQLite loading, reconciliation |
| `sql/monthly_metrics.sql` | Headcount, movements, rolling SQL measures |
| `sql/exit_reasons.sql` | Exit reasons by reporting dimension |
| `src/build.py`, `src/dashboard.html` | Offline report pipeline and interactive UI |
| `src/preview.py` | Optional static chart renderer |
| `tests/` | Boundary, validation, reconciliation and dashboard logic tests |
| `data/`, `reports/` | Included example input and outputs |

## Tests

```bash
python3 -m unittest discover -v
node tests/smoke_dashboard.mjs   # optional dashboard logic smoke checks, Node 18+
```

The Python tests exercise date boundaries, null handling, invalid inputs, determinism, annual windows and report reconciliation. The JavaScript smoke test executes the generated dashboard script against a minimal DOM shim for all department/month filter combinations; it does not replace visual cross-browser testing.

## Interview walkthrough

- **Problem:** Distinguish genuine retention pressure from headcount changes caused by hiring.
- **Model:** Explain why you need hires and exits by effective date, a reporting calendar, and consistent denominators.
- **Demo:** Compare December 2025 organization-wide results with Customer Operations; show the reconciliation and change month.
- **Technical discussion:** Explain how the recursive CTE materializes months, how window functions produce the rolling rate, and why the early months display a missing annual rate.
- **Next step with real data:** Validate HRIS definitions with HR, add transfer/rehire logic, establish cohort analysis, control access, and compare exit-interview themes. Capture an agreed baseline before evaluating an intervention.

The project is a portfolio learning example; use the walkthrough to practice and verify the calculations before discussing it in an interview.
