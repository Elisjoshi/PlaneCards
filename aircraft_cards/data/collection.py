"""
SQLite collection — persists every catch across sessions.
"""
import sqlite3
from datetime import datetime
from pathlib import Path

_conn: sqlite3.Connection | None = None

SCHEMA = """
CREATE TABLE IF NOT EXISTS catches (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    serial      INTEGER,
    hex_id      TEXT NOT NULL,
    typecode    TEXT,
    callsign    TEXT,
    operator    TEXT,
    registration TEXT,
    label       TEXT,
    alt         INTEGER,
    spd         INTEGER,
    hdg         INTEGER,
    sqk         TEXT,
    lat         REAL,
    lon         REAL,
    caught_at   TEXT NOT NULL
);
"""

def init(path: str | Path) -> None:
    global _conn
    _conn = sqlite3.connect(str(path), check_same_thread=False)
    _conn.row_factory = sqlite3.Row
    _conn.execute(SCHEMA)
    _conn.commit()

def save(
    serial: int | None,
    hex_id: str,
    typecode: str,
    callsign: str | None,
    operator: str | None,
    registration: str | None,
    label: str,
    alt: int | None,
    spd: int | None,
    hdg: int | None,
    sqk: str | None,
    lat: float | None,
    lon: float | None,
) -> int:
    """Insert a catch and return its row id."""
    cur = _conn.execute(
        """INSERT INTO catches
           (serial,hex_id,typecode,callsign,operator,registration,
            label,alt,spd,hdg,sqk,lat,lon,caught_at)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (serial, hex_id, typecode, callsign, operator, registration,
         label, alt, spd, hdg, sqk, lat, lon,
         datetime.now().isoformat(timespec="seconds")),
    )
    _conn.commit()
    return cur.lastrowid

def all_catches() -> list[sqlite3.Row]:
    """All catches, newest first."""
    return _conn.execute(
        "SELECT * FROM catches ORDER BY caught_at DESC"
    ).fetchall()

def count_typecode(typecode: str) -> int:
    row = _conn.execute(
        "SELECT COUNT(*) FROM catches WHERE typecode=?", (typecode,)
    ).fetchone()
    return row[0]

def total_count() -> int:
    row = _conn.execute("SELECT COUNT(*) FROM catches").fetchone()
    return row[0]

def next_serial() -> int:
    """Next serial number (max existing + 1, or 1 if empty)."""
    row = _conn.execute("SELECT MAX(serial) FROM catches").fetchone()
    return (row[0] or 0) + 1
