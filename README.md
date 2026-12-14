# Health Facility Performance Dashboard

A reproducible analytics portfolio project for monitoring reporting completeness, reporting timeliness, service activity, malaria trends, stock-outs and facility performance across a network of 26 health facilities.

> **Data notice:** All facility names, records, coordinates (if added), and indicator values in this repository are synthetic and generated for demonstration. No real patient or facility data are used.

## Problem statement
Routine health information is often spread across monthly reports. Managers need a concise way to identify missing reports, compare facilities, monitor service trends and follow up early warning signals.

## Objectives
- Monitor reporting completeness and timeliness.
- Compare facility performance using a transparent composite score.
- Explore service trends and malaria positivity by district.
- Flag repeated missing reports, declining OPD activity and stock pressure.
- Export cleaned data, quality issues and facility scorecards.

## Dataset and data dictionary
The fixed-seed generator creates 26 facilities across six synthetic district groupings for 36 months (January 2024–December 2026). The output contains 938 rows after deliberate duplicate injection; expected unique facility-month records are 936.

| Field | Description |
|---|---|
| facility_id, facility_name | Synthetic facility identifier and label |
| facility_type | Hospital, Health Centre or Clinic |
| district | Synthetic district grouping |
| facility_size | Synthetic facility-size proxy |
| month | Reporting month |
| report_submitted | 1 if a report was submitted, otherwise 0 |
| reporting_timeliness_pct | Timeliness score (0–100) |
| opd_visits, anc_visits, deliveries | Service activity counts |
| malaria_tests, malaria_positives | Malaria testing and positive counts |
| immunization_doses, hiv_tests, lab_tests | Other service counts |
| staff_on_duty | Staff count proxy |
| stockout_days | Reported stock-out days in month |

## Methodology
1. Generate deterministic synthetic records with seasonal variation and reporting gaps.
2. Validate and clean data: remove exact duplicates, flag negative values and flag malaria positives greater than tests.
3. Calculate facility scorecards and monthly/district indicators.
4. Apply early-warning rules to recent reporting, OPD and stock-out patterns.
5. Explore results in Streamlit and export outputs for further analysis.

### Composite performance score
`Score = 0.40 × completeness + 0.25 × timeliness + 0.20 × service_score + 0.15 × stock_score`.

- Completeness = submitted reports / expected reports × 100.
- Timeliness = mean reported timeliness percentage.
- Service score = facility mean OPD visits relative to the highest facility mean, capped at 100.
- Stock score = max(0, 100 − 5 × mean stock-out days).

This is a demonstration score, not a validated national performance measure. It should be adapted with stakeholders before operational use.

## Repository structure
- `data/raw/`: generated synthetic CSV.
- `data/cleaned/`: reserved for cleaned exports.
- `src/`: data generation, cleaning, scoring and alerts.
- `app/`: Streamlit dashboard.
- `sql/`: reusable indicator queries.
- `notebooks/`: space for exploratory notebooks.
- `tests/`: automated tests.
- `.github/workflows/`: CI test workflow.

## Run locally
```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m src.generate_data
streamlit run app/streamlit_app.py
```

Run tests with `pytest -q`.

## Key insights
The dashboard calculates current reporting completeness, timeliness, facility scores, district malaria positivity and warning flags from the generated dataset at runtime. Results should be regenerated and reviewed after changing the seed or assumptions; no fixed operational conclusion is claimed from synthetic data.

## Limitations and next steps
- Synthetic data cannot represent real service delivery or validate causal explanations.
- The composite score uses illustrative weights and a facility-size-sensitive service proxy.
- The map layer and statistical trend detection can be added when verified facility coordinates and operational requirements are available.
- Next steps: add a verified facility master list, configurable indicator targets, district maps, robust seasonal anomaly detection, role-based access, and a secure DHIS2 API integration.

## Tech stack
Python, pandas, NumPy, SQLite-ready SQL, Streamlit, Plotly, pytest and GitHub Actions.

## About Me

### 👋 Kwa Joseph Che — MPH, BSc MLS

**Medical Laboratory Scientist | Health Project Manager | Health Data Analyst**  
📍 Bamenda, Cameroon

> Turning laboratory and health-facility data into decisions that keep services running and improve care.

With **8 years of experience with CHS**, I supervise a **26-facility laboratory network** and support **100+ staff**. I combine frontline laboratory expertise with data analytics to monitor facility performance, strengthen reporting quality, and help managers spot gaps early and act on them.

| At a glance | |
| --- | --- |
| 🎓 **Qualifications** | MPH · BSc in Medical Laboratory Science (MLS) |
| 🧪 **Experience** | 8 years with CHS |
| 🏥 **Network** | 26 facilities · 100+ staff |
| 📊 **Tools** | Python · SQL · Power BI · DHIS2 |
| 🔭 **Focus** | Facility performance, data quality & decision-ready dashboards |

**Let's connect:** [LinkedIn](https://www.linkedin.com/in/kwa-joseph-che-969a1922b) · [GitHub](https://github.com/kwa-joseph-che)

## License

MIT.
