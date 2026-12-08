# UAC Program Analytics

A Streamlit dashboard for descriptive analysis of aggregate operational observations from the U.S. Unaccompanied Alien Children (UAC) program.

## What this project currently does

- Loads and validates the aggregate source CSV.
- Visualizes reported apprehension, transfer, discharge, CBP custody, and HHS care measures.
- Reports observed-period totals and makes missing reporting dates visible.
- Preserves missing observations instead of silently treating them as zero.

## Important scope limits

This is a descriptive analytics prototype, **not a deployed machine-learning system**. The supplied dataset is aggregate and does not include individual child records, demographics, cohort identifiers, or complete journey histories. It therefore cannot support individual risk scoring, individual placement prediction, exact length-of-stay estimates, or cohort conversion rates. Country/state/age/gender breakdowns are unavailable because those variables are absent.

Same-day ratios across apprehensions, transfers, and discharges must not be interpreted as true efficiency or placement-success probabilities. Transfers and discharges can relate to people who entered the preceding stage on earlier dates.

## Repository layout

- dashboard/app.py — Streamlit application
- src/data.py — source loading, validation, and calendar-gap handling
- src/metrics.py — descriptive summaries
- data/ — source copies and derived historical artifacts
- notebooks/ — exploratory analysis
- tests/ — automated data and metric tests
- docs/technical_audit.md — audit findings and remediation notes

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
python -m pip install -r requirements.txt
streamlit run dashboard/app.py
```

Run tests:

```bash
pytest -q
```

## Data

The canonical input used by the dashboard is HHS_Unaccompanied_Alien_Children_Program.csv at the repository root. See data/README.md for field definitions and limitations. The dashboard fails loudly for invalid dates, duplicate dates, missing required columns, or negative counts. Missing numeric values remain missing.

## Research status

No forecasting model or validated ML pipeline is currently included. Aggregate time-series forecasting could be explored only after establishing the source reporting cadence, documenting missingness, and evaluating against chronological holdouts and simple baselines. No model should be described as trained until code, metrics, and reproducible artifacts are present.

## License

See LICENSE.
