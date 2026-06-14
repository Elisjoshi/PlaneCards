from pathlib import Path

# Project root (two levels up from this file)
ROOT = Path(__file__).resolve().parent.parent.parent

# ── Data assets ──────────────────────────────────────────────────────────────
AIRCRAFT_DB_PATH  = ROOT / "aircraft-database-complete-2025-08.csv"
FLEET_SIZES_PATH  = ROOT / "fleet_sizes.json"
COLLECTION_DB_PATH = ROOT / "collection.db"

# ── Radio ─────────────────────────────────────────────────────────────────────
SBS_HOST = "localhost"
SBS_PORT = 30003

# ── Catch detector ────────────────────────────────────────────────────────────
CATCH_WINDOW_SECS = 10.0   # how far back to look for active aircraft
STALE_AFTER_SECS  = 60.0   # drop aircraft unseen for this long

# ── Platform ──────────────────────────────────────────────────────────────────
# "mac"  → MacPreviewDisplay + KeyboardButton
# "pi"   → EPaperDisplay     + GPIOButton
PLATFORM = "mac"

# Pi-only: GPIO pins for HAT buttons (Option B — jumper wires from HAT to Pi)
# KEY1 → GPIO 5  (HAT physical pin 29) — catch / prev
# KEY2 → GPIO 6  (HAT physical pin 31) — flip / next (long press = browse)
# NOTE: GPIO 17 is used by the Waveshare 2.7" e-paper RST line — do not use it here.
GPIO_BUTTON_PIN      = 5    # KEY1
GPIO_BUTTON2_PIN     = 6    # KEY2
GPIO_BUTTON3_PIN     = 13   # KEY3 — nearby planes list
GPIO_BUTTON4_PIN     = 19   # KEY4 — mode toggle (catch/browse)
GPIO_LONG_PRESS_SECS = 1.0
