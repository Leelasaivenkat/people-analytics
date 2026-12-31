# People Analytics | 90-day onboarding hypothesis test in R

**Question:** Does the observed 90-day departure rate differ between Customer Operations and the other departments, in the existing fictional workforce cohort?

This is an exploratory, AI-assisted, recently developed practice extension to the People Analytics portfolio, not prior employer work, personal prior R experience, or evidence of independently written code. It uses **the exact tracked files** from [People Analytics](https://github.com/Leelasaivenkat/people-analytics/tree/1c92ac67bff6bee3d620ca341fa82f8545f7d7fb), commit `1c92ac67bff6bee3d620ca341fa82f8545f7d7fb`. The generator deliberately assigns higher turnover to Customer Operations. No actual employee data is included.

## Result at a glance

| Cohort | Early exits | Eligible hires | Rate | 95% Wilson interval |
|---|---:|---:|---:|---:|
| Customer Operations | 10 | 62 | 16.13% | 9.00%–27.21% |
| All other departments | 9 | 117 | 7.69% | 4.10%–13.97% |

**Observed gap: +8.44 percentage points** (95% Newcombe CI −1.06 to +20.08 pp). Two-sided Fisher exact test: **p = 0.123609**. Conditional odds ratio: 2.30 (exact 95% CI 0.79–6.82); descriptive risk ratio: 2.10. The interval includes no difference, so at the conventional 5% level we do not reject the null hypothesis. Lack of significance is not evidence of equal rates. The synthetic observations suggest a useful line of inquiry, not a conclusion about real employees.

![R-executed visual: two departure proportions with uncertainty intervals](onboarding_rates.png)

## Method and safeguards

- One fixed cohort, December 2025 report: hires from 1 January 2025 whose 90-day anniversary falls on or before 31 December 2025. Day 90 is included. This excludes incomplete follow-up and avoids pooling overlapping rolling cohorts.
- Each synthetic employee ID appears once. Early departure means hire-to-termination duration of **at most** 90 calendar days. The R script checks unique IDs, date order and alignment with the committed December aggregate totals.
- Null hypothesis: equal early-exit odds across Customer Operations and other departments. Alternative: unequal odds. The two-sided Fisher exact test is appropriate for a small 2×2 table without a normal approximation to the test statistic.
- Wilson intervals describe each rate. The Newcombe hybrid-score interval compares independent proportions. The exact odds-ratio interval comes from Fisher's conditional method. No covariate adjustment is performed.
- This comparison was chosen after observing the portfolio dashboard, making it exploratory/post hoc rather than a preregistered test. Department, tenure and observations may not behave independently in real life; the comparison does not adjust for site or role, attrition reasons or hiring season; the data-generation rules themselves create group differences. The outcome is used only for retrospective inference, never as a predictor or employee decision score.

## Run

With native R installed (base R only, no package installation needed):
```bash
Rscript analyze.R
python3 verify.py
```

Verified alternative using real R compiled to WebAssembly:
```bash
npm install --no-audit --no-fund --prefix ../r_runtime webr@0.6.1
node run-webr.mjs
python3 verify.py
```

Run from this directory (`analysis/r-onboarding`). WebR 0.6.1 reported R version 4.6.0 on the actual execution; the native Rscript path is provided for users with an R installation, but was not executed on this computer. Python uses only the standard library and independently computes the exact hypergeometric p-value and score intervals. `SHA256SUMS` records the exact pre-existing committed inputs; from this folder run `sha256sum -c SHA256SUMS` to check them. `r_execution.txt` is the actual run output, and `test_metrics.csv` and `group_rates.csv` hold full-precision numeric evidence. The extension references the existing repository data directly, avoiding duplicate copies.

## Explain the result

The two-sided Fisher test evaluates whether the odds differ. A difference of 8.44 points might justify investigation, but its confidence interval includes zero. The test therefore does not establish a difference at 5%, and it does not establish causation.
