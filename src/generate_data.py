"""Generate reproducible synthetic monthly health-facility performance data."""
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
FACILITIES = [
    (f"F{i:02d}", f"Facility {i:02d}", ["Hospital", "Health Centre", "Clinic"][(i-1) % 3],
     ["Bamenda", "Bafut", "Santa", "Tubah", "Mbengwi", "Fundong"][(i-1) % 6],
     800 + (i * 317) % 2400)
    for i in range(1, 27)
]

def generate_data(output: str | Path = "data/raw/facility_monthly.csv") -> pd.DataFrame:
    """Create 26 facilities x 36 months with realistic patterns and reporting gaps."""
    rng = np.random.default_rng(SEED)
    months = pd.date_range("2024-01-01", periods=36, freq="MS")
    rows = []
    for idx, (fid, name, ftype, district, size) in enumerate(FACILITIES, start=1):
        baseline = size / 1000
        reliability = 0.72 if idx in (5, 13, 21) else 0.94
        for month in months:
            season = 1 + 0.18 * np.sin(2 * np.pi * (month.month - 1) / 12)
            opd = max(0, int(rng.normal(430 * baseline * season, 45 * baseline)))
            malaria_tests = max(0, int(opd * rng.uniform(.20, .36)))
            positivity = np.clip(.24 + .10 * np.sin(2*np.pi*(month.month-1)/12) + rng.normal(0,.035), .05, .65)
            positives = int(rng.binomial(malaria_tests, positivity))
            row = {
                "facility_id": fid, "facility_name": name, "facility_type": ftype,
                "district": district, "facility_size": size, "month": month.strftime("%Y-%m-%d"),
                "report_submitted": int(rng.random() < reliability),
                "reporting_timeliness_pct": round(float(np.clip(rng.normal(86 if reliability>.8 else 65, 12), 0, 100)), 1),
                "opd_visits": opd, "malaria_tests": malaria_tests, "malaria_positives": positives,
                "anc_visits": max(0, int(rng.normal(72*baseline*season, 12))),
                "deliveries": max(0, int(rng.normal(24*baseline, 5))),
                "immunization_doses": max(0, int(rng.normal(115*baseline*season, 18))),
                "hiv_tests": max(0, int(rng.normal(38*baseline, 8))),
                "lab_tests": max(0, int(rng.normal(190*baseline*season, 30))),
                "staff_on_duty": max(1, int(rng.normal(8 + baseline*3, 2))),
                "stockout_days": int(rng.choice([0, 0, 0, 1, 2, 5, 8], p=[.42,.15,.12,.12,.08,.07,.04])),
            }
            if not row["report_submitted"]:
                for col in ["opd_visits", "malaria_tests", "malaria_positives", "anc_visits", "deliveries", "immunization_doses", "hiv_tests", "lab_tests"]:
                    row[col] = np.nan
            rows.append(row)
    df = pd.DataFrame(rows)
    # A few realistic data-quality defects for demonstrating validation.
    submitted = df.index[df.report_submitted.eq(1)].to_numpy()
    for ix in rng.choice(submitted, size=12, replace=False):
        df.loc[ix, "malaria_positives"] = df.loc[ix, "malaria_tests"] + 5
    for ix in rng.choice(submitted, size=8, replace=False):
        df.loc[ix, "opd_visits"] = -abs(int(df.loc[ix, "opd_visits"]))
    df = pd.concat([df, df.iloc[[10, 75]]], ignore_index=True)
    path = Path(output); path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return df

if __name__ == "__main__":
    data = generate_data()
    print(f"Saved {len(data):,} rows to data/raw/facility_monthly.csv")
