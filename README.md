# Health Facility Performance Dashboard

[![Tests](https://github.com/kwa-joseph-che/health-facility-performance-dashboard/actions/workflows/tests.yml/badge.svg)](https://github.com/kwa-joseph-che/health-facility-performance-dashboard/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.11-blue) ![Streamlit](https://img.shields.io/badge/Streamlit-live-red)

**Live app:** https://health-facility-performance-dashboard.streamlit.app/

> **Synthetic-data disclaimer:** All records are simulated for demonstration. This project contains no real patient or facility data and must not be used for clinical or operational decisions.

## Overview
Interactive healthcare analytics dashboard monitoring **26 synthetic facilities** across six district groupings over **36 months (Jan 2024–Dec 2026)**, with 938 raw records including deliberate data-quality issues.

## Problem and objectives
Health managers need timely visibility of service delivery, reporting quality, malaria burden, stock-outs and facilities needing support. This project demonstrates reproducible cleaning, transparent scoring, early warnings and decision-ready downloads.

## Key findings (synthetic data)
- 702,981 outpatient visits; 198,614 malaria tests; 48,090 positives; **24.2% positivity**.
- Reporting completeness **91.5%**; mean timeliness **82.8%**; mean facility score **83.9/100**.
- 835 stock-out days across 278 facility-months; 3 facilities trigger early-warning rules.
- Data quality: 2 duplicates removed, 8 negative values and 12 positives-exceeding-tests set missing; 80 missing reports.

## Features
Executive KPIs; date/district/facility filters; monthly trends; district comparison; facility ranking, scorecards and comparison; stock-out monitoring; early-warning alerts; data-quality audit; CSV downloads for filtered data, scorecards, district/stock-out summaries, alerts, KPI report and error log; methodology in-app.

## Screenshots
![Monthly trends](docs/screenshots/trends.png)
![Facility scorecard](docs/screenshots/scorecard.png)
![District completeness](docs/screenshots/districts.png)

## Dataset and data dictionary
`data/raw/facility_monthly.csv`: facility_id, facility_name, facility_type, district, facility_size, month, report_submitted, reporting_timeliness_pct, opd_visits, malaria_tests, malaria_positives, anc_visits, deliveries, immunization_doses, hiv_tests, lab_tests, staff_on_duty, stockout_days. SQL examples in `sql/indicators.sql`; SQLite build in `src/database.py`.

## Methodology
Duplicates removed; negative indicators and malaria positives exceeding tests set to missing and logged. Completeness = submitted/expected facility-months. Positivity = valid positives/valid tests. Score = 40% completeness + 25% timeliness + 20% relative OPD activity + 15% stock availability. Alerts: 2+ missing reports in last 3 months, >20% OPD decline, or mean stock-out days ≥3.

## Tech stack
Python, pandas, NumPy, Plotly, Streamlit, SQL/SQLite, pytest, GitHub Actions.

## Run locally
```bash
pip install -r requirements.txt
PYTHONPATH=. pytest -q
streamlit run app/streamlit_app.py
```
Tests: **4 passed**; Streamlit AppTest verified with no exceptions and correct headline metrics.

## Limitations and future work
Synthetic data; relative OPD component favours larger facilities; no DHIS2 live connection, authentication, forecasting or geospatial layer yet. Future: DHIS2 API, role-based access, anomaly detection, PDF scorecards.

## About me
**Kwa Joseph Che — MPH, BSc Medical Laboratory Sciences.** Medical Laboratory Scientist, Health Project Manager and Health Data Analyst in Bamenda, Cameroon, supervising a 26-facility laboratory network and training 100+ staff. Python · SQL · Power BI · DHIS2. [LinkedIn](https://www.linkedin.com/in/kwa-joseph-che-969a1922b) · [GitHub](https://github.com/kwa-joseph-che)

## License
MIT
