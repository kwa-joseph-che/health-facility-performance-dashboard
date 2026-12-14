-- Monthly reporting completeness by district
SELECT district, COUNT(*) AS expected_reports,
       SUM(report_submitted) AS submitted_reports,
       ROUND(100.0 * SUM(report_submitted) / COUNT(*), 1) AS completeness_pct
FROM facility_monthly GROUP BY district ORDER BY completeness_pct;

-- Malaria positivity by month
SELECT substr(month, 1, 7) AS reporting_month,
       SUM(malaria_positives) AS positives, SUM(malaria_tests) AS tests,
       ROUND(100.0 * SUM(malaria_positives) / NULLIF(SUM(malaria_tests), 0), 1) AS positivity_pct
FROM facility_monthly GROUP BY reporting_month ORDER BY reporting_month;

-- Stock-out burden by facility
SELECT facility_name, district, AVG(stockout_days) AS mean_stockout_days
FROM facility_monthly GROUP BY facility_id, facility_name, district
ORDER BY mean_stockout_days DESC;
