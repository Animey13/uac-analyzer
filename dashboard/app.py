"""Streamlit dashboard for aggregate UAC program reporting data."""
from pathlib import Path
import sys
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data import load_uac_data, complete_daily_calendar, missing_numeric_counts
from src.metrics import summarize_period
from src.analytics import build_monthly_summary, detect_rolling_anomalies

st.set_page_config(page_title="UAC Program Analytics", page_icon="🏛️", layout="wide")
st.title("UAC Program Analytics")
st.caption("Descriptive analysis of aggregate CBP and HHS reporting observations. This dashboard does not track individual children or cohorts.")

st.caption("Historical repository snapshot; not a live data feed. The latest date available is shown below.")

@st.cache_data
def get_data():
    return load_uac_data(ROOT / "HHS_Unaccompanied_Alien_Children_Program.csv")

try:
    df = get_data()
except (FileNotFoundError, ValueError, KeyError) as exc:
    st.error(f"Unable to load or validate the source dataset: {exc}")
    st.stop()

st.info(f"Repository data snapshot through **{df.date.max().date()}**. For newer figures, consult the [official HHS dataset](https://healthdata.gov/National/HHS-Unaccompanied-Alien-Children-Program/ehpz-xc9n/data).")

min_date, max_date = df.date.min().date(), df.date.max().date()
date_range = st.sidebar.date_input("Reporting date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
if not isinstance(date_range, (tuple, list)) or len(date_range) != 2:
    st.info("Select both a start and end date to view the reporting period.")
    st.stop()
start, end = date_range
if start > end:
    st.error("The start date must not be after the end date.")
    st.stop()
selected = df.loc[df.date.dt.date.between(start, end)].copy()
if selected.empty:
    st.warning("No observations are available for the selected date range.")
    st.stop()

summary = summarize_period(selected, start=start, end=end)

def display_count(value):
    return f"{value:,.0f}" if value is not None else "N/A"
st.subheader("Observed reporting coverage")
c1,c2,c3,c4 = st.columns(4)
c1.metric("Reported observations", f"{summary['reporting_days']:,}")
c2.metric("Calendar days in range", f"{summary['calendar_days']:,}")
c3.metric("Unreported calendar days", f"{summary['missing_calendar_days']:,}")
c4.metric("Apprehensions (reported days)", display_count(summary["apprehended_sum"]))
st.caption("Flow totals are sums across reported observations only; they are not estimates for dates with no report.")
c1,c2,c3 = st.columns(3)
c1.metric("Transfers (reported days)", display_count(summary["transferred_sum"]))
c2.metric("Discharges (reported days)", display_count(summary["discharged_sum"]))
c3.metric("Peak HHS care snapshot", f"{summary['peak_hhs_care']:,.0f}" if summary["peak_hhs_care"] is not None else "N/A")

st.subheader("Reported daily measures")
calendar_data = complete_daily_calendar(selected, start=start, end=end)
chart_data = calendar_data.melt(id_vars="date", value_vars=["apprehended", "transferred", "discharged"], var_name="measure", value_name="children")
fig = px.line(chart_data, x="date", y="children", color="measure", markers=True, title="Daily flows on reported dates")
st.plotly_chart(fig, use_container_width=True)

st.subheader("Custody population snapshots")
stock_data = calendar_data.melt(id_vars="date", value_vars=["cbp_custody", "hhs_care"], var_name="measure", value_name="children")
fig2 = px.line(stock_data, x="date", y="children", color="measure", markers=True, title="CBP custody and HHS care snapshots")
st.plotly_chart(fig2, use_container_width=True)

st.subheader("Monthly operational summary")
monthly = build_monthly_summary(selected)
monthly_chart = monthly.melt(id_vars="month", value_vars=["apprehended_total", "transferred_total", "discharged_total"], var_name="measure", value_name="reported_children")
monthly_fig = px.bar(monthly_chart, x="month", y="reported_children", color="measure", barmode="group", title="Monthly flow totals on reported dates")
st.plotly_chart(monthly_fig, use_container_width=True)
st.caption("Monthly totals include reported observations only. Coverage columns show how many dates were actually reported.")
st.dataframe(monthly, hide_index=True, use_container_width=True)

st.subheader("Unusual-observation screening")
st.caption("Candidates are flagged by a past-only rolling median/MAD screen over up to 30 prior reported observations. They require contextual review and are not proof of incidents.")
with st.spinner("Screening observations against prior history..."):
    all_candidates = detect_rolling_anomalies(df)
candidates = all_candidates.loc[all_candidates["date"].dt.date.between(start, end)].copy() if not all_candidates.empty else all_candidates
if candidates.empty:
    st.info("No observations crossed the screening threshold in this selected period. This does not establish that all activity was normal.")
else:
    st.write(f"**{len(candidates):,} candidate observations** flagged for review.")
    st.dataframe(candidates, hide_index=True, use_container_width=True)

st.subheader("Reporting gaps")
calendar = calendar_data
reported_dates = selected["date"].dt.normalize()
gaps = calendar.loc[~calendar["date"].isin(reported_dates), ["date"]]
st.write(f"There are **{len(gaps):,}** unreported calendar dates in the selected range. Missing observations are retained as missing; they are not treated as zero activity.")
if not gaps.empty:
    st.dataframe(gaps, hide_index=True, use_container_width=True)

with st.expander("Data quality details"):
    st.write("Missing or unparseable numeric values in the selected source observations:")
    st.json(missing_numeric_counts(selected))
    st.write("The source is aggregate and does not contain country of origin, state, age, gender, individual identifiers, or cohort-level journey data.")

with st.expander("Metric definitions and interpretation"):
    st.markdown("""
    - **Apprehensions, transfers, and discharges:** reported daily flow counts.
    - **CBP custody and HHS care:** reported population snapshots.
    - **Observed-period totals:** sums over available reporting rows only.
    - **Missing calendar dates:** dates absent from the source; not zero-valued observations.

    Same-day ratios between flows at different stages are not cohort conversion or placement-success rates. Exact length of stay, individual transition efficiency, and causal policy effects cannot be estimated from these aggregate observations alone.
    """)

st.caption("Research use only. Interpret operational changes alongside source definitions, reporting cadence, and independent program context.")
