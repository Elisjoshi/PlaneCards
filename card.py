from PIL import Image, ImageDraw, ImageFont
import subprocess
import tempfile
from datetime import datetime

font = ImageFont.load_default()

def show_card(hex_id, data, info, serial, seen_count):
    img = Image.new("L", (264, 176), color=255)
    draw = ImageDraw.Draw(img)

    model = info.get("model", "UNKNOWN")
    manufacturer = info.get("manufacturerName", "?")
    typecode = info.get("typecode", "?")
    engines = info.get("engines", "?")
    ac_class = info.get("icaoAircraftClass", "?")
    reg = info.get("registration", "?")
    callsign = data.get("callsign", "?")
    alt = data.get("alt", "?")
    caught_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    # header
    draw.rectangle([0, 0, 264, 22], fill=0)
    draw.text((8, 6), model[:28], font=font, fill=255)

    # silhouette box
    draw.rectangle([8, 30, 108, 108], outline=60, width=1)
    draw.text((40, 65), typecode, font=font, fill=120)

    # main stats right side
    draw.text((118, 30), f"MFR:  {manufacturer[:12]}", font=font, fill=0)
    draw.text((118, 44), f"ENG:  {engines[:12]}", font=font, fill=0)
    draw.text((118, 58), f"CLS:  {ac_class}", font=font, fill=0)
    draw.text((118, 72), f"ALT:  {alt}ft", font=font, fill=0)

    # divider
    draw.line([8, 116, 256, 116], fill=80, width=1)

    # secondary info
    draw.text((8, 122), f"{reg}  {callsign}", font=font, fill=0)
    # draw.text((8, 136), caught_at, font=font, fill=0)
    draw.text((8, 136), f"SEEN: {seen_count}x  {caught_at}", font=font, fill=0)


    # footer
    draw.rectangle([0, 152, 264, 176], fill=0)
    draw.text((8, 159), f"* * * *  COMMON", font=font, fill=160)
    serial_str = f"#{serial:04d}" if serial else f"x{seen_count}"
    draw.text((210, 159), serial_str, font=font, fill=255)

    tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    img.save(tmp.name)
    subprocess.run(["open", tmp.name])
