-- sql/duckdb/case_dynon_query_altitude_time.sql
-- ============================================================
-- PURPOSE
-- ============================================================
-- Count samples spent in each altitude band.
-- Each sample is 0.5 seconds, so divide by 120 for minutes.

SELECT
    CASE
        WHEN pressure_altitude < 2000               THEN 'Below 2000 ft'
        WHEN pressure_altitude BETWEEN 2000 AND 4000 THEN '2000-4000 ft'
        WHEN pressure_altitude BETWEEN 4000 AND 6000 THEN '4000-6000 ft'
        WHEN pressure_altitude > 6000               THEN 'Above 6000 ft'
    END AS altitude_band,
    COUNT(*) AS sample_count,
    ROUND(COUNT(*) / 120.0, 1) AS approx_minutes
FROM flight_data
WHERE pressure_altitude IS NOT NULL
GROUP BY altitude_band
ORDER BY MIN(pressure_altitude);
