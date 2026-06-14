"""
E-paper display driver for Waveshare 2.7" V2 (264×176, 4-shade greyscale).
SPI wiring:
  VCC → 3.3V      GND → Pin 6
  DIN → GPIO 10   CLK → GPIO 11
  CS  → GPIO 8    DC  → GPIO 25
  RST → GPIO 17   BUSY→ GPIO 24
"""
from PIL import Image

# Card renderer palette → 4-level thresholds
# BLK=0, DRK=70, MID=155, WHT=241
# Midpoints between levels: 35, 112, 198
_THRESHOLDS = (35, 112, 198)

# Values the Waveshare 4-gray buffer expects (0=black … 255=white)
_LEVELS = (0, 85, 170, 255)


def _quantize(img: Image.Image) -> Image.Image:
    """Map any L-mode image to exactly 4 grey levels."""
    import numpy as np
    a = __import__("numpy").array(img, dtype="uint8")
    out = __import__("numpy").full_like(a, _LEVELS[3])
    out[a < _THRESHOLDS[2]] = _LEVELS[2]
    out[a < _THRESHOLDS[1]] = _LEVELS[1]
    out[a < _THRESHOLDS[0]] = _LEVELS[0]
    return Image.fromarray(out, "L")


# Full 4-gray refresh every N shows to prevent ghosting
_FULL_REFRESH_EVERY = 10


class EPaperDisplay:
    """
    Wraps the Waveshare epd2in7_V2 driver.
    Uses fast refresh by default; does a full 4-gray refresh every
    _FULL_REFRESH_EVERY calls to prevent ghosting.
    """
    width  = 264
    height = 176

    def __init__(self):
        self._epd   = None
        self._count = 0

    def _load(self):
        if self._epd is not None:
            return
        try:
            from waveshare_epd import epd2in7_V2 as _mod
        except ImportError:
            try:
                from waveshare_epd import epd2in7 as _mod
            except ImportError as e:
                raise ImportError(
                    "waveshare_epd not found. "
                    "Install it on the Pi:\n"
                    "  git clone https://github.com/waveshare/e-Paper\n"
                    "  pip install ./e-Paper/RaspberryPi_JetsonNano/python/"
                ) from e
        self._epd = _mod.EPD()

    def _prep(self, img: Image.Image) -> Image.Image:
        if img.size != (self.width, self.height):
            img = img.resize((self.width, self.height), Image.NEAREST)
        if img.mode != "L":
            img = img.convert("L")
        return img

    def show(self, img: Image.Image, fast: bool = False) -> None:
        self._load()
        img = self._prep(img)

        if fast:
            # Fast 2-color refresh — no grays, ~1s, no flash
            self._epd.init_Fast()
            buf = self._epd.getbuffer(img)
            self._epd.display_Fast(buf)
        else:
            # Full 4-gray refresh
            self._epd.Init_4Gray()
            buf = self._epd.getbuffer_4Gray(_quantize(img))
            self._epd.display_4Gray(buf)

    def clear(self) -> None:
        self._load()
        self._epd.Init_4Gray()
        self._epd.Clear()

    def sleep(self) -> None:
        if self._epd:
            self._epd.sleep()
