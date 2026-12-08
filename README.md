# UAC Program Analytics

A Streamlit dashboard and reproducible analytics pipeline for descriptive analysis of aggregate operational observations from the U.S. Unaccompanied Alien Children (UAC) program.

## Capabilities
- Validates the aggregate source CSV and preserves missing values.
- Visualizes reported apprehensions, transfers, discharges, and custody snapshots.
- Separates reported flow totals from population snapshots and reporting coverage.
- Builds monthly summaries with explicit observed-day coverage.
- Screens unusual values with a documented, past-only rolling median/MAD heuristic.
- Includes automated tests and GitHub Actions CI.

## Scope and limitations
This is a descriptive analytics project, **not an individual-level tracking or deployed ML system**. The data has no individual identifiers, cohort histories, demographic fields, or geographic breakdowns. It cannot support individual risk scoring, exact length-of-stay estimates, cohort conversion rates, or causal claims.

Missing dates are not zero-activity dates. Monthly flow sums cover reported observations only; snapshot means are not time-weighted. Anomaly flags are candidates for manual review, not proof of operational failure. The anomaly window counts prior reported observations, not calendar days.

## Repository layout
- `dashboard/app.py` — Streamlit dashboard
- `src/data.py` — source loading and validation
- `src/metrics.py` — descriptive period summaries
- `src/analytics.py` — monthly summaries and anomaly screening
- `scripts/build_analytics.py` — reproducible output builder
- `tests/` — automated tests
- `docs/analytics_methodology.md` — formulas and limitations
- `docs/technical_audit.md` — original audit findings

## Setup
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
python -m pip install -r requirements.txt
streamlit run dashboard/app.py
```

Run tests with `pytest -q`. Rebuild analytics outputs with `python scripts/build_analytics.py`; outputs are written to `reports/generated/` and rebuilt from the canonical root CSV. Each run also writes `run_metadata.json` with the source-file SHA-256, observation coverage, output counts, and anomaly-screening parameters. The GitHub Actions workflow also runs this builder against the committed source data after the unit tests.

For exploratory work, install the optional notebook dependencies with `python -m pip install -r requirements-notebook.txt`, then open `notebooks/01_eda.ipynb` in Jupyter from either the repository root or the `notebooks/` directory. The notebook uses the same validated loader and analytics modules as the dashboard.

## Data provenance
See [data/README.md](data/README.md). Before refreshing the source, record its original URL, retrieval date, and checksum; do not silently combine source vintages.

## Deployment

The Streamlit app entry point is `dashboard/app.py`. For Streamlit Community Cloud, select this repository, choose the `audit/uac-analyzer-remediation` branch for a preview deployment, set the main file path to `dashboard/app.py`, and use `requirements.txt` for dependencies. The repository does not require secrets for its current local-data workflow. A deployment has not yet been created or runtime-verified.

## Forecasting
Forecasting is intentionally deferred. Irregular reporting cadence and missing dates must be addressed before selecting a target and evaluation design. Any future forecast should be compared with simple baselines using chronological rolling-origin evaluation.

See [LICENSE](LICENSE).
