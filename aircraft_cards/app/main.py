"""
PlaneCards main — 4-button event loop.

KEY1: flip front↔back (any mode)
KEY2: catch (catch mode) / next card (browse mode)
KEY3: nearby planes list / refresh
KEY4: toggle catch ↔ browse mode
"""
from . import config
from ..radio import feed
from ..radio.tracker import active as tracker_active, AircraftState
from ..catch.button import KeyboardButton, GPIOButton
from ..catch.detector import pick_best
from ..render.card import compose_front, compose_back
from ..render.nearby import compose_nearby
from ..data import lookup
from ..data import collection


def _make_display():
    if config.PLATFORM == "mac":
        from ..display.mac_preview import MacPreviewDisplay
        return MacPreviewDisplay()
    else:
        from ..display.epaper import EPaperDisplay
        return EPaperDisplay()


def _make_button():
    if config.PLATFORM == "mac":
        return KeyboardButton()
    else:
        return GPIOButton(
            pin1=config.GPIO_BUTTON_PIN,
            pin2=config.GPIO_BUTTON2_PIN,
            pin3=config.GPIO_BUTTON3_PIN,
            pin4=config.GPIO_BUTTON4_PIN,
        )


def run():
    lookup.load(
        path=str(config.AIRCRAFT_DB_PATH),
        fleet_path=str(config.FLEET_SIZES_PATH),
    )
    collection.init(config.COLLECTION_DB_PATH)
    feed.start(host=config.SBS_HOST, port=config.SBS_PORT)

    display = _make_display()
    button  = _make_button()

    # ── State ─────────────────────────────────────────────────────────────────
    caught_set: set[str] = set()
    mode = ["catch"]   # "catch" or "browse"

    _last: dict = {}   # last rendered card context
    _browse = {"cards": [], "idx": 0, "face": "front"}

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _show_front(ctx):
        display.show(compose_front(
            hex_id=ctx["hex_id"], state=ctx["state"], db_info=ctx["db_info"],
            serial=ctx["serial"], seen_count=ctx["seen_count"], label=ctx["label"],
        ))

    def _show_back(ctx):
        display.show(compose_back(
            hex_id=ctx["hex_id"], state=ctx["state"], db_info=ctx["db_info"],
            serial=ctx["serial"], seen_count=ctx["seen_count"], label=ctx["label"],
            type_count=ctx.get("type_count", 1),
            total_caught=collection.total_count(),
            caught_at=ctx.get("caught_at"),
        ))

    def _current_ctx():
        if mode[0] == "browse" and _browse["cards"]:
            return _row_to_ctx(_browse["cards"][_browse["idx"]])
        return _last if _last else None

    def _row_to_ctx(row) -> dict:
        state = AircraftState(
            hex_id=row["hex_id"], callsign=row["callsign"],
            alt=row["alt"], spd=row["spd"], hdg=row["hdg"],
            sqk=row["sqk"], lat=row["lat"], lon=row["lon"],
        )
        db_info = lookup.get(row["hex_id"]) or {
            "typecode": row["typecode"], "model": row["typecode"],
            "manufacturerName": "", "operator": row["operator"] or "",
            "registration": row["registration"] or "?",
        }
        return {
            "hex_id": row["hex_id"], "state": state, "db_info": db_info,
            "serial": row["serial"], "seen_count": row["id"],
            "label": row["label"],
            "type_count": collection.count_typecode(row["typecode"] or ""),
            "caught_at": row["caught_at"], "face": "front",
        }

    # ── KEY1 — flip ───────────────────────────────────────────────────────────
    def on_key1():
        ctx = _current_ctx()
        if not ctx:
            print("Nothing to flip.")
            return
        if mode[0] == "browse":
            face = _browse.get("face", "front")
            if face == "front":
                _browse["face"] = "back"
                _show_back(ctx)
            else:
                _browse["face"] = "front"
                _show_front(ctx)
        else:
            face = _last.get("face", "front")
            if face == "front":
                _last["face"] = "back"
                _show_back(_last)
            else:
                _last["face"] = "front"
                _show_front(_last)

    # ── KEY2 — catch / next ───────────────────────────────────────────────────
    def on_key2():
        if mode[0] == "browse":
            cards = _browse["cards"]
            if not cards:
                return
            _browse["idx"] = (_browse["idx"] + 1) % len(cards)
            _browse["face"] = "front"
            _show_front(_row_to_ctx(cards[_browse["idx"]]))
            print(f"[browse] {_browse['idx']+1}/{len(cards)}")
            return

        # Catch mode
        result = pick_best(caught_set, window=config.CATCH_WINDOW_SECS)
        if result is None:
            print("No planes in range.")
            return

        hex_id, state = result
        caught_set.add(hex_id)

        db_info    = lookup.get(hex_id) or {}
        typecode   = db_info.get("typecode") or "UNKNOWN"
        callsign   = state.callsign
        operator   = db_info.get("operator", "")
        reg        = db_info.get("registration", "")
        label      = lookup.get_label(typecode, hex_id, callsign=callsign)
        serial     = collection.next_serial()
        type_count = collection.count_typecode(typecode) + 1

        collection.save(
            serial=serial, hex_id=hex_id, typecode=typecode,
            callsign=callsign, operator=operator, registration=reg,
            label=label, alt=state.alt, spd=state.spd, hdg=state.hdg,
            sqk=state.sqk, lat=state.lat, lon=state.lon,
        )

        print(f"CAUGHT {typecode} ({label}) alt={state.alt} cs={callsign} #{serial:04d}")

        ctx = {
            "hex_id": hex_id, "state": state, "db_info": db_info,
            "serial": serial, "seen_count": type_count,
            "label": label, "type_count": type_count,
            "caught_at": None, "face": "front",
        }
        _last.update(ctx)
        _show_front(ctx)

    # ── KEY3 — nearby list ────────────────────────────────────────────────────
    def on_key3():
        now_active = tracker_active(window=config.STALE_AFTER_SECS)
        aircraft = []
        for hex_id, state in sorted(
            now_active.items(), key=lambda x: x[1].alt or 99999
        ):
            db_info  = lookup.get(hex_id) or {}
            typecode = db_info.get("typecode") or "?"
            label    = lookup.get_label(typecode, hex_id, callsign=state.callsign)
            aircraft.append({
                "hex_id":   hex_id,
                "callsign": state.callsign,
                "typecode": typecode,
                "alt":      state.alt,
                "spd":      state.spd,
                "label":    label,
            })
        display.show(compose_nearby(aircraft), fast=True)
        print(f"[nearby] {len(aircraft)} aircraft shown")

    # ── KEY4 — mode toggle ────────────────────────────────────────────────────
    def on_key4():
        if mode[0] == "catch":
            cards = collection.all_catches()
            if not cards:
                print("[browse] collection empty")
                return
            mode[0] = "browse"
            _browse["cards"] = cards
            _browse["idx"]   = 0
            _browse["face"]  = "front"
            _show_front(_row_to_ctx(cards[0]))
            print(f"[mode] browse — {len(cards)} cards")
        else:
            mode[0] = "catch"
            if _last:
                _show_front(_last)
            print("[mode] catch")

    button.on_key1(on_key1)
    button.on_key2(on_key2)
    button.on_key3(on_key3)
    button.on_key4(on_key4)
    button.run()


if __name__ == "__main__":
    run()
