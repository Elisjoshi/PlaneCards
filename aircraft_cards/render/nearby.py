"""
Nearby planes list renderer — 264×176 e-ink card showing aircraft in tracker.
"""
from datetime import datetime
from PIL import Image, ImageDraw

from .card import BLK, DRK, MID, WHT, W, H, fM7, fM8, fM9, fMB9, fMB11, fSB11, _tw


def compose_nearby(aircraft: list[dict]) -> Image.Image:
    """
    Render a nearby planes list card.

    aircraft: list of dicts with keys:
        hex_id, callsign, typecode, alt, spd, label
    Sorted by altitude (lowest first — closest proxy).
    Max 6 shown.
    """
    img  = Image.new("L", (W, H), WHT)
    draw = ImageDraw.Draw(img)

    # ── Header ────────────────────────────────────────────────────────────────
    draw.rectangle([0, 0, W, 22], fill=BLK)
    draw.text((8, 5), "NEARBY", font=fMB11, fill=WHT)
    count_str = f"{len(aircraft)} in range"
    draw.text((W - _tw(draw, count_str, fM8) - 8, 7), count_str, font=fM8, fill=MID)

    # ── Column headers ────────────────────────────────────────────────────────
    draw.rectangle([0, 22, W, 34], fill=MID)
    draw.text((8,   24), "CALLSIGN",  font=fM7, fill=DRK)
    draw.text((100, 24), "TYPE",      font=fM7, fill=DRK)
    draw.text((160, 24), "ALT",       font=fM7, fill=DRK)
    draw.text((210, 24), "LABEL",     font=fM7, fill=DRK)

    # ── Aircraft rows ─────────────────────────────────────────────────────────
    shown = aircraft[:6]
    for i, ac in enumerate(shown):
        y = 38 + i * 22
        # Alternate row shading
        if i % 2 == 1:
            draw.rectangle([0, y - 2, W, y + 18], fill=245)

        cs  = (ac.get("callsign") or ac.get("hex_id", "?"))[:9]
        tc  = (ac.get("typecode") or "?")[:4]
        alt = ac.get("alt")
        alt_str = f"{alt:,}" if alt else "?"
        lbl = ac.get("label", "")[:9]

        draw.text((8,   y), cs,      font=fMB9, fill=BLK)
        draw.text((100, y), tc,      font=fM9,  fill=DRK)
        draw.text((160, y), alt_str, font=fM9,  fill=DRK)
        draw.text((210, y), lbl,     font=fM7,  fill=MID)

    # Empty state
    if not shown:
        draw.text((W//2 - 40, 80), "NO AIRCRAFT", font=fMB11, fill=MID)
        draw.text((W//2 - 50, 100), "in range", font=fM9, fill=DRK)

    # ── Footer ────────────────────────────────────────────────────────────────
    draw.rectangle([0, 152, W, H], fill=BLK)
    ts = datetime.now().strftime("%H:%M:%S")
    draw.text((8, 156),  "PRESS AGAIN TO REFRESH", font=fM7, fill=DRK)
    draw.text((W - _tw(draw, ts, fM8) - 8, 156), ts, font=fM8, fill=MID)

    return img
