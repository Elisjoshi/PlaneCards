"""
V1 catch detector: picks the best uncaught aircraft on a button press.
Strategy: lowest altitude among aircraft heard in the last `window` seconds
(altitude is a reasonable proximity proxy on Mac where RSSI isn't available).
Phase 8 will replace this with a closest-by-GPS strategy.
"""

from ..radio.tracker import AircraftState, active


def pick_best(
    caught_set: set[str],
    window: float = 10.0,
) -> tuple[str, AircraftState] | None:
    """
    Return (hex_id, AircraftState) for the best uncaught aircraft,
    or None if nothing is in range.
    """
    candidates = {
        h: p for h, p in active(window).items()
        if h not in caught_set
    }
    if not candidates:
        return None
    return min(candidates.items(), key=lambda x: x[1].alt or 99_999)
