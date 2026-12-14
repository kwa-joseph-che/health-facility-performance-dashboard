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
