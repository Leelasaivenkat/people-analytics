# Workforce movement & retention

**Actual workflow video:** [Watch the captioned terminal walkthrough (MP4)](docs/project-walkthrough.mp4) — Actual workforce pipeline, latest complete onboarding cohorts and validation. Recorded local interaction with synthetic data; no narration.

**HR Operations · HRIS reporting · SQL · Python**

## Overview

A standalone HR analytics portfolio case study: build a monthly workforce report that reconciles headcount, spots retention pressure, and gives HR operations a defensible starting point for investigation.

This is a **new practice project using entirely synthetic data**, not work performed for a former employer or a report about real employees. The scenario describes a fictional organization with five departments, starting with 635 active employees at the end of 2023.

![Static summary of the December 2025 synthetic scenario](reports/summary.png)

**Executive findings (synthetic 2025 scenario):** company headcount grew from 731 to 774 despite 189 exits; Customer Operations contributed 98 exits and had a 47.5% rolling exit rate against 24.8% company-wide. A separate 90-day cohort calculation shows 19 of 179 eligible hires (10.6%) left within 90 days.

**Contribution and disclosure:** Sai commissioned and directed this portfolio project toward HR Operations and analytics. AI assistance generated the initial implementation and this upgrade, including code, documentation and automated checks. It is not claimed as independently built professional or previous-employer work. The reproducible demo and interview walkthrough enable independent learning and validation.

## Installation and working demo

**Quickest route (no installation):** download the repository ZIP from Code → Download ZIP, extract it and open `reports/dashboard.html` directly. Start with December 2025 and select Customer Operations to compare the highest simulated rolling exit rate and the mature onboarding cohort against the organization. All calculations and data are synthetic.

Python 3.10+ with SQLite window-function support is recommended. No database server, API key, or third-party Python package is needed for the core pipeline.

1. Clone or download this repository.
2. In its folder, run:

   ```bash
   python3 -m src.generate_data
   python3 -m src.build
   ```

3. Open `reports/dashboard.html` in a browser (on macOS, `open reports/dashboard.html`). The report is fully self-contained and works offline. GitHub displays source HTML, so download or clone the file rather than expecting GitHub's file viewer to execute the dashboard.
4. Select a month or department. Start with retention pressure and the mature 90-day cohort, then confirm movements, investigate reasons and validate exact monthly values in the expandable data table. Use the CSVs in `reports/` for further analysis or import into Power BI/Excel.

A generated dashboard and example CSVs are included. The screenshot above is a separate static summary that can be regenerated with `python3 -m src.preview` if matplotlib is installed.

## Business problem

HR leadership sees growing staffing needs alongside turnover. Which teams deserve a closer retention review? Can monthly hires, exits and ending headcount be reconciled before discussing attrition?

## Solution

The solution reports monthly movements, rolling 12-month exit rates, voluntary/involuntary mix, early-tenure exits and reported exit reasons, using the same data model across departments and the organization.

It also computes a 90-day onboarding cohort departure rate using only hires with a complete observation period, reconciles the monthly headcount bridge, and provides an HRIS transfer and rehire design with UAT criteria.

## Technology stack

- Python standard library for validation, CSV export and report generation
- SQLite for relational modeling, recursive calendar CTEs, aggregation and rolling window functions
- HTML, CSS, vanilla JavaScript and SVG for the responsive report
- unittest and Node.js DOM-shim smoke tests; optional matplotlib for the static preview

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

- **90-day cohort departure rate:** exits through day 90 divided by hires in the visible rolling period with at least 90 elapsed days of observation at month end; returns no rate if there are no eligible hires. A day-90 departure is included.

Exit rate is a workforce-flow ratio, not a probability that a particular employee will leave. It can exceed 100%.

## Business findings and recommendations

These results are calculated, not hard-coded to represent real-world outcomes. Regenerate with the default seed to reproduce them.

| Metric | Result |
|---|---:|
| Company 2025 bridge | 731 opening + 232 hires − 189 exits = 774 closing |
| Customer Operations 2025 bridge | 214 opening + 82 hires − 98 exits = 198 closing |
| December 2025 closing headcount | 774 |
| December 2025 reconciliation | 773 + 18 − 17 = 774 |
| 2025 total exits | 189 |
| Rolling exit rate, Dec 2024 → Dec 2025 | 21.0% → 24.8% |
| Customer Operations rolling rate, Dec 2025 | 47.5% |
| Voluntary share of 2025 exits | 151 / 189 (79.9%) |
| Exits in under 365 days, 2025 | 80 / 189 (42.3%) |
| Customer Operations exits in under 365 days | 45 / 98 (45.9% of exits, not new-hire exit probability) |
| Mature 90-day hires, company | 19 / 179 departures (10.6%) |
| Mature 90-day hires, Customer Operations | 10 / 62 departures (16.1%) |

**Operational interpretation:** Customer Operations contributed 98 of the 189 exits. A sensible first response would be to review the actual reasons for departures in that team and compare onboarding outcomes for hire cohorts. Compensation was the most frequent simulated reason company-wide (49 exits), followed by work-life balance (39). That is a lead for investigation, not proof of a compensation problem or a reason to make individual retention predictions.

**Recommended actions and controls:**

| Priority | Action | Measure to review |
|---|---|---|
| 1 | Investigate Customer Operations with its HR partner; validate departure codes and workload themes | 12-month rate and department headcount bridge |
| 2 | Review onboarding support for recent hires in Customer Operations and Sales | Mature 90-day cohort rate, denominator and reasons |
| 3 | Check source quality before leadership reporting | Duplicate IDs, invalid date sequences, company/department reconciliation |

These are proposed actions for the fictional scenario; no real intervention has been implemented or measured.

**Limitations:** The generator deliberately includes higher turnover probability in Customer Operations, a 2025 scenario multiplier and higher early-tenure risk; the analysis detects the effects of those assumptions. The fictional reasons are sampled, not survey findings. There are no department transfers, rehires, mid-month hires who leave the same month in the generator, or day-weighted/FTE headcount. No real-world benchmark, causal inference, forecast, employee risk score or protected-attribute analysis is claimed.

## Code layout

| Path | Purpose |
|---|---|
| `src/generate_data.py` | Reproducible synthetic source |
| `src/analytics.py` | Data quality checks, SQLite loading, reconciliation |
| `sql/monthly_metrics.sql` | Headcount, movements, rolling SQL measures |
| `sql/exit_reasons.sql` | Exit reasons by reporting dimension |
| `sql/onboarding_cohorts.sql` | Cohort departure rates with complete 90-day observation |
| `docs/hris-scenarios.md` | Proposed transfer/rehire process, data controls and UAT acceptance criteria |
| `src/build.py`, `src/dashboard.html` | Offline report pipeline and interactive UI |
| `src/preview.py` | Optional static chart renderer |
| `tests/` | Boundary, validation, reconciliation and dashboard logic tests |
| `data/`, `reports/` | Included example input and outputs |

## Screenshots and outputs

The static summary above is generated from the same CSV output, rather than a mockup. The interactive report also ranks departments against the company rate, tracks rolling mature onboarding cohorts, provides exact monthly tables, and uses text labels alongside color. The company rate is a descriptive comparator, not a recommended target. Open the bundled `reports/dashboard.html` for filters and the additional cohort detail.

## Tests

```bash
python3 -m unittest discover -v
node tests/smoke_dashboard.mjs   # optional dashboard logic smoke checks, Node 18+
```

The 10 Python tests exercise date boundaries, null handling, invalid inputs, determinism, annual windows, 90-day cohort eligibility and report reconciliation. The JavaScript smoke test executes the generated dashboard script against a minimal DOM shim for all department/month filter combinations; it does not replace visual cross-browser testing.

The GitHub Actions workflow runs the deterministic build, Python and Node checks and verifies that committed generated outputs match the rebuild. A hosted run is not claimed until it executes on GitHub.

## Feedback

If you try this report, please open a repository issue with the decision you were trying to make, the selected month and department, and expected versus actual behavior. Use only synthetic data or a fictional example; do not upload employee records.

## Interview walkthrough

- **Problem:** Distinguish genuine retention pressure from headcount changes caused by hiring.
- **Model:** Explain why you need hires and exits by effective date, a reporting calendar, and consistent denominators.
- **Demo:** Compare December 2025 organization-wide results with Customer Operations; show the reconciliation and change month.
- **Technical discussion:** Explain how the recursive CTE materializes months, how window functions produce the rolling rate, and why the early months display a missing annual rate.
- **Next step with real data:** Validate HRIS definitions with HR, add transfer/rehire logic, establish cohort analysis, control access, and compare exit-interview themes. Capture an agreed baseline before evaluating an intervention.

## Future development

- Implement effective-dated department assignments, transfer-in/out and persistent person IDs with separate rehire episode IDs.
- Design HRIS correction approval, version history, audit logs and role-based access.
- Test against the documented UAT acceptance criteria in [HRIS scenarios](docs/hris-scenarios.md). These proposed scenarios have not yet been implemented.
- Create a Power BI report from the exported metrics (not included; the existing dashboard is HTML).

The project is a portfolio learning example; use the walkthrough to practice and verify the calculations before discussing it in an interview.

## R hypothesis testing extension

[Explore the reproducible 90-day onboarding hypothesis test in R](analysis/r-onboarding/README.md). This recently developed, AI-assisted practice extension uses the existing synthetic cohort (not employer data or evidence of prior personal R experience), reports Fisher's exact test and confidence intervals, and independently cross-checks the results in Python.
