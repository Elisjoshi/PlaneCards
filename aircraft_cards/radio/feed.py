"""
SBS (BaseStation) listener for dump1090.
Connects to localhost:30003, parses MSG sentences, and updates the tracker.
Reconnects automatically if the connection drops.
"""

import socket
import threading
import time

from .tracker import update


def start(host: str = "localhost", port: int = 30003) -> threading.Thread:
    t = threading.Thread(target=_loop, args=(host, port), daemon=True)
    t.start()
    return t


def _loop(host: str, port: int) -> None:
    while True:
        try:
            with socket.create_connection((host, port), timeout=10) as s:
                for line in s.makefile():
                    _parse(line)
        except (ConnectionRefusedError, OSError):
            time.sleep(5)  # dump1090 not running yet; retry


def _parse(line: str) -> None:
    parts = line.strip().split(",")
    if len(parts) < 22:
        return
    hex_id = parts[4]
    if not hex_id:
        return
    callsign = parts[10].strip() or None
    alt      = int(parts[11]) if parts[11] else None
    spd      = int(float(parts[12])) if parts[12] else None
    hdg      = int(float(parts[13])) if parts[13] else None
    lat      = float(parts[14]) if parts[14] else None
    lon      = float(parts[15]) if parts[15] else None
    sqk      = parts[17].strip() or None
    update(hex_id, callsign=callsign, alt=alt, lat=lat, lon=lon,
           spd=spd, hdg=hdg, sqk=sqk)
