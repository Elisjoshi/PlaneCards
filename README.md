# PlaneCards

A handheld ADS-B aircraft "trading card" collector. It listens to 1090 MHz
Mode S broadcasts from aircraft overhead, lets the user "catch" a plane with a
button press, and renders a unique trading card on a 2.7" e-ink display. After a
one-time data load it runs fully offline on a Raspberry Pi Zero 2 W.

See [ARCHITECTURE.md](ARCHITECTURE.md) for a detailed description of the radio
pipeline, modules, and data model.

## How it works

1. An RTL-SDR dongle receives 1090 MHz Mode S / ADS-B signals.
2. `dump1090-fa` decodes them and exposes a live SBS text feed on TCP port 30003.
3. The app tracks aircraft in memory. A button press "catches" the lowest-altitude
   aircraft, enriches it from a local aircraft database, assigns a serial number,
   and renders a card to the display.
4. Every catch is saved to a local SQLite collection.

## Hardware

- Raspberry Pi Zero 2 W
- Waveshare 2.7" e-paper HAT (264x176, 4-shade greyscale, SPI)
- RTL-SDR USB dongle + 1090 MHz antenna
- 4 tactile buttons on GPIO 5 / 6 / 13 / 19
- 3D-printable enclosure in `case/planecards_case.scad`

## Setup

### Get the aircraft database (one time)

The aircraft registry is too large to commit, so it is not in this repo. You
build it locally from the free OpenSky Network aircraft database.

1. Download the aircraft database CSV from OpenSky:
   <https://opensky-network.org/datasets/metadata/> — grab the latest
   `aircraft-database-complete-YYYY-MM.csv` (~100 MB). A free account is
   required to download.
2. Place it in the repo root. The build script expects the filename
   `aircraft-database-complete-2025-08.csv`; if you download a newer month,
   either rename it to match or update `CSV_PATH` in
   `tools/build_aircraft_db.py`.
3. Build the SQLite database (writes `aircraft.db`, ~94 MB):

   ```sh
   python3 tools/build_aircraft_db.py
   ```

Both the source CSV and the generated `aircraft.db` are gitignored. The small
`fleet_sizes.json` (rarity tiers) is committed and needs no setup.

### Get dump1090

dump1090-fa is the radio decoder. It is an external dependency and is **not**
vendored in this repo — install it from upstream:

- **Mac:** `brew install dump1090-fa librtlsdr`
- **Raspberry Pi:** installed automatically by `setup_pi.sh` (via `apt`).
- **From source:** <https://github.com/flightaware/dump1090>

The app only needs dump1090's SBS text feed on TCP port 30003; it does not use
the JSON or web interfaces.

### Run on Mac (development)

```sh
brew install dump1090-fa librtlsdr
dump1090 --interactive --net          # exposes SBS feed on port 30003
python3 main.py                        # cards open in Preview.app
```

Keyboard controls: `f` flip, `c` catch / next, `n` nearby list, `m` toggle
catch/browse mode.

### Run on Raspberry Pi (deployment)

```sh
bash setup_pi.sh                       # installs deps, enables SPI, registers service
sudo reboot
sudo systemctl start planecards
```

`setup_pi.sh` sets `PLATFORM = "pi"` in `aircraft_cards/app/config.py`, installs
the Waveshare e-paper driver, and registers `planecards.service` to auto-start on
boot. Button controls map to the four GPIO buttons.

## Repository layout

```
aircraft_cards/
  radio/      SBS feed listener and in-memory aircraft tracker
  catch/      button input (keyboard / GPIO) and catch detector
  data/       SQLite aircraft lookup, rarity classification, collection store
  render/     card and nearby-list composition (Pillow)
  display/    Mac Preview and Waveshare e-paper backends
  app/         event loop, button wiring, config
tools/
  build_aircraft_db.py    OpenSky CSV -> aircraft.db
case/
  planecards_case.scad    3D-printable enclosure
```

## Data files

- `aircraft.db` — read-only aircraft registry (built from the OpenSky CSV).
- `fleet_sizes.json` — typecode -> active fleet size and rarity tier.
- `collection.db` — catches, created and appended at runtime.
