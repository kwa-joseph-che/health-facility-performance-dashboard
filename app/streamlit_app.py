"""Health Facility Performance Dashboard — synthetic data only."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import plotly.express as px
import streamlit as st
from src.generate_data import generate_data
from src.analysis import (clean_data, facility_scorecard, early_warnings, kpis,
                          district_summary, data_quality_summary, stockout_summary, monthly_trends)
st.set_page_config(page_title="Health Facility Performance", page_icon="🏥", layout="wide")
st.title("🏥 Health Facility Performance Dashboard")
st.warning("Synthetic demonstration dataset — not real patient or facility records.")
base = Path(__file__).resolve().parents[1]; source = base / "data/raw/facility_monthly.csv"
if not source.exists(): generate_data(source)
upload = st.sidebar.file_uploader("Upload monthly facility CSV (optional)", type="csv")
raw = pd.read_csv(upload) if upload else pd.read_csv(source)
data, errors = clean_data(raw)
min_d, max_d = data.month.min().date(), data.month.max().date()
dates = st.sidebar.date_input("Date range", (min_d, max_d), min_value=min_d, max_value=max_d)
districts = st.sidebar.multiselect("Districts", sorted(data.district.unique()), default=sorted(data.district.unique()))
pool = data[data.district.isin(districts)]
facilities = st.sidebar.multiselect("Facilities", sorted(pool.facility_name.unique()), default=sorted(pool.facility_name.unique()))
f = pool[pool.facility_name.isin(facilities) & pool.month.dt.date.between(dates[0], dates[-1])].copy()
if f.empty:
    st.error("No records match the selected filters."); st.stop()
k = kpis(f); score = facility_scorecard(f); alerts = early_warnings(f)
st.subheader("Executive summary")
st.write(f"Monitoring **{k['facilities']} facilities** with **{k['completeness_pct']:.1f}%** reporting completeness, **{k['timeliness_pct']:.1f}%** mean timeliness and **{k['malaria_positivity_pct']:.1f}%** malaria positivity in the selected period. **{len(alerts)} facilities** trigger an early-warning rule.")
cols = st.columns(4)
cols[0].metric("Facilities", k["facilities"]); cols[1].metric("Outpatient visits", f"{k['opd_visits']:,.0f}")
cols[2].metric("Malaria tests", f"{k['malaria_tests']:,.0f}"); cols[3].metric("Malaria positivity", f"{k['malaria_positivity_pct']:.1f}%")
cols = st.columns(4)
cols[0].metric("Completeness", f"{k['completeness_pct']:.1f}%"); cols[1].metric("Timeliness", f"{k['timeliness_pct']:.1f}%")
cols[2].metric("Mean facility score", f"{score.score.mean():.1f}/100"); cols[3].metric("Stock-out days", f"{k['stockout_days']:,.0f}")
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Trends & districts", "Rankings & comparison", "Stock-outs & alerts", "Data quality", "Methodology & downloads"])
with tab1:
    trend = monthly_trends(f)
    metric = st.selectbox("Indicator", ["opd_visits","malaria_tests","malaria_positives","anc_visits","deliveries","immunization_doses","hiv_tests","lab_tests","completeness_pct","stockout_days"])
    st.plotly_chart(px.line(trend, x="month", y=metric, markers=True, title=f"Monthly {metric.replace('_',' ').title()}"), width="stretch")
    ds = district_summary(f); st.dataframe(ds, width="stretch")
    st.plotly_chart(px.bar(ds, x="district", y="completeness_pct", color="positivity_pct", title="District completeness"), width="stretch")
with tab2:
    st.dataframe(score, width="stretch")
    st.plotly_chart(px.bar(score, x="score", y="facility_name", color="performance_band", orientation="h", title="Facility ranking"), width="stretch")
    compare = st.multiselect("Compare facilities", sorted(f.facility_name.unique()), default=sorted(f.facility_name.unique())[:3])
    cf = f[f.facility_name.isin(compare)].groupby(["month","facility_name"], as_index=False).opd_visits.sum()
    st.plotly_chart(px.line(cf, x="month", y="opd_visits", color="facility_name", title="Facility comparison: OPD visits"), width="stretch")
with tab3:
    st.subheader("Early-warning alerts"); st.dataframe(alerts, width="stretch")
    so = stockout_summary(f); st.dataframe(so, width="stretch")
    st.plotly_chart(px.bar(so.head(15), x="total_stockout_days", y="facility_name", orientation="h", title="Highest stock-out burden"), width="stretch")
with tab4:
    st.dataframe(data_quality_summary(raw, data, errors), width="stretch"); st.dataframe(errors, width="stretch")
    st.caption("Invalid values are set to missing, never replaced with invented values.")
with tab5:
    st.markdown("**Score:** 40% completeness + 25% timeliness + 20% relative OPD activity + 15% stock availability. **Positivity:** valid positives / valid tests. **Alerts:** 2+ missing reports in last 3 months, >20% OPD decline, or mean stock-out days >=3.")
    for label, frame, name in [("Filtered data", f, "filtered_data.csv"), ("Scorecard", score, "facility_scorecard.csv"), ("District summary", district_summary(f), "district_summary.csv"), ("Stock-out summary", stockout_summary(f), "stockout_summary.csv"), ("Alerts", alerts, "early_warning_alerts.csv"), ("KPI summary report", pd.DataFrame([k]), "kpi_summary.csv"), ("Data-quality log", errors, "data_quality_log.csv")]:
        st.download_button(f"Download {label}", frame.to_csv(index=False).encode(), name, "text/csv")
st.caption("About: Kwa Joseph Che — MPH, BSc Medical Laboratory Sciences, Health Project Manager. Synthetic data only.")
