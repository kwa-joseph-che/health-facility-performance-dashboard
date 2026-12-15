"""Cleaning, KPI calculation, facility scoring and early-warning rules."""
import pandas as pd

INDICATORS = ["opd_visits", "malaria_tests", "malaria_positives", "anc_visits", "deliveries", "immunization_doses", "hiv_tests", "lab_tests"]

def clean_data(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Remove exact duplicates and return cleaned rows plus a validation log."""
    data = df.copy()
    data["month"] = pd.to_datetime(data["month"], errors="coerce")
    duplicate = data.duplicated(keep="first")
    errors = []
    for ix in data.index[duplicate]: errors.append({"row": int(ix), "issue": "duplicate_record", "field": "all"})
    data = data.loc[~duplicate].copy()
    for col in INDICATORS + ["reporting_timeliness_pct", "stockout_days"]:
        bad = data[col].lt(0)
        for ix in data.index[bad]: errors.append({"row": int(ix), "issue": "negative_value", "field": col})
        data.loc[bad, col] = pd.NA
    bad_logic = data["malaria_positives"].gt(data["malaria_tests"])
    for ix in data.index[bad_logic]: errors.append({"row": int(ix), "issue": "positives_exceed_tests", "field": "malaria_positives"})
    data.loc[bad_logic, "malaria_positives"] = pd.NA
    data["reporting_month"] = data["month"].dt.to_period("M").astype(str)
    return data, pd.DataFrame(errors, columns=["row", "issue", "field"])

def facility_scorecard(df: pd.DataFrame) -> pd.DataFrame:
    """Compute transparent 0-100 score: 40% completeness, 25% timeliness, 20% service activity, 15% stock availability."""
    g = df.groupby(["facility_id", "facility_name", "facility_type", "district"], dropna=False)
    out = g.agg(months_reported=("report_submitted", "sum"), months_expected=("report_submitted", "size"),
                timeliness=("reporting_timeliness_pct", "mean"), opd=("opd_visits", "mean"), stockout=("stockout_days", "mean")).reset_index()
    out["completeness_pct"] = 100 * out.months_reported / out.months_expected
    out["service_score"] = (out.opd / out.opd.max() * 100).clip(0, 100).fillna(0)
    out["stock_score"] = (100 - out.stockout.fillna(10).clip(0, 100) * 5).clip(0, 100)
    out["score"] = (0.40*out.completeness_pct + 0.25*out.timeliness.fillna(0) + 0.20*out.service_score + 0.15*out.stock_score).round(1)
    out["performance_band"] = pd.cut(out.score, [-1, 59.99, 79.99, 100], labels=["Needs attention", "Watch", "Good"])
    return out.sort_values("score", ascending=False)

def early_warnings(df: pd.DataFrame) -> pd.DataFrame:
    """Flag repeated missing reports, declining OPD activity and stock pressure."""
    d = df.sort_values("month").copy()
    rows = []
    for fid, grp in d.groupby("facility_id"):
        submitted = grp.report_submitted.fillna(0)
        missing = int((submitted.tail(3) == 0).sum())
        vals = grp.opd_visits.dropna()
        decline = len(vals) >= 6 and vals.tail(3).mean() < vals.iloc[-6:-3].mean() * .8
        stock = grp.stockout_days.tail(3).mean() >= 3
        flags = []
        if missing >= 2: flags.append("2+ missing reports in last 3 months")
        if decline: flags.append("OPD visits declined >20%")
        if stock: flags.append("Elevated stock-out days")
        if flags: rows.append({"facility_id": fid, "facility_name": grp.facility_name.iloc[0], "district": grp.district.iloc[0], "alerts": "; ".join(flags)})
    return pd.DataFrame(rows, columns=["facility_id", "facility_name", "district", "alerts"])

def kpis(df):
    """Executive KPIs; positivity uses valid tests/positives only."""
    tests=df.malaria_tests.sum(min_count=1); pos=df.malaria_positives.sum(min_count=1)
    submitted=df.report_submitted.eq(1)
    return {"facilities":int(df.facility_id.nunique()),"opd_visits":float(df.opd_visits.sum(min_count=1) or 0),
    "malaria_tests":float(tests or 0),"malaria_positives":float(pos or 0),
    "malaria_positivity_pct":float(100*pos/tests) if tests else float('nan'),
    "completeness_pct":float(100*submitted.mean()) if len(df) else float('nan'),
    "timeliness_pct":float(df.loc[submitted,"reporting_timeliness_pct"].mean()),
    "stockout_days":float(df.stockout_days.sum(min_count=1) or 0),
    "stockout_facility_months":int(df.stockout_days.gt(0).sum())}

def district_summary(df):
    g=df.groupby("district").agg(facilities=("facility_id","nunique"),records=("facility_id","size"),submitted=("report_submitted","sum"),
    timeliness=("reporting_timeliness_pct","mean"),opd=("opd_visits","sum"),tests=("malaria_tests","sum"),positives=("malaria_positives","sum"),
    stockout_days=("stockout_days","sum")).reset_index()
    g["completeness_pct"]=100*g.submitted/g.records; g["positivity_pct"]=100*g.positives/g.tests.replace(0,pd.NA)
    return g.sort_values("completeness_pct",ascending=False)

def data_quality_summary(raw,clean,errors):
    return pd.DataFrame([{"check":"Raw records","count":len(raw)},{"check":"Clean records","count":len(clean)},
    {"check":"Duplicate records removed","count":int((errors.issue=="duplicate_record").sum())},
    {"check":"Negative values set missing","count":int((errors.issue=="negative_value").sum())},
    {"check":"Positives exceeding tests set missing","count":int((errors.issue=="positives_exceed_tests").sum())},
    {"check":"Missing indicator cells","count":int(clean[INDICATORS].isna().sum().sum())},
    {"check":"Missing reports","count":int(clean.report_submitted.eq(0).sum())}])

def stockout_summary(df):
    g=df.groupby(["facility_id","facility_name","district"]).agg(months=("stockout_days","size"),stockout_months=("stockout_days",lambda s:int(s.gt(0).sum())),
    total_stockout_days=("stockout_days","sum"),mean_stockout_days=("stockout_days","mean"),max_stockout_days=("stockout_days","max")).reset_index()
    g["stockout_month_pct"]=100*g.stockout_months/g.months
    return g.sort_values(["total_stockout_days","stockout_months"],ascending=False)

def monthly_trends(df):
    return df.groupby("month",as_index=False).agg(opd_visits=("opd_visits","sum"),malaria_tests=("malaria_tests","sum"),
    malaria_positives=("malaria_positives","sum"),anc_visits=("anc_visits","sum"),deliveries=("deliveries","sum"),
    immunization_doses=("immunization_doses","sum"),hiv_tests=("hiv_tests","sum"),lab_tests=("lab_tests","sum"),
    completeness_pct=("report_submitted",lambda s:100*s.mean()),stockout_days=("stockout_days","sum"))
