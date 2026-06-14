import subprocess
import tempfile
from PIL import Image


class MacPreviewDisplay:
    """Mac development display: saves a PNG and opens it in Preview."""

    width = 264
    height = 176

    def show(self, img: Image.Image, fast: bool = False) -> None:
        img = img.resize((264 * 3, 176 * 3), Image.NEAREST)
        tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
        img.save(tmp.name)
        subprocess.run(["open", tmp.name])

    def clear(self) -> None:
        pass  # nothing to blank on Mac
