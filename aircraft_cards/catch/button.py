"""
Button abstractions for PlaneCards — 4-button model.

KEY1 — flip card front↔back (always)
KEY2 — catch plane / next card (context-dependent)
KEY3 — nearby planes list / refresh
KEY4 — toggle catch/browse mode

Mac keyboard: f=KEY1  c/Enter=KEY2  n=KEY3  m=KEY4
"""
import signal
from typing import Callable, Protocol


class Button(Protocol):
    def on_key1(self, cb: Callable[[], None]) -> None: ...
    def on_key2(self, cb: Callable[[], None]) -> None: ...
    def on_key3(self, cb: Callable[[], None]) -> None: ...
    def on_key4(self, cb: Callable[[], None]) -> None: ...
    def run(self) -> None: ...


class KeyboardButton:
    def __init__(self):
        self._k1 = self._k2 = self._k3 = self._k4 = None

    def on_key1(self, cb): self._k1 = cb
    def on_key2(self, cb): self._k2 = cb
    def on_key3(self, cb): self._k3 = cb
    def on_key4(self, cb): self._k4 = cb

    def run(self):
        print("f=flip  c=catch/next  n=nearby  m=mode  Ctrl+C=quit")
        while True:
            try:
                line = input().strip().lower()
                if line == "f":
                    if self._k1: self._k1()
                elif line == "n":
                    if self._k3: self._k3()
                elif line == "m":
                    if self._k4: self._k4()
                else:  # c, Enter, anything else
                    if self._k2: self._k2()
            except (KeyboardInterrupt, EOFError):
                break


class GPIOButton:
    def __init__(self, pin1=5, pin2=6, pin3=13, pin4=19, bounce_time=0.05):
        try:
            from gpiozero import Button as _B
        except ImportError as e:
            raise ImportError("gpiozero not installed") from e

        self._k1 = self._k2 = self._k3 = self._k4 = None

        kw = dict(pull_up=True, bounce_time=bounce_time)
        self._btn1 = _B(pin1, **kw)
        self._btn2 = _B(pin2, **kw)
        self._btn3 = _B(pin3, **kw)
        self._btn4 = _B(pin4, **kw)

        self._btn1.when_released = lambda: self._k1() if self._k1 else None
        self._btn2.when_released = lambda: self._k2() if self._k2 else None
        self._btn3.when_released = lambda: self._k3() if self._k3 else None
        self._btn4.when_released = lambda: self._k4() if self._k4 else None

    def on_key1(self, cb): self._k1 = cb
    def on_key2(self, cb): self._k2 = cb
    def on_key3(self, cb): self._k3 = cb
    def on_key4(self, cb): self._k4 = cb

    def run(self):
        signal.pause()
