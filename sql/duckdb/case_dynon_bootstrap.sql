-- sql/duckdb/case_dynon_bootstrap.sql
-- ============================================================
-- PURPOSE
-- ============================================================
-- Create the flight_data table.
-- CSV loading is handled in Python using the absolute path.

CREATE TABLE flight_data (
    session_time        DOUBLE,
    system_time         VARCHAR,
    indicated_airspeed  DOUBLE,
    pressure_altitude   DOUBLE,
    vertical_speed      DOUBLE,
    oat                 DOUBLE,
    rpm_l               DOUBLE,
    rpm_r               DOUBLE,
    oil_pressure        DOUBLE,
    oil_temp            DOUBLE,
    cht_1               DOUBLE,
    cht_2               DOUBLE,
    cht_3               DOUBLE,
    cht_4               DOUBLE,
    egt_1               DOUBLE,
    egt_2               DOUBLE,
    egt_3               DOUBLE,
    egt_4               DOUBLE,
    fuel_flow_total     DOUBLE,
    fuel_remaining      DOUBLE
);
