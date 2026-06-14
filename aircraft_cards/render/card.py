"""
Card renderer — returns a 264×176 greyscale PIL Image.
No display or file I/O here; the Display implementation handles that.
"""

from datetime import datetime
from PIL import Image, ImageDraw, ImageFont

from ..radio.tracker import AircraftState

# Shade palette (L-mode, 0=black … 255=white)
BLK = 0
DRK = 70
MID = 155
WHT = 241

W, H = 264, 176


# ── Font loading ──────────────────────────────────────────────────────────────

MONO  = "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf"
MONOB = "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"
SANSB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

MAC_MONO  = "/System/Library/Fonts/Supplemental/Courier New.ttf"
MAC_MONOB = "/System/Library/Fonts/Supplemental/Courier New Bold.ttf"
MAC_SANSB = "/System/Library/Fonts/Helvetica.ttc"


def _try_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except (OSError, IOError):
        return ImageFont.load_default()


def _load_font(linux_path, mac_path, size):
    for path in [linux_path, mac_path]:
        try:
            return ImageFont.truetype(path, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default()


fM7  = _load_font(MONO,  MAC_MONO,  7)
fM8  = _load_font(MONO,  MAC_MONO,  8)
fM9  = _load_font(MONO,  MAC_MONO,  9)
fMB9 = _load_font(MONOB, MAC_MONOB, 9)
fMB11= _load_font(MONOB, MAC_MONOB, 11)
fSB11= _load_font(SANSB, MAC_SANSB, 11)


def _tw(draw, txt, font):
    bb = draw.textbbox((0, 0), txt, font=font)
    return bb[2] - bb[0]


# ── Silhouettes ───────────────────────────────────────────────────────────────
# Orientation: nose = LEFT (−x), tail = RIGHT (+x)
# All coordinates at native 1× scale (mockup coordinates divided by 3).

def sil_b738(draw, cx, cy):
    """Boeing 737-800. Swept wings, twin CFM56 pods."""
    # Fuselage
    draw.ellipse([cx-50, cy-5, cx+52, cy+5], fill=BLK)
    # Nose point
    draw.polygon([(cx-50, cy-2), (cx-57, cy), (cx-50, cy+2)], fill=BLK)

    # Left wing
    draw.polygon([
        (cx-10, cy-5),
        (cx+5,  cy-34),
        (cx+22, cy-34),
        (cx+10, cy-5),
    ], fill=BLK)
    # Right wing
    draw.polygon([
        (cx-10, cy+5),
        (cx+5,  cy+34),
        (cx+22, cy+34),
        (cx+10, cy+5),
    ], fill=BLK)

    # Engine pods
    draw.rounded_rectangle([cx-5, cy-27, cx+13, cy-20], radius=3, fill=BLK)
    draw.rounded_rectangle([cx-5, cy+20, cx+13, cy+27], radius=3, fill=BLK)

    # H-stabiliser
    draw.polygon([
        (cx+36, cy-3), (cx+50, cy-3),
        (cx+52, cy-16), (cx+40, cy-16),
    ], fill=BLK)
    draw.polygon([
        (cx+36, cy+3), (cx+50, cy+3),
        (cx+52, cy+16), (cx+40, cy+16),
    ], fill=BLK)


def sil_c172(draw, cx, cy):
    """Cessna 172. Straight high-wing, piston engine + prop disc."""
    # Fuselage
    draw.rounded_rectangle([cx-30, cy-4, cx+32, cy+4], radius=4, fill=BLK)
    # Nose
    draw.polygon([(cx-30, cy-2), (cx-36, cy), (cx-30, cy+2)], fill=BLK)

    # Left wing
    draw.polygon([
        (cx-4, cy-4),
        (cx-4, cy-40),
        (cx+8, cy-40),
        (cx+8, cy-4),
    ], fill=BLK)
    # Right wing
    draw.polygon([
        (cx-4, cy+4),
        (cx-4, cy+40),
        (cx+8, cy+40),
        (cx+8, cy+4),
    ], fill=BLK)

    # H-stabiliser
    draw.polygon([
        (cx+20, cy-3), (cx+20, cy-17),
        (cx+32, cy-17), (cx+32, cy-3),
    ], fill=BLK)
    draw.polygon([
        (cx+20, cy+3), (cx+20, cy+17),
        (cx+32, cy+17), (cx+32, cy+3),
    ], fill=BLK)

    # Prop disc
    draw.ellipse([cx-38, cy-9, cx-29, cy+9], fill=MID, outline=BLK, width=1)


def sil_f35b(draw, cx, cy):
    """F-35B. Blended-delta stealth body."""
    draw.polygon([
        (cx-22, cy),
        (cx-14, cy-5),
        (cx-38, cy-28),
        (cx-28, cy-32),
        (cx+10, cy-20),
        (cx+24, cy-8),
        (cx+36, cy-3),
        (cx+38, cy),
        (cx+36, cy+3),
        (cx+24, cy+8),
        (cx+10, cy+20),
        (cx-28, cy+32),
        (cx-38, cy+28),
        (cx-14, cy+5),
    ], fill=BLK)
    # Engine nozzle
    draw.ellipse([cx+32, cy-5, cx+42, cy+5], fill=DRK)
    # DSI bump / intake
    draw.ellipse([cx-8, cy-4, cx+6, cy+4], fill=DRK)
    # Canopy
    draw.ellipse([cx-18, cy-3, cx-6, cy+3], fill=DRK)


def sil_generic(draw, cx, cy):
    """Generic aircraft silhouette — simple fuselage + straight wings."""
    # Fuselage
    draw.ellipse([cx-35, cy-4, cx+35, cy+4], fill=BLK)
    # Wings (straight, mid-fuselage)
    draw.rectangle([cx-10, cy-30, cx+10, cy-4], fill=BLK)
    draw.rectangle([cx-10, cy+4,  cx+10, cy+30], fill=BLK)
    # H-stabiliser
    draw.rectangle([cx+20, cy-14, cx+32, cy-4], fill=BLK)
    draw.rectangle([cx+20, cy+4,  cx+32, cy+14], fill=BLK)


_SIL_MAP = {
    "B738": sil_b738,
    "C172": sil_c172,
    "F35B": sil_f35b,
}


# ── compose_front ─────────────────────────────────────────────────────────────

def compose_front(
    hex_id: str,
    state: AircraftState,
    db_info: dict,
    serial: int | None,
    seen_count: int,
    label: str = "PRIV-COMM",
) -> Image.Image:
    """
    Compose the card front face and return a 264×176 L-mode PIL Image.

    Parameters
    ----------
    hex_id      ICAO 24-bit hex address
    state       Live AircraftState from the tracker
    db_info     Row dict from lookup.get() (may be empty)
    serial      Catch serial number (None if repeat catch of same type)
    seen_count  How many times this type has been caught this session
    label       Combined rarity+category label e.g. 'COML-COMM'
    """
    img  = Image.new("L", (W, H), WHT)
    draw = ImageDraw.Draw(img)

    typecode = db_info.get("typecode", "?")
    model    = db_info.get("model", "UNKNOWN")
    mfr      = db_info.get("manufacturerName", "")
    operator = db_info.get("operator", "")
    reg      = db_info.get("registration", "?")
    callsign = state.callsign or "?"

    # ── Header band (y=0..22) ────────────────────────────────────────────────
    draw.rectangle([0, 0, W, 22], fill=BLK)
    draw.text((8, 5), typecode, font=fMB11, fill=WHT)

    # Rarity dots
    tier_dots = {"COMM": 1, "UNCOM": 2, "RARE": 3, "LEGEND": 4}
    tier   = label.split("-")[1] if "-" in label else "COMM"
    filled = tier_dots.get(tier, 1)
    DR = 3; GAP = 8
    dx0 = W // 2 - 2 * GAP
    for i in range(4):
        x = dx0 + i * GAP
        draw.ellipse([x, 6, x + DR * 2, 6 + DR * 2], fill=(WHT if i < filled else DRK))
    draw.text((dx0, 14), label, font=fM7, fill=MID)

    # Serial
    ser = f"#{serial:04d}" if serial is not None else f"x{seen_count}"
    draw.text((W - _tw(draw, ser, fMB9) - 8, 6), ser, font=fMB9, fill=WHT)

    # ── Title band (y=22..36) ────────────────────────────────────────────────
    draw.rectangle([0, 22, W, 36], fill=MID)
    draw.text((6, 23), model[:30], font=fSB11, fill=BLK)
    draw.text((W - _tw(draw, mfr[:20], fM7) - 6, 26), mfr[:20], font=fM7, fill=DRK)

    # ── Silhouette zone (x=0..130, y=36..126) ───────────────────────────────
    sil_fn = _SIL_MAP.get(typecode, sil_generic)
    sil_fn(draw, 65, 81)

    # ── Divider ──────────────────────────────────────────────────────────────
    draw.line([130, 42, 130, 120], fill=MID, width=1)

    # ── Operator block (x=138, starting y=42) ───────────────────────────────
    OX = 138; OY = 42
    draw.text((OX, OY),      operator[:16], font=fSB11, fill=BLK)
    draw.text((OX, OY + 14), reg,            font=fM9,   fill=DRK)
    draw.text((OX, OY + 25), callsign,       font=fM9,   fill=DRK)

    rssi = getattr(state, "rssi", None)
    if rssi is not None:
        rssi_str = f"RSSI {rssi:+.1f}dB"
    else:
        rssi_str = "RSSI n/a"
    draw.text((OX, OY + 40), rssi_str, font=fM8, fill=MID)

    first_flight = db_info.get("firstFlightDate", "unknown")[:10]
    draw.text((OX, OY + 54), first_flight, font=fM8, fill=MID)

    # ── Stats band (y=126..152) ──────────────────────────────────────────────
    draw.rectangle([0, 126, W, 152], fill=MID)

    alt_val = f"{state.alt:,}ft" if state.alt is not None else "?"
    spd_val = f"{state.spd}kt"   if state.spd is not None else "?"
    hdg_val = f"{state.hdg:03d}°" if state.hdg is not None else "??°"
    sqk_val = state.sqk or "????"

    stats = [("ALT", alt_val), ("SPD", spd_val), ("HDG", hdg_val), ("SQK", sqk_val)]
    cw = W // 4
    for i, (lbl, val) in enumerate(stats):
        x = i * cw + 4
        draw.text((x, 126 + 2),  lbl, font=fM7,  fill=DRK)
        draw.text((x, 126 + 11), val, font=fMB9, fill=BLK)
        if i:
            draw.line([i * cw, 129, i * cw, 149], fill=DRK, width=1)

    # ── Footer band (y=152..176) ─────────────────────────────────────────────
    draw.rectangle([0, 152, W, H], fill=BLK)
    caught_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    draw.text((6, 156), caught_at,         font=fM8, fill=MID)
    draw.text((W - _tw(draw, hex_id.upper(), fM8) - 6, 156),
              hex_id.upper(), font=fM8, fill=DRK)

    return img


def compose_back(
    hex_id: str,
    state,           # AircraftState or sqlite3.Row — both support attribute access
    db_info: dict,
    serial: int | None,
    seen_count: int,
    label: str = "PRIV-COMM",
    type_count: int = 1,
    total_caught: int = 1,
    caught_at: str | None = None,
) -> Image.Image:
    """
    Compose the card back face and return a 264×176 L-mode PIL Image.

    type_count    how many of this typecode are in the collection
    total_caught  total cards in the entire collection
    caught_at     ISO datetime string of the catch (or None → use now)
    """
    img  = Image.new("L", (W, H), WHT)
    draw = ImageDraw.Draw(img)

    typecode = db_info.get("typecode", "?") if isinstance(db_info, dict) else "?"
    operator = db_info.get("operator", "")  if isinstance(db_info, dict) else ""
    reg      = db_info.get("registration", "?") if isinstance(db_info, dict) else "?"

    # ── Header (same as front) ────────────────────────────────────────────────
    draw.rectangle([0, 0, W, 22], fill=BLK)
    draw.text((8, 5), typecode, font=fMB11, fill=WHT)

    tier_dots = {"COMM": 1, "UNCOM": 2, "RARE": 3, "LEGEND": 4}
    tier   = label.split("-")[1] if "-" in label else "COMM"
    filled = tier_dots.get(tier, 1)
    DR = 3; GAP = 8
    dx0 = W // 2 - 2 * GAP
    for i in range(4):
        x = dx0 + i * GAP
        draw.ellipse([x, 6, x + DR * 2, 6 + DR * 2], fill=(WHT if i < filled else DRK))
    draw.text((dx0, 14), label, font=fM7, fill=MID)

    ser = f"#{serial:04d}" if serial is not None else f"x{seen_count}"
    draw.text((W - _tw(draw, ser, fMB9) - 8, 6), ser, font=fMB9, fill=WHT)

    # ── Title band ────────────────────────────────────────────────────────────
    draw.rectangle([0, 22, W, 36], fill=MID)
    draw.text((6, 23), "CATCH RECORD", font=fSB11, fill=BLK)

    # ── Main content area (y=40..122) ─────────────────────────────────────────
    # Left col: flight data at catch time
    LX = 12; RX = 140; Y0 = 42

    def row(label_txt, val_txt, y, label_font=fM7, val_font=fMB9):
        draw.text((LX, y),  label_txt, font=label_font, fill=DRK)
        draw.text((LX, y + 9), val_txt, font=val_font, fill=BLK)

    # Caught at
    ts = caught_at[:16] if caught_at else datetime.now().strftime("%Y-%m-%d %H:%M")
    draw.text((LX, Y0), "CAUGHT", font=fM7, fill=DRK)
    draw.text((LX, Y0 + 9), ts, font=fMB9, fill=BLK)

    # Operator / registration / callsign
    draw.text((LX, Y0 + 26), "OPERATOR", font=fM7, fill=DRK)
    draw.text((LX, Y0 + 35), (operator or "?")[:20], font=fM9, fill=BLK)

    draw.text((LX, Y0 + 50), "REG", font=fM7, fill=DRK)
    cs = getattr(state, "callsign", None) or "?"
    draw.text((LX, Y0 + 59), f"{reg}  {cs}", font=fM9, fill=BLK)

    # Vertical divider
    draw.line([130, 40, 130, 122], fill=MID, width=1)

    # Right col: flight parameters at catch
    alt = getattr(state, "alt", None)
    spd = getattr(state, "spd", None)
    hdg = getattr(state, "hdg", None)
    lat = getattr(state, "lat", None)
    lon = getattr(state, "lon", None)

    draw.text((RX, Y0),      "ALT", font=fM7, fill=DRK)
    draw.text((RX, Y0 + 9),  f"{alt:,}ft" if alt else "?", font=fMB9, fill=BLK)

    draw.text((RX, Y0 + 26), "SPD / HDG", font=fM7, fill=DRK)
    spd_s = f"{spd}kt" if spd else "?"
    hdg_s = f"{hdg:03d}°" if hdg else "?"
    draw.text((RX, Y0 + 35), f"{spd_s}  {hdg_s}", font=fM9, fill=BLK)

    if lat and lon:
        draw.text((RX, Y0 + 50), "POSITION", font=fM7, fill=DRK)
        draw.text((RX, Y0 + 59), f"{lat:.3f}", font=fM9, fill=BLK)
        draw.text((RX, Y0 + 68), f"{lon:.3f}", font=fM9, fill=BLK)
    else:
        draw.text((RX, Y0 + 50), "POSITION", font=fM7, fill=DRK)
        draw.text((RX, Y0 + 59), "GPS: n/a", font=fM9, fill=MID)

    # ── Stats band (y=126..152) ───────────────────────────────────────────────
    draw.rectangle([0, 126, W, 152], fill=MID)
    stats = [
        ("THIS TYPE", str(type_count)),
        ("TOTAL",     str(total_caught)),
        ("HEX",       hex_id.upper()[:8]),
    ]
    sw = W // 3
    for i, (lbl, val) in enumerate(stats):
        x = i * sw + 4
        draw.text((x, 128), lbl, font=fM7, fill=DRK)
        draw.text((x, 137), val, font=fMB9, fill=BLK)
        if i:
            draw.line([i * sw, 129, i * sw, 149], fill=DRK, width=1)

    # ── Footer ────────────────────────────────────────────────────────────────
    draw.rectangle([0, 152, W, H], fill=BLK)
    draw.text((6, 156), "PlaneCards", font=fM8, fill=DRK)
    draw.text((W - _tw(draw, label, fM8) - 6, 156), label, font=fM8, fill=MID)

    return img
