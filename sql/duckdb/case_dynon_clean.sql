-- sql/duckdb/case_dynon_clean.sql
-- ============================================================
-- PURPOSE
-- ============================================================
-- Drop existing Dynon table so the pipeline can re-run cleanly.

DROP TABLE IF EXISTS flight_data;
