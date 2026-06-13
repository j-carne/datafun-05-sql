-- sql/duckdb/case_dynon_query_fuel_flow.sql
-- ============================================================
-- PURPOSE
-- ============================================================
-- Summarize fuel flow statistics during cruise conditions.
-- Cruise defined as RPM > 2000 and airspeed > 80 knots.

SELECT
    ROUND(AVG(fuel_flow_total), 2) AS avg_fuel_flow,
    ROUND(MIN(fuel_flow_total), 2) AS min_fuel_flow,
    ROUND(MAX(fuel_flow_total), 2) AS max_fuel_flow,
    COUNT(*) AS sample_count
FROM flight_data
WHERE rpm_l > 2000
  AND indicated_airspeed > 80
  AND fuel_flow_total IS NOT NULL;
