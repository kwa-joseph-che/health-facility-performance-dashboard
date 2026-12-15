import pandas as pd
from src.analysis import clean_data, facility_scorecard, early_warnings

def sample():
    return pd.DataFrame({"facility_id":["F1","F1","F1"],"facility_name":["A"]*3,"facility_type":["Clinic"]*3,"district":["D"]*3,"month":["2024-01-01","2024-02-01","2024-02-01"],"report_submitted":[1,1,1],"reporting_timeliness_pct":[90,90,90],"opd_visits":[100,-2,100],"malaria_tests":[10,10,10],"malaria_positives":[2,12,2],"anc_visits":[5,5,5],"deliveries":[2,2,2],"immunization_doses":[10,10,10],"hiv_tests":[3,3,3],"lab_tests":[20,20,20],"staff_on_duty":[4,4,4],"stockout_days":[0,0,0]})

def test_cleaning_detects_duplicates_and_invalid_values():
    raw = sample()
    raw = pd.concat([raw, raw.iloc[[0]]], ignore_index=True)
    clean, errors = clean_data(raw)
    assert len(clean) == 3
    assert {"duplicate_record", "negative_value", "positives_exceed_tests"}.issubset(set(errors.issue))

def test_score_is_bounded():
    clean, _ = clean_data(sample())
    scores = facility_scorecard(clean)
    assert scores.score.between(0,100).all()

def test_early_warning_returns_expected_columns():
    clean, _ = clean_data(sample())
    assert list(early_warnings(clean).columns) == ["facility_id","facility_name","district","alerts"]

from src.analysis import kpis, district_summary, stockout_summary, data_quality_summary, monthly_trends
def test_kpis_and_summaries():
    clean, errors = clean_data(sample()); k = kpis(clean)
    assert k["facilities"] == 1 and 0 <= k["completeness_pct"] <= 100
    assert not district_summary(clean).empty and not stockout_summary(clean).empty
    assert not monthly_trends(clean).empty
    assert data_quality_summary(sample(), clean, errors)["count"].ge(0).all()
