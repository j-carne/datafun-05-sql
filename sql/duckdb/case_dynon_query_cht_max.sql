-- sql/duckdb/case_dynon_query_cht_max.sql
-- ============================================================
-- PURPOSE
-- ============================================================
-- Find the maximum CHT recorded for each cylinder.
-- High CHT is a key engine health indicator.

SELECT
    'CHT 1' AS cylinder,
    ROUND(MAX(cht_1), 1) AS max_cht
FROM flight_data WHERE cht_1 IS NOT NULL

UNION ALL

SELECT
    'CHT 2',
    ROUND(MAX(cht_2), 1)
FROM flight_data WHERE cht_2 IS NOT NULL

UNION ALL

SELECT
    'CHT 3',
    ROUND(MAX(cht_3), 1)
FROM flight_data WHERE cht_3 IS NOT NULL

UNION ALL

SELECT
    'CHT 4',
    ROUND(MAX(cht_4), 1)
FROM flight_data WHERE cht_4 IS NOT NULL

ORDER BY cylinder;
