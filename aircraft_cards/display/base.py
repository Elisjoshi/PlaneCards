from typing import Protocol
from PIL import Image


class Display(Protocol):
    width: int   # 264
    height: int  # 176

    def show(self, img: Image.Image) -> None:
        """Render a PIL Image to the display."""
        ...

    def clear(self) -> None:
        """Blank the display."""
        ...
