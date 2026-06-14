"""
Aircraft lookup — SQLite-backed, queries on demand (no full load into RAM).
fleet_sizes.json is still loaded into memory (it's only ~50KB).
"""
import json
import re
import sqlite3
from pathlib import Path

_conn: sqlite3.Connection | None = None
_fleet: dict = {}

# ── Military detection ────────────────────────────────────────────────────────
_MILITARY_OP_KEYWORDS = [
    'air force', 'navy', 'army', 'military', 'defence', 'defense',
    'royal air', 'marine corps', 'coast guard', 'national guard',
    'bundeswehr', 'luftwaffe', 'aeronautica', 'fuerza aerea',
    'naval', 'armada',
]
_MILITARY_HEX_RANGES = [
    (0xAE0000, 0xAFFFFF),
    (0x43C000, 0x43CFFF),
    (0x7C0000, 0x7FFFFF),
    (0x800000, 0x83FFFF),
    (0x710000, 0x717FFF),
]
_AIRLINE_CALLSIGN_RE = re.compile(r'^[A-Z]{3}\d', re.ASCII)
_MILITARY_CALLSIGN_PREFIXES = [
    'RCH','REACH','EVAC','SWORD','VIPER','EAGLE','JOLLY',
    'BRUTE','GHOST','RACER','COBRA','ZEUS','MARS','ATLAS',
    'GIANT','VENUS','IRON','STEEL','BISON','BOXER',
]


def load(path: str = None, fleet_path: str = None) -> None:
    """
    Open the SQLite aircraft database and load fleet_sizes.json.
    `path` can be the CSV path (ignored — DB is used instead) or the .db path.
    Pass fleet_path for the fleet_sizes.json location.
    """
    global _conn, _fleet

    # Resolve DB path — accept either the CSV path or DB path, find aircraft.db
    if path:
        p = Path(path)
        db_path = p.parent / "aircraft.db" if p.suffix == ".csv" else p
    else:
        db_path = Path(__file__).resolve().parent.parent.parent / "aircraft.db"

    if not db_path.exists():
        raise FileNotFoundError(
            f"aircraft.db not found at {db_path}. "
            f"Run: python3 tools/build_aircraft_db.py"
        )

    _conn = sqlite3.connect(str(db_path), check_same_thread=False)
    _conn.row_factory = sqlite3.Row

    # fleet_sizes.json — small enough to keep in memory
    if fleet_path:
        fp = Path(fleet_path)
    else:
        fp = db_path.parent / "fleet_sizes.json"
    try:
        with open(fp) as f:
            _fleet = json.load(f)
    except FileNotFoundError:
        pass


def get(hex_id: str) -> dict | None:
    """Return a dict for the given ICAO hex, or None if not found."""
    if _conn is None:
        return None
    row = _conn.execute(
        "SELECT * FROM aircraft WHERE icao24 = ?", (hex_id.lower(),)
    ).fetchone()
    return dict(row) if row else None


def get_rarity(type_code: str) -> str:
    """Return rarity tier string: COMM, UNCOM, RARE, or LEGEND."""
    entry = _fleet.get((type_code or "").upper())
    return entry["rarity"] if entry else "LEGEND"


def get_count(type_code: str) -> int:
    """Return database registration count for a type code."""
    entry = _fleet.get((type_code or "").upper())
    return entry["count"] if entry else 0


def classify_category(hex_id: str, callsign: str = None, operator: str = None) -> str:
    """
    Return category string: COML, PRIV, or MIL.

    Checks in priority order:
      1. ICAO hex range  → MIL
      2. Operator string → MIL or COML
      3. Callsign pattern → MIL, COML, or PRIV
      4. Default         → PRIV
    """
    # 1. Hex range
    try:
        hex_int = int(hex_id, 16)
        for lo, hi in _MILITARY_HEX_RANGES:
            if lo <= hex_int <= hi:
                return "MIL"
    except (ValueError, TypeError):
        pass

    # 2. Operator field (from DB or passed directly)
    if operator is None and hex_id and _conn:
        row = _conn.execute(
            "SELECT operator FROM aircraft WHERE icao24 = ?", (hex_id.lower(),)
        ).fetchone()
        operator = row["operator"] if row else ""

    if operator:
        op_lower = operator.lower()
        if any(kw in op_lower for kw in _MILITARY_OP_KEYWORDS):
            return "MIL"
        # Has an operator name that isn't military → likely commercial
        return "COML"

    # 3. Callsign pattern
    if callsign:
        cs = callsign.strip().upper()
        if any(cs.startswith(p) for p in _MILITARY_CALLSIGN_PREFIXES):
            return "MIL"
        if _AIRLINE_CALLSIGN_RE.match(cs):
            return "COML"

    return "PRIV"


def get_label(type_code: str, hex_id: str, callsign: str = None, operator: str = None) -> str:
    """Return the combined display label, e.g. 'COML-RARE' or 'MIL-LEGEND'."""
    rarity   = get_rarity(type_code)
    category = classify_category(hex_id, callsign=callsign, operator=operator)
    return f"{category}-{rarity}"
