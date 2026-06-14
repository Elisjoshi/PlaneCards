import time
from dataclasses import dataclass, field
from typing import Optional

STALE_AFTER = 60.0  # seconds before an aircraft is dropped from the tracker


@dataclass
class AircraftState:
    hex_id: str
    last_seen: float = field(default_factory=time.time)
    callsign: Optional[str] = None
    alt: Optional[int] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    spd: Optional[int] = None
    hdg: Optional[int] = None
    sqk: Optional[str] = None


# Shared in-process state; feed.py writes, detector.py reads
tracker: dict[str, AircraftState] = {}


def update(hex_id: str, *, callsign=None, alt=None, lat=None, lon=None,
           spd=None, hdg=None, sqk=None) -> None:
    if hex_id not in tracker:
        tracker[hex_id] = AircraftState(hex_id=hex_id)
    p = tracker[hex_id]
    p.last_seen = time.time()
    if callsign:
        p.callsign = callsign
    if alt is not None:
        p.alt = alt
    if lat is not None:
        p.lat = lat
    if lon is not None:
        p.lon = lon
    if spd is not None:
        p.spd = spd
    if hdg is not None:
        p.hdg = hdg
    if sqk is not None:
        p.sqk = sqk


def active(window: float = STALE_AFTER) -> dict[str, AircraftState]:
    """Return aircraft heard within the last `window` seconds."""
    cutoff = time.time() - window
    return {h: p for h, p in tracker.items() if p.last_seen >= cutoff}
