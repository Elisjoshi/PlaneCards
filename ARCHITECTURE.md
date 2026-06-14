# PlaneCards Software Architecture

PlaneCards is a handheld ADS-B aircraft "trading card" collector. It listens to 1090 MHz radio broadcasts from aircraft overhead, lets the user "catch" a plane with a button press, and renders a unique trading card on a 2.7" e-ink display. The system runs fully offline on a Raspberry Pi Zero 2 W after an initial one-time data load.

---

## How dump1090-fa Works Under the Hood

dump1090-fa (the FlightAware fork of dump1090) is the radio frontend that turns raw radio signals into structured aircraft data. It operates entirely locally with no internet dependency.

**Signal acquisition.** An RTL-SDR USB dongle tunes to 1090 MHz and streams raw 8-bit I/Q samples at 2 MHz to dump1090-fa via libusb. The dongle's RTL2832U chip handles analog-to-digital conversion; the R820T2 tuner selects the 1090 MHz band.

**Pulse detection and demodulation.** dump1090-fa computes the magnitude of each I/Q sample pair (sqrt(I^2 + Q^2), approximated with a lookup table for speed). It then scans the magnitude stream for Mode S preambles: a specific 8-microsecond pattern of high/low pulses (1010000101000000). When a preamble is detected, it extracts the following 56 or 112 bits by sampling magnitude at each bit position — high magnitude = 1, low = 0.

**Message decoding.** Raw bit frames are validated via CRC-24 (a 24-bit checksum appended to every Mode S message). Valid frames are decoded by Downlink Format (DF). The key formats are: DF17/18 (Extended Squitter / ADS-B), which carry aircraft position, velocity, identification, and altitude in 112-bit messages; DF4/5/20/21 (surveillance replies), which carry altitude and squawk codes in 56-bit messages. Each message includes a 24-bit ICAO address uniquely identifying the aircraft.

**ADS-B content extraction.** Within DF17 messages, Type Codes determine the payload: TC 1-4 = aircraft identification (callsign, 8 characters encoded in 6-bit chars); TC 9-18 = airborne position (CPR-encoded latitude/longitude using compact position reporting, which requires two messages — odd and even frames — to resolve a global position); TC 19 = airborne velocity (ground speed, heading, vertical rate). dump1090-fa maintains per-aircraft state, combining messages over time to build a complete picture of each tracked aircraft.

**Output protocols.** dump1090-fa exposes decoded data over several interfaces. PlaneCards uses the BaseStation (SBS) feed on TCP port 30003 — a plain-text, comma-separated stream where each line is one decoded field update. A typical SBS message contains ~22 fields; PlaneCards extracts field 4 (ICAO hex address), field 10 (callsign), field 11 (altitude), field 12 (ground speed), field 13 (heading), fields 14-15 (latitude/longitude), and field 17 (squawk). dump1090-fa also serves a JSON API on port 8080 and raw binary on port 30001, but PlaneCards does not use these.

**Performance characteristics.** dump1090-fa decodes messages within milliseconds of reception. A typical location receives 50-500 messages/second depending on traffic density, with reliable detection range of 50-150 nautical miles line-of-sight. On a Pi Zero 2 W, it consumes roughly 15-25% of one CPU core.

---

## System Architecture

### Data Flow

```
RTL-SDR (1090 MHz)
    |
    v
dump1090-fa (decodes Mode S / ADS-B)
    |
    v  TCP port 30003 (SBS protocol)
    |
radio/feed.py --- parses SBS lines in daemon thread
    |
    v
radio/tracker.py --- maintains in-memory dict of AircraftState per hex_id
    |
    v  (on button press)
    |
catch/detector.py --- picks lowest-altitude uncaught aircraft
    |
    v
data/lookup.py --- queries aircraft.db (SQLite, 400k aircraft from OpenSky)
    |              + fleet_sizes.json (hand-curated rarity tiers)
    v
data/collection.py --- saves catch to collection.db, assigns serial number
    |
    v
render/card.py --- composes 264x176 px, 4-shade greyscale PIL image
    |
    v
display/ --- MacPreviewDisplay (PNG) or EPaperDisplay (SPI to Waveshare HAT)
```

### Module Breakdown

**`aircraft_cards/radio/`** handles all ADS-B reception. `feed.py` opens a TCP socket to dump1090's SBS port, parses each comma-separated line, and calls `tracker.update()`. The tracker maintains an `AircraftState` dataclass per ICAO hex address (callsign, altitude, speed, heading, lat/lon, squawk, last-seen timestamp). Aircraft not heard for 60 seconds are pruned as stale.

**`aircraft_cards/catch/`** handles user interaction. `button.py` abstracts input across platforms — keyboard on Mac (keys f/c/n/m) and GPIO on Pi (pins 5/6/13/19 via gpiozero). `detector.py` implements `pick_best()`, which filters the tracker for active aircraft not already caught this session and selects the one at lowest altitude as a proximity proxy.

**`aircraft_cards/data/`** handles enrichment and persistence. `lookup.py` queries aircraft.db (built from OpenSky Network's 400k-entry CSV) on demand over a persistent SQLite connection, and keeps the small fleet_sizes.json in memory. Given a hex address, it returns registration, manufacturer, model, typecode, and operator. It classifies aircraft into categories (MIL/COML/PRIV) using ICAO hex ranges, operator keywords, and callsign patterns, and assigns rarity tiers (COMM/UNCOM/RARE/LEGEND) based on active fleet size. `collection.py` wraps a SQLite database storing every catch with full telemetry, timestamps, and auto-incrementing serial numbers.

**`aircraft_cards/render/`** handles card composition. `card.py` builds front and back card faces as 264x176 pixel PIL images in 4-shade greyscale (black/dark grey/light grey/white). The front shows typecode, rarity dots, serial number, model name, a vector-drawn aircraft silhouette, operator info, and a stats grid (altitude/speed/heading/squawk). The back shows catch details, GPS coordinates, and collection statistics. `nearby.py` renders a scrollable list of up to 6 active aircraft sorted by altitude.

**`aircraft_cards/display/`** abstracts output. On Mac, images are scaled 3x and opened in Preview.app. On Pi, `epaper.py` drives the Waveshare 2.7" V2 HAT over SPI, quantizing 256-level greyscale to 4 levels via NumPy threshold mapping. It alternates between fast 2-color refresh (~1s) and full 4-grey refresh, with a forced full refresh every 10 frames to prevent ghosting.

**`aircraft_cards/app/main.py`** is the event loop. It wires everything together and implements a 4-button state machine: KEY1 flips the current card front/back, KEY2 catches (or browses past catches), KEY3 shows the nearby aircraft list, and KEY4 toggles between catch and browse modes.

### Database Schemas

**aircraft.db** (94 MB, read-only) — built once from OpenSky CSV via `tools/build_aircraft_db.py`. Primary table `aircraft` keyed on `icao24` with columns for registration, manufacturer, model, typecode, operator, owner, engine count, first flight date, and 20+ other fields. Indexed on icao24 and typecode.

**collection.db** (grows per catch) — table `catches` with columns: id, serial, hex_id, typecode, callsign, operator, registration, label, alt, spd, hdg, sqk, lat, lon, caught_at.

**fleet_sizes.json** — ~200 entries mapping typecode to active fleet count and rarity tier (COMM >1000 active, UNCOM 100-1000, RARE 10-100, LEGEND <10).

### Hardware and Deployment

The target platform is a Raspberry Pi Zero 2 W with a Waveshare 2.7" e-paper HAT (SPI), an RTL-SDR USB dongle (micro-USB OTG), and 4 tactile buttons wired to GPIO. A 3D-printable enclosure is provided in `case/planecards_case.scad`.

`setup_pi.sh` bootstraps the Pi: installs system dependencies, enables SPI, installs the Waveshare Python driver, sets up dump1090, and registers a systemd service (`planecards.service`) that auto-starts the application on boot and restarts on failure.

The entire system is offline-first. No network calls are made after the initial data load. The OpenSky aircraft database is a one-time 103 MB CSV import. dump1090-fa reads directly from the SDR hardware. All lookup, classification, rendering, and persistence happen on-device.
