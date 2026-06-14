import socket
import threading
import time
import lookup
from card import show_card

lookup.load()

planes = {}
caught_set = set()
model_counts = {}  # typecode -> count
serial = 0

def listen():
    s = socket.socket()
    s.connect(("localhost", 30003))
    for line in s.makefile():
        parts = line.strip().split(",")
        if len(parts) < 22:
            continue
        hex_id = parts[4]
        alt = parts[11]
        lat = parts[14]
        lon = parts[15]
        callsign = parts[10].strip()
        planes.setdefault(hex_id, {})["seen"] = time.time()
        if alt:
            planes[hex_id]["alt"] = int(alt)
        if lat:
            planes[hex_id]["lat"] = float(lat)
        if lon:
            planes[hex_id]["lon"] = float(lon)
        if callsign:
            planes[hex_id]["callsign"] = callsign

threading.Thread(target=listen, daemon=True).start()

print("Press ENTER to catch a plane...")
while True:
    input()
    now = time.time()
    active = {h: p for h, p in planes.items() if now - p.get("seen", 0) < 60}
    with_full = {h: p for h, p in active.items()}
    uncaught = {h: p for h, p in with_full.items() if h not in caught_set}
    print(f"planes:{len(planes)} active:{len(active)} full:{len(with_full)} uncaught:{len(uncaught)}")
    if not uncaught:
        print("No new planes to catch.")
        continue
    caught = min(uncaught.items(), key=lambda x: x[1].get("alt", 99999))
    hex_id, data = caught
    caught_set.add(hex_id)
    info = lookup.get(hex_id) or {}
    typecode = info.get("typecode", "UNKNOWN")
    model_counts[typecode] = model_counts.get(typecode, 0) + 1
    if model_counts[typecode] == 1:
        serial += 1
        print(f"NEW MODEL: {typecode} #{serial}")
        show_card(hex_id, data, info, serial, model_counts[typecode])
    else:
        print(f"SEEN AGAIN: {typecode} x{model_counts[typecode]}")
        show_card(hex_id, data, info, None, model_counts[typecode])

