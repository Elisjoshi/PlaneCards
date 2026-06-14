#!/usr/bin/env python3
"""
Convert aircraft-database-complete-2025-08.csv → aircraft.db (SQLite).
Run once: python3 tools/build_aircraft_db.py
"""
import csv
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "aircraft-database-complete-2025-08.csv"
DB_PATH  = ROOT / "aircraft.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS aircraft (
    icao24          TEXT PRIMARY KEY,
    registration    TEXT,
    manufacturerName TEXT,
    model           TEXT,
    typecode        TEXT,
    serialNumber    TEXT,
    lineNumber      TEXT,
    icaoAircraftClass TEXT,
    operator        TEXT,
    operatorCallsign TEXT,
    operatorIcao    TEXT,
    operatorIata    TEXT,
    owner           TEXT,
    testReg         TEXT,
    registered      TEXT,
    regUntil        TEXT,
    status          TEXT,
    built           TEXT,
    firstFlightDate TEXT,
    seatConfiguration TEXT,
    engines         TEXT,
    modes           TEXT,
    adsb            TEXT,
    acars           TEXT,
    notes           TEXT,
    categoryDescription TEXT
);
CREATE INDEX IF NOT EXISTS idx_icao24 ON aircraft(icao24);
CREATE INDEX IF NOT EXISTS idx_typecode ON aircraft(typecode);
"""

def main():
    if not CSV_PATH.exists():
        print(f"ERROR: CSV not found at {CSV_PATH}")
        sys.exit(1)

    print(f"Reading {CSV_PATH} ...")
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)

    with open(CSV_PATH) as f:
        reader = csv.DictReader(f, quotechar="'")
        rows = []
        cols = [
            "icao24","registration","manufacturerName","model","typecode",
            "serialNumber","lineNumber","icaoAircraftClass","operator",
            "operatorCallsign","operatorIcao","operatorIata","owner",
            "testReg","registered","regUntil","status","built",
            "firstFlightDate","seatConfiguration","engines","modes",
            "adsb","acars","notes","categoryDescription",
        ]
        placeholders = ",".join("?" * len(cols))
        insert_sql = f"INSERT OR REPLACE INTO aircraft ({','.join(cols)}) VALUES ({placeholders})"

        for i, row in enumerate(reader):
            rows.append(tuple(row.get(c, "") for c in cols))
            if len(rows) >= 5000:
                conn.executemany(insert_sql, rows)
                rows = []
            if i % 50000 == 0:
                print(f"  {i:,} rows...")

        if rows:
            conn.executemany(insert_sql, rows)

    conn.commit()
    count = conn.execute("SELECT COUNT(*) FROM aircraft").fetchone()[0]
    conn.close()
    print(f"Done. {count:,} aircraft in {DB_PATH}")

if __name__ == "__main__":
    main()
