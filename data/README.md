# Data dictionary and provenance

## Canonical source and provenance

The dashboard reads HHS_Unaccompanied_Alien_Children_Program.csv from the repository root. The duplicate copy under this directory should be treated as a mirror, not an independent dataset.

- **Publisher:** U.S. Department of Health and Human Services (HHS), Office of Refugee Resettlement (ORR)
- **Official dataset page:** https://healthdata.gov/National/HHS-Unaccompanied-Alien-Children-Program/ehpz-xc9n/data
- **Repository snapshot coverage:** 2023-01-12 through 2025-12-21
- **Snapshot retrieval date:** not recorded in the repository; do not invent one
- **Refresh policy:** before replacing the snapshot, record the download date, source page's last-updated date, and SHA-256 checksum; preserve the prior version or record the change in Git

The official dataset is updated independently of this repository snapshot. The project currently analyzes the committed historical snapshot, not a live feed. The duplicate copy under data/ should be treated as a mirror, not an independent dataset.

The currently reviewed CSV has 1,170 physical data rows: 720 populated observations and 450 completely empty trailing rows. The loader discards only those fully empty rows; partially populated records with missing dates still fail validation. The resulting 720 observations span 2023-01-12 through 2025-12-21. Reporting is irregular: 161 adjacent date intervals exceed one calendar day. An absent date is an unreported observation, not evidence of zero activity.

## Fields

| Source field | Normalized field | Meaning |
|---|---|---|
| Date | date | Reporting date |
| Children apprehended and placed in CBP custody* | apprehended | Reported daily apprehension/intake flow |
| Children in CBP custody | cbp_custody | CBP custody population snapshot |
| Children transferred out of CBP custody | transferred | Reported daily transfer flow |
| Children in HHS Care | hhs_care | HHS care population snapshot |
| Children discharged from HHS Care | discharged | Reported daily discharge flow |

Counts are parsed as numeric values after removing thousands separators. Missing numeric values remain null. Invalid dates, duplicate dates, and negative counts are rejected by the loader.

## Important interpretation limits

- The dataset is aggregate; it contains no person-level identifiers or cohort tracking.
- It contains no country, state, age, or gender fields.
- Same-day transfer/apprehension or discharge/HHS-population ratios are descriptive proxies only, not cohort transition probabilities or verified efficiency measures.
- A valid stage-specific stock balance requires alignment between flow definitions, snapshot dates, and reporting intervals. Do not call apprehended minus discharged a backlog measure.
- Rolling 30-observation calculations are not necessarily 30-calendar-day calculations when reporting dates are irregular.

## Legacy KPI artifacts

Historical files such as cleaned_uac.csv, uac_with_kpis.csv, anomalies.csv, and monthly_trends.csv are retained as legacy artifacts and are not inputs to the current dashboard or analytics pipeline. Their original transformations have not been independently reproduced, so do not use them as validated outputs.

A sample-row arithmetic check exposes important interpretation problems in the legacy fields: the transfer efficiency ratio is capped at 1 even where transfers exceed same-day apprehensions; the discharge effectiveness index divides daily discharges by an HHS population snapshot; the backlog accumulation field equals apprehensions minus discharges, which crosses process stages; and pipeline throughput combines flows and a population snapshot. These are not valid cohort conversion, placement effectiveness, stage backlog, or system throughput measures. The outcome stability score also lacks a defensible documented definition. The current dashboard deliberately excludes these legacy KPIs. The reproducible builder now writes fresh monthly_summary.csv and anomaly_candidates.csv files to reports/generated/ when `python scripts/build_analytics.py` is run. These outputs are intentionally ignored by Git so they can be regenerated from the canonical source.
