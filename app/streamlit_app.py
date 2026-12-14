"""Interactive Streamlit dashboard for synthetic health-facility data."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import plotly.express as px
import streamlit as st
from src.generate_data import generate_data
from src.analysis import clean_data, facility_scorecard, early_warnings

st.set_page_config(page_title="Health Facility Performance", page_icon="🏥", layout="wide")
st.title("🏥 Health Facility Performance Dashboard")
st.caption("Synthetic demonstration dataset — not real facility or patient data.")
base = Path(__file__).resolve().parents[1]
source = base / "data/raw/facility_monthly.csv"
if not source.exists(): generate_data(source)
upload = st.sidebar.file_uploader("Upload monthly facility CSV (optional)", type="csv")
raw = pd.read_csv(upload) if upload else pd.read_csv(source)
data, errors = clean_data(raw)
score = facility_scorecard(data)
facilities = sorted(data.facility_name.dropna().unique())
selected = st.sidebar.multiselect("Facilities", facilities, default=facilities)
districts = sorted(data.district.dropna().unique())
district = st.sidebar.multiselect("Districts", districts, default=districts)
f = data[data.facility_name.isin(selected) & data.district.isin(district)].copy()
reported = f.report_submitted.mean()*100 if len(f) else 0
ontime = f.loc[f.report_submitted.eq(1), "reporting_timeliness_pct"].mean() if len(f) else 0
c1,c2,c3,c4 = st.columns(4)
c1.metric("Facilities", f.facility_id.nunique())
c2.metric("Reporting completeness", f"{reported:.1f}%")
c3.metric("Mean timeliness", f"{ontime:.1f}%" if pd.notna(ontime) else "N/A")
c4.metric("Average performance score", f"{score[score.facility_name.isin(selected)].score.mean():.1f}/100")
st.subheader("Monthly service trends")
f["month"] = pd.to_datetime(f.month, errors="coerce")
metric = st.selectbox("Indicator", ["opd_visits", "malaria_tests", "malaria_positives", "anc_visits", "deliveries", "immunization_doses", "hiv_tests", "lab_tests"])
trend = f.groupby("month", as_index=False)[metric].sum(min_count=1)
st.plotly_chart(px.line(trend, x="month", y=metric, markers=True, title=f"Monthly {metric.replace('_',' ').title()}"), use_container_width=True)
left,right = st.columns(2)
with left:
    st.subheader("Facility scorecard")
    view = score[score.facility_name.isin(selected)]
    st.plotly_chart(px.bar(view, x="score", y="facility_name", color="performance_band", orientation="h", title="Composite performance score"), use_container_width=True)
with right:
    st.subheader("Malaria positivity")
    malaria = f.groupby("district", as_index=False).agg(tests=("malaria_tests","sum"), positives=("malaria_positives","sum"))
    malaria["positivity_pct"] = 100*malaria.positives/malaria.tests.replace(0, pd.NA)
    st.plotly_chart(px.bar(malaria, x="district", y="positivity_pct", title="Malaria positivity by district (%)"), use_container_width=True)
st.subheader("Early-warning alerts")
alerts = early_warnings(f)
st.dataframe(alerts, use_container_width=True)
st.subheader("Data-quality issues detected")
st.dataframe(errors, use_container_width=True)
st.download_button("Download cleaned data", data.to_csv(index=False).encode(), "facility_data_cleaned.csv", "text/csv")
st.download_button("Download error log", errors.to_csv(index=False).encode(), "data_quality_error_log.csv", "text/csv")
st.download_button("Download scorecard", score.to_csv(index=False).encode(), "facility_scorecard.csv", "text/csv")
