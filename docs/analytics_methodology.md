# Analytics methodology

## Scope
The source is an irregularly reported aggregate time series. Calculations describe reported observations; they do not estimate unreported activity, follow individuals, or establish causality.

## Monthly summaries
- **Reported observations:** number of source rows in the month.
- **Calendar days in observed span:** dates from first to last source observation, clipped to the month and dataset span.
- **Missing dates:** calendar days in that span minus reported observations.
- **Flow totals:** sums of non-missing reported apprehensions, transfers, and discharges. They exclude unreported dates.
- **Population snapshots:** arithmetic mean and maximum of reported CBP/HHS snapshots; these are not time-weighted averages.

## Anomaly screening
Each value is compared with the median and median absolute deviation (MAD) of up to the previous 30 reported observations for that metric. At least 10 prior observations are required; absolute robust z-score >= 3.5 is flagged. If prior MAD is zero, a non-zero deviation from the prior median is flagged. The window is 30 **reported observations**, not 30 calendar days. Flags are candidates for manual review, not proof of an incident; no flag does not prove normal operation.

## Excluded metrics
The project does not define backlog as apprehensions minus discharges or call same-day cross-stage ratios conversion, success, or efficiency rates. Those flows are not matched cohorts. Stage stock reconciliation requires aligned definitions, timestamps, and reporting intervals.

## Reproduction
Run `python scripts/build_analytics.py` from the repository root. Outputs are written to `reports/generated/`; historical derived CSVs are not inputs.
