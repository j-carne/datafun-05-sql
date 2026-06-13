"""app_dynon_duckdb_jcarne.py - Dynon flight data pipeline.

Author: Jereme Carne
Date: 2026-06

Purpose:
- Read Dynon avionics CSV into a DuckDB database.
- Use Python to automate SQL scripts (stored in files).
- Query engine health, fuel flow, and altitude data.
- Visualize max CHT by cylinder.

Paths (relative to repo root):
   SQL:  sql/duckdb/case_dynon_*.sql
   CSV:  data/raw/dynon_data.csv
   DB:   artifacts/duckdb/dynon.duckdb
"""

# === DECLARE IMPORTS ===

import logging
from pathlib import Path
from typing import Final

# External (must be listed in pyproject.toml)
from datafun_toolkit.logger import get_logger, log_header
import duckdb
import matplotlib.pyplot as plt
import pandas as pd

# === CONFIGURE LOGGER ONCE PER MODULE (FILE) ===

LOG: logging.Logger = get_logger("P05", level="DEBUG")

# === DECLARE GLOBAL CONSTANTS ===

ROOT_DIR: Final[Path] = Path.cwd()

DATA_RAW_DIR: Final[Path] = ROOT_DIR / "data" / "raw"
ARTIFACTS_DIR: Final[Path] = ROOT_DIR / "artifacts" / "duckdb"
SQL_DIR: Final[Path] = ROOT_DIR / "sql" / "duckdb"

DYNON_CSV: Final[Path] = DATA_RAW_DIR / "dynon_data.csv"
DB_PATH: Final[Path] = ARTIFACTS_DIR / "dynon.duckdb"

# === DECLARE HELPER FUNCTION:  CELSIUS TO FAHRENHEIT ===


def c_to_f(celsius: float) -> float:
    """Convert Celsius to Fahrenheit.

    Args:
        celsius (float): Temperature in Celsius.

    Returns:
        float: Temperature in Fahrenheit.
    """
    return (celsius * 9 / 5) + 32


# === DECLARE HELPER FUNCTION:  READ SQL FROM PATH ===


def read_sql(sql_path: Path) -> str:
    """Read a SQL file from disk.

    Args:
        sql_path (Path): Path to the SQL file.

    Returns:
        str: The contents of the SQL file as a string.
    """
    return sql_path.read_text(encoding="utf-8")


# === DECLARE HELPER FUNCTION:  RUN SQL ACTION (NO RESULTS) ===


def run_sql_script(con: duckdb.DuckDBPyConnection, sql_path: Path) -> None:
    """Execute a SQL action script file (DDL or cleanup).

    Args:
        con (duckdb.DuckDBPyConnection): DuckDB connection object.
        sql_path (Path): Path to the SQL file to be executed.

    Returns:
        None
    """
    LOG.info(f"RUN SQL script: {sql_path}")
    sql_text = read_sql(sql_path)
    con.execute(sql_text)
    LOG.info(f"DONE SQL script: {sql_path}")


# === DECLARE HELPER FUNCTION:  RUN SQL QUERY (LOG RESULTS) ===


def run_sql_query(con: duckdb.DuckDBPyConnection, sql_path: Path) -> tuple:
    """Execute a SQL query script file and log results.

    Args:
        con (duckdb.DuckDBPyConnection): DuckDB connection object.
        sql_path (Path): Path to the SQL file to be executed.

    Returns:
        tuple: (rows, columns) from the query result.
    """
    LOG.info("")
    LOG.info(f"RUN SQL query: {sql_path}")
    sql_text = read_sql(sql_path)

    result = con.execute(sql_text)
    rows = result.fetchall()
    columns = [col[0] for col in result.description]

    LOG.info("====================================")
    LOG.info(sql_path.name)
    LOG.info("====================================")
    LOG.info(", ".join(columns))

    for row in rows:
        LOG.info(", ".join(str(value) for value in row))

    return rows, columns


# === DECLARE HELPER FUNCTION:  LOAD DYNON CSV ===


def load_dynon_csv(con: duckdb.DuckDBPyConnection, csv_path: Path) -> None:
    """Load Dynon CSV into flight_data table using pandas.

    Pandas handles the messy column names cleanly, then DuckDB
    reads directly from the DataFrame in memory.

    Args:
        con (duckdb.DuckDBPyConnection): DuckDB connection object.
        csv_path (Path): Path to the Dynon CSV file.

    Returns:
        None
    """
    LOG.info(f"LOAD CSV -> flight_data: {csv_path}")

    df = pd.read_csv(csv_path, low_memory=False)
    df = df[
        [
            "Session Time",
            "System Time",
            "Indicated Airspeed (knots)",
            "Pressure Altitude (ft)",
            "Vertical Speed (ft/min)",
            "OAT (deg C)",
            "RPM L",
            "RPM R",
            "Oil Pressure (PSI)",
            "Oil Temp (deg C)",
            "CHT 1 (deg C)",
            "CHT 2 (deg C)",
            "CHT 3 (deg C)",
            "CHT 4 (deg C)",
            "EGT 1 (deg C)",
            "EGT 2 (deg C)",
            "EGT 3 (deg C)",
            "EGT 4 (deg C)",
            "Total Fuel Flow (gal/hr)",
            "Fuel Remaining (gal)",
        ]
    ]
    df.columns = [
        "session_time",
        "system_time",
        "indicated_airspeed",
        "pressure_altitude",
        "vertical_speed",
        "oat",
        "rpm_l",
        "rpm_r",
        "oil_pressure",
        "oil_temp",
        "cht_1",
        "cht_2",
        "cht_3",
        "cht_4",
        "egt_1",
        "egt_2",
        "egt_3",
        "egt_4",
        "fuel_flow_total",
        "fuel_remaining",
    ]

    con.execute("INSERT INTO flight_data SELECT * FROM df")
    LOG.info(f"DONE loading flight_data: {len(df)} rows")


# === DECLARE HELPER FUNCTION:  PLOT MAX CHT BY CYLINDER ===


def plot_cht_max(rows: list, columns: list) -> None:
    """Plot max CHT by cylinder as a bar chart in Fahrenheit.

    Dynon records CHT in Celsius. Converted to Fahrenheit for display
    since the aircraft warning threshold is 400 degrees F.

    Args:
        rows (list): Query result rows.
        columns (list): Column names from the query result.

    Returns:
        None
    """
    col_idx = {col: i for i, col in enumerate(columns)}
    cylinders = [row[col_idx["cylinder"]] for row in rows]
    max_chts_f = [round(c_to_f(row[col_idx["max_cht"]]), 1) for row in rows]

    plt.figure(figsize=(8, 5))
    plt.bar(
        cylinders,
        max_chts_f,
        color=["steelblue", "darkorange", "seagreen", "firebrick"],
    )
    plt.axhline(y=400, color="red", linestyle="--", linewidth=1, label="400°F Warning")
    plt.title("Max CHT by Cylinder")
    plt.xlabel("Cylinder")
    plt.ylabel("Max CHT (°F)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(ARTIFACTS_DIR / "cht_max_by_cylinder.png")
    LOG.info("SAVED chart: cht_max_by_cylinder.png")
    plt.close()


# === DEFINE THE MAIN FUNCTION ===


def main() -> None:
    """Run the Dynon flight data pipeline."""
    log_header(LOG, "P05 Dynon Flight Data Pipeline (DuckDB)")

    LOG.info("START main()")
    LOG.info(f"ROOT_DIR: {ROOT_DIR}")
    LOG.info(f"DATA_RAW_DIR: {DATA_RAW_DIR}")
    LOG.info(f"SQL_DIR: {SQL_DIR}")
    LOG.info(f"DB_PATH: {DB_PATH}")

    # Make sure the artifacts directory exists
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    # Open a DuckDB connection
    con = duckdb.connect(str(DB_PATH))

    try:
        # ----------------------------------------------------
        # STEP 1: CLEAN
        # ----------------------------------------------------
        run_sql_script(con, SQL_DIR / "case_dynon_clean.sql")

        # ----------------------------------------------------
        # STEP 2: BOOTSTRAP (create table, then load CSV via pandas)
        # ----------------------------------------------------
        run_sql_script(con, SQL_DIR / "case_dynon_bootstrap.sql")
        load_dynon_csv(con, DYNON_CSV)

        # ----------------------------------------------------
        # STEP 3: RUN QUERIES
        # ----------------------------------------------------
        run_sql_query(con, SQL_DIR / "case_dynon_query_fuel_flow.sql")
        run_sql_query(con, SQL_DIR / "case_dynon_query_altitude_time.sql")

        rows, columns = run_sql_query(con, SQL_DIR / "case_dynon_query_cht_max.sql")
        plot_cht_max(rows, columns)

        LOG.info("========================")
        LOG.info("Executed successfully!")
        LOG.info("========================")

    finally:
        con.close()

    LOG.info("END main()")


# === CONDITIONAL EXECUTION GUARD ===

if __name__ == "__main__":
    main()
