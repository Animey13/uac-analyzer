# UAC Analyzer — Technical Audit and Remediation Notes

**Reviewed repository:** `Animey13/uac-analyzer`  
**Baseline branch:** `main`  
**Review scope:** application, data assets, KPI/anomaly artifacts, reproducibility, ML readiness, and research evidence.

## Executive assessment

The repository is currently a descriptive analytics prototype with a Streamlit dashboard, EDA notebook, aggregate source data, and precomputed KPI/anomaly/monthly CSVs. It is not currently an end-to-end ML system: there is no training pipeline, model artifact, inference path, model evaluation, or model monitoring. No individual-level records exist in the supplied dataset, so individual child risk or placement prediction is not supportable from these data.

## Confirmed observations

1. The default branch is `main`; all remediation is isolated on `audit/uac-analyzer-remediation`.
2. The root source CSV and `data/HHS_Unaccompanied_Alien_Children_Program.csv` contain the same 720 observations.
3. The source observations span 2023-01-12 through 2025-12-21. Dates are not daily: 161 adjacent intervals are greater than one day. Missing reporting dates must not be imputed as zero.
4. The current source CSV has 720 populated rows. The notebook's stored execution output describes an older 1,170-row file with 450 blank rows; the data dictionary also repeats this stale count.
5. The README reports peak HHS care of 9,988; the current source data has a maximum of 11,516.
6. There are 720 rows in `cleaned_uac.csv` and `uac_with_kpis.csv`, 57 rows in `anomalies.csv`, 36 monthly records, and a zero-byte `top_bottleneck_periods.csv`.
7. The dashboard reads the root raw CSV, does not consume the derived KPI/anomaly/monthly files, and displays mock country/state filters that cannot filter the aggregate dataset.
8. No reproducible source code that creates the derived KPI, anomaly, monthly, or bottleneck CSVs is present in the current repository tree.
9. The EDA notebook creates placeholder images for unavailable demographic/geographic data. These should not be mistaken for measured results.
10. The repository has no automated test suite or GitHub Actions workflow in the reviewed tree. Requirements are unpinned. Temporary patch scripts and a large committed Streamlit log are present.

## KPI validity concerns

The stored `backlog_accumulation_rate` matches `apprehended - discharged` on inspected observations. These flows belong to different stages and are not a valid stock-balance measure for either CBP or HHS. Candidate stage-specific flow balances are:

- CBP net inflow proxy: apprehensions minus transfers.
- HHS net inflow proxy: transfers minus discharges.

These are only proxies. They must be reconciled against the definitions and cadence of the source snapshots before being called exact changes in stock.

The stored transfer ratio appears capped at 1 when transfers exceed same-day apprehensions. Same-day transfer/apprehension ratios do not track cohorts and may exceed 100% in an uncapped formulation because transfers can concern children apprehended on earlier dates. Calling the capped ratio transfer efficiency is therefore not justified without cohort-level data.

The discharge index appears to divide daily discharges by the HHS population snapshot. This is a descriptive rate proxy, not a cohort discharge probability or placement effectiveness measure. The pipeline throughput indicator combines flows across stages and should not be described as a validated system efficiency metric without a clear operational definition.

## Data and reproducibility

The current source data is aggregate and irregularly reported. The analysis must retain missing reporting dates as missing values. Daily resampling is acceptable for charting only if inserted dates remain null and no zero imputation occurs. Rolling windows must be calendar-based if described as 30-day windows; 30 observed rows are not necessarily 30 calendar days.

The source-to-derived pipeline should be implemented in version-controlled modules and regenerate all derived outputs from the canonical source. Derived files should include generation metadata and methodology.

## ML readiness

A forecast of aggregate population or aggregate flows may be explored, subject to a defensible observation cadence and adequate temporal coverage. Use chronological holdouts, a naive baseline, rolling-origin validation, and error metrics such as MAE, RMSE, and MASE. Do not use random train/test splits for time series. No individual-level prediction, demographic risk score, or child placement prediction is supported by the current dataset.

## Research paper review limitation

The PDF is present in the repository, but the connected GitHub file reader returned its binary payload rather than rendered page text. Therefore, page-by-page claims, citations, references, figures, and formatting have not yet been verified. The paper must not be described as fully audited until its readable source or rendered pages are available.

## Remediation introduced on this branch

- Centralized source loading, schema checks, date validation, duplicate detection, numeric parsing, and preservation of missing values.
- Daily calendar expansion that retains unreported days as null rather than zero.
- Descriptive period summaries that label totals as sums of reported observations and expose missing calendar days.
- Unit tests for parsing, validation, gaps, and descriptive summaries.
- CI workflow to run the test suite.
- Dashboard and documentation cleanup to remove misleading demographic filters and stale dataset claims.

## Not yet claimed

No model has been trained. No KPI has been certified as a true efficiency or effectiveness measure. No policy recommendation has been validated causally. The current branch is a first remediation pass and requires test execution plus owner review before merge.


## Follow-up implementation update (December 2026)

The first remediation pass has since added automated tests and a GitHub Actions workflow. A second implementation pass adds `src/analytics.py` with monthly reported-flow/snapshot summaries and a past-only rolling median/MAD anomaly screen, plus `scripts/build_analytics.py` to regenerate fresh outputs from the canonical root CSV. The Streamlit dashboard now displays monthly summaries and candidate anomalies; the methodology is documented in `docs/analytics_methodology.md`.

Monthly coverage is calculated from the first through last observed date within each month, not assumed to cover the entire calendar month. Monthly flow totals include reported rows only. The anomaly window is 30 prior reported observations (minimum 10), not 30 calendar days. Flags are for review and are not validated incident classifications.

A focused local validation of the analytics functions passed seven assertions, including coverage, empty input, prior-only anomaly detection, and parameter validation. GitHub Actions run #22 for the latest analytics commit was observed in progress at the time of this update; its final result must be checked before merge. The application has not yet been launched in a browser, and the full real-data builder output has not yet been inspected.

Forecasting remains intentionally deferred pending a defensible treatment of irregular reporting cadence and chronological evaluation design.
