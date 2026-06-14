import csv
import json
import re

db = {}
_fleet = {}

_MILITARY_OP_KEYWORDS = [
    'air force', 'navy', 'army', 'military', 'defence', 'defense',
    'royal air', 'marine corps', 'coast guard', 'national guard',
    'bundeswehr', 'luftwaffe', 'aeronautica', 'fuerza aerea',
    'naval', 'armada',
]

# ICAO hex ranges allocated to military operators
# Each entry is (inclusive_start, inclusive_end)
_MILITARY_HEX_RANGES = [
    (0xAE0000, 0xAFFFFF),  # US Military
    (0x43C000, 0x43CFFF),  # UK Military (RAF)
    (0x7C0000, 0x7FFFFF),  # Australia military block (partial)
    (0x800000, 0x83FFFF),  # India military (partial)
    (0x710000, 0x717FFF),  # Germany military (Luftwaffe)
]

# Callsign prefixes used by commercial airlines (3-letter ICAO codes)
# A flight is commercial if its callsign starts with a known airline prefix
_AIRLINE_CALLSIGN_RE = re.compile(r'^[A-Z]{3}\d', re.ASCII)
# Private/GA aircraft usually broadcast their registration as callsign
_REGISTRATION_CALLSIGN_RE = re.compile(r'^[A-Z]\d|^N\d|^\d', re.ASCII)

_MILITARY_CALLSIGN_PREFIXES = [
    'RCH', 'REACH', 'EVAC', 'SWORD', 'VIPER', 'EAGLE', 'JOLLY',
    'BRUTE', 'GHOST', 'RACER', 'COBRA', 'ZEUS', 'MARS', 'ATLAS',
    'GIANT', 'VENUS', 'IRON', 'STEEL', 'BISON', 'BOXER',
]


def load(path="aircraft-database-complete-2025-08.csv", fleet_path="fleet_sizes.json"):
    global _fleet
    with open(path) as f:
        for row in csv.DictReader(f, quotechar="'"):
            db[row["icao24"].lower()] = row
    try:
        with open(fleet_path) as f:
            _fleet = json.load(f)
    except FileNotFoundError:
        pass


def get(hex_id):
    return db.get(hex_id.lower())


def get_rarity(type_code):
    """Return rarity tier string: COMM, UNCOM, RARE, or LEGEND."""
    entry = _fleet.get(type_code.upper() if type_code else '')
    return entry['rarity'] if entry else 'LEGEND'


def get_count(type_code):
    """Return database registration count for a type code."""
    entry = _fleet.get(type_code.upper() if type_code else '')
    return entry['count'] if entry else 0


def classify_category(hex_id, callsign=None, operator=None):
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
                return 'MIL'
    except (ValueError, TypeError):
        pass

    # 2. Operator field (from DB or passed directly)
    if operator is None and hex_id:
        row = db.get(hex_id.lower())
        operator = row.get('operator', '') if row else ''
    if operator:
        op_lower = operator.lower()
        if any(kw in op_lower for kw in _MILITARY_OP_KEYWORDS):
            return 'MIL'
        # Has an operator name that isn't military → likely commercial
        return 'COML'

    # 3. Callsign pattern
    if callsign:
        cs = callsign.strip().upper()
        if any(cs.startswith(p) for p in _MILITARY_CALLSIGN_PREFIXES):
            return 'MIL'
        if _AIRLINE_CALLSIGN_RE.match(cs):
            return 'COML'

    return 'PRIV'


def get_label(type_code, hex_id, callsign=None, operator=None):
    """Return the combined display label, e.g. 'COML-RARE' or 'MIL-LEGEND'."""
    rarity = get_rarity(type_code)
    category = classify_category(hex_id, callsign=callsign, operator=operator)
    return f'{category}-{rarity}'