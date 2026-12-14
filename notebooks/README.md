# Analysis notebooks

Suggested notebook sequence:
1. `01_exploratory_data_analysis.ipynb` — completeness, distributions and seasonality.
2. `02_facility_scoring.ipynb` — validate score weights and compare facility groups.
3. `03_early_warning_evaluation.ipynb` — evaluate alert sensitivity using controlled synthetic scenarios.

Core reusable logic is in `src/analysis.py` so notebooks and the Streamlit app share the same definitions.
