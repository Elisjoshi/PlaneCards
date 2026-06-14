"""
PlaneCards mockup renderer — 264×176 e-ink, 4-shade greyscale.
Renders front + back for B738, C172, F35B at 3× scale, outputs a composite PNG.
"""

from PIL import Image, ImageDraw, ImageFont
import math

SCALE = 3
CW, CH = 264, 176
W, H   = CW * SCALE, CH * SCALE

BLK = 0; DRK = 70; MID = 155; WHT = 241

def F(path, size): return ImageFont.truetype(path, size * SCALE)

MONO  = "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf"
MONOB = "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"
SANS  = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANSB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

fM7=F(MONO,7); fM8=F(MONO,8); fM9=F(MONO,9)
fMB9=F(MONOB,9); fMB11=F(MONOB,11)
fSB11=F(SANSB,11)

def s(n): return round(n * SCALE)
def tw(draw, txt, font):
    bb = draw.textbbox((0,0), txt, font=font)
    return bb[2] - bb[0]

# ── Silhouettes ───────────────────────────────────────────────────────────────
# Orientation: nose = LEFT (−x), tail = RIGHT (+x), top wing = UP (−y)
# Swept-back means: wing tip is MORE POSITIVE x than wing root

def sil_b738(draw, cx, cy):
    """Boeing 737-800. Swept wings, twin CFM56 pods ahead of & below wing LE."""
    # Fuselage
    draw.ellipse([cx-s(50),cy-s(5), cx+s(52),cy+s(5)], fill=BLK)
    # Nose point
    draw.polygon([(cx-s(50),cy-s(2)),(cx-s(57),cy),(cx-s(50),cy+s(2))], fill=BLK)

    # Left wing — sweeps BACK (tip x > root x)
    # Root LE→TE: cx-10 → cx+10  |  Tip LE→TE: cx+5 → cx+22  (span 34px)
    draw.polygon([
        (cx-s(10), cy-s(5)),   # root leading edge
        (cx+s(5),  cy-s(34)),  # tip leading edge   ← behind root LE
        (cx+s(22), cy-s(34)),  # tip trailing edge
        (cx+s(10), cy-s(5)),   # root trailing edge
    ], fill=BLK)
    # Right wing (Y mirror)
    draw.polygon([
        (cx-s(10), cy+s(5)),
        (cx+s(5),  cy+s(34)),
        (cx+s(22), cy+s(34)),
        (cx+s(10), cy+s(5)),
    ], fill=BLK)

    # Engine pods — hang ahead of wing LE at ~55% span
    # At 55% span: y ≈ cy±19.  Pod LE ≈ cx-3 (slightly ahead of wing LE at that y)
    draw.rounded_rectangle([cx-s(5),cy-s(27), cx+s(13),cy-s(20)], radius=s(3), fill=BLK)
    draw.rounded_rectangle([cx-s(5),cy+s(20), cx+s(13),cy+s(27)], radius=s(3), fill=BLK)

    # H-stabiliser (near tail, mildly swept)
    draw.polygon([
        (cx+s(36),cy-s(3)),(cx+s(50),cy-s(3)),
        (cx+s(52),cy-s(16)),(cx+s(40),cy-s(16)),
    ], fill=BLK)
    draw.polygon([
        (cx+s(36),cy+s(3)),(cx+s(50),cy+s(3)),
        (cx+s(52),cy+s(16)),(cx+s(40),cy+s(16)),
    ], fill=BLK)


def sil_c172(draw, cx, cy):
    """Cessna 172. Straight high-wing, no sweep, piston engine + prop disc."""
    # Fuselage (shorter than jet)
    draw.rounded_rectangle([cx-s(30),cy-s(4), cx+s(32),cy+s(4)], radius=s(4), fill=BLK)
    # Nose
    draw.polygon([(cx-s(30),cy-s(2)),(cx-s(36),cy),(cx-s(30),cy+s(2))], fill=BLK)

    # Left wing — STRAIGHT (no sweep), chord 12px, span 38px
    # Attached at roughly the mid-point of the fuselage (cx-4 to cx+8)
    draw.polygon([
        (cx-s(4), cy-s(4)),    # root leading edge
        (cx-s(4), cy-s(40)),   # tip leading edge  (straight — same x)
        (cx+s(8), cy-s(40)),   # tip trailing edge
        (cx+s(8), cy-s(4)),    # root trailing edge
    ], fill=BLK)
    # Right wing
    draw.polygon([
        (cx-s(4), cy+s(4)),
        (cx-s(4), cy+s(40)),
        (cx+s(8), cy+s(40)),
        (cx+s(8), cy+s(4)),
    ], fill=BLK)

    # H-stabiliser (tail, straight)
    draw.polygon([
        (cx+s(20),cy-s(3)),(cx+s(20),cy-s(17)),
        (cx+s(32),cy-s(17)),(cx+s(32),cy-s(3)),
    ], fill=BLK)
    draw.polygon([
        (cx+s(20),cy+s(3)),(cx+s(20),cy+s(17)),
        (cx+s(32),cy+s(17)),(cx+s(32),cy+s(3)),
    ], fill=BLK)

    # Prop disc (mid-grey ring at nose)
    draw.ellipse([cx-s(38),cy-s(9), cx-s(29),cy+s(9)], fill=MID, outline=BLK, width=s(1))


def sil_f35b(draw, cx, cy):
    """F-35B. Blended-delta stealth body, nose left, single nozzle tail right."""
    # Main blended delta body — wide at mid, narrow nose & tail
    draw.polygon([
        (cx-s(22), cy),          # nose tip
        (cx-s(14), cy-s(5)),     # forward fuselage shoulder
        (cx-s(38), cy-s(28)),    # left wingtip
        (cx-s(28), cy-s(32)),    # wingtip trailing
        (cx+s(10), cy-s(20)),    # inboard trailing sweep
        (cx+s(24), cy-s(8)),
        (cx+s(36), cy-s(3)),     # tail left
        (cx+s(38), cy),          # tail centre
        (cx+s(36), cy+s(3)),
        (cx+s(24), cy+s(8)),
        (cx+s(10), cy+s(20)),
        (cx-s(28), cy+s(32)),
        (cx-s(38), cy+s(28)),
        (cx-s(14), cy+s(5)),
    ], fill=BLK)
    # Engine nozzle
    draw.ellipse([cx+s(32),cy-s(5), cx+s(42),cy+s(5)], fill=DRK)
    # DSI bump / intake outline (top of fuselage — visible from above)
    draw.ellipse([cx-s(8),cy-s(4), cx+s(6),cy+s(4)], fill=DRK)
    # Canopy
    draw.ellipse([cx-s(18),cy-s(3), cx-s(6),cy+s(3)], fill=DRK)


# ── Shared header ─────────────────────────────────────────────────────────────
def draw_header(draw, tc, label, serial):
    tier_dots = {"COMM":1,"UNCOM":2,"RARE":3,"LEGEND":4}
    tier   = label.split("-")[1] if "-" in label else "COMM"
    filled = tier_dots.get(tier, 1)
    HH = s(22)
    draw.rectangle([0,0,W,HH], fill=BLK)
    draw.text((s(8),s(5)), tc, font=fMB11, fill=WHT)
    DR=s(3); GAP=s(8)
    dx0 = W//2 - 2*GAP
    for i in range(4):
        x = dx0 + i*GAP
        draw.ellipse([x,s(6),x+DR*2,s(6)+DR*2], fill=(WHT if i<filled else DRK))
    draw.text((dx0, s(14)), label, font=fM7, fill=MID)
    ser = f"#{serial:04d}"
    draw.text((W - tw(draw,ser,fMB9) - s(8), s(6)), ser, font=fMB9, fill=WHT)


# ── FRONT ─────────────────────────────────────────────────────────────────────
def compose_front(d):
    img  = Image.new("L",(W,H),WHT)
    draw = ImageDraw.Draw(img)
    TITLE_Y=s(22); TITLE_H=s(14)
    MAIN_Y=TITLE_Y+TITLE_H; MAIN_H=s(90)
    STATS_Y=MAIN_Y+MAIN_H;  STATS_H=s(26)
    FOOTER_Y=STATS_Y+STATS_H

    draw_header(draw, d["tc"], d["label"], d["serial"])

    # Title band
    draw.rectangle([0,TITLE_Y,W,TITLE_Y+TITLE_H], fill=MID)
    draw.text((s(6),TITLE_Y+s(1)), d["name"][:30], font=fSB11, fill=BLK)
    sub = d["subtitle"]
    draw.text((W-tw(draw,sub,fM7)-s(6), TITLE_Y+s(4)), sub, font=fM7, fill=DRK)

    # Silhouette (left 130px)
    SIL_X = s(130)
    sil_fn = {"B738":sil_b738,"C172":sil_c172,"F35B":sil_f35b}[d["tc"]]
    sil_fn(draw, SIL_X//2, MAIN_Y+MAIN_H//2)

    # Divider
    draw.line([SIL_X,MAIN_Y+s(6),SIL_X,STATS_Y-s(6)], fill=MID, width=s(1))

    # Operator block
    OX=SIL_X+s(8); OY=MAIN_Y+s(6)
    draw.text((OX, OY),         d["operator"][:16], font=fSB11, fill=BLK)
    draw.text((OX, OY+s(14)),   d["reg"],            font=fM9,   fill=DRK)
    draw.text((OX, OY+s(25)),   d["callsign"],        font=fM9,   fill=DRK)
    draw.text((OX, OY+s(40)),   f"RSSI {d['rssi']:+.1f}dB", font=fM8, fill=MID)
    draw.text((OX, OY+s(54)),   f"Est. {d['first_flight']}", font=fM8, fill=MID)

    # Stats grid
    draw.rectangle([0,STATS_Y,W,STATS_Y+STATS_H], fill=MID)
    stats=[("ALT",f"{d['alt']:,}ft"),("SPD",f"{d['spd']}kt"),
           ("HDG",f"{d['hdg']:03d}°"),("SQK",d["sqk"])]
    cw=W//4
    for i,(lbl,val) in enumerate(stats):
        x=i*cw+s(4)
        draw.text((x,STATS_Y+s(2)),  lbl, font=fM7,  fill=DRK)
        draw.text((x,STATS_Y+s(11)), val, font=fMB9,  fill=BLK)
        if i: draw.line([i*cw,STATS_Y+s(3),i*cw,STATS_Y+STATS_H-s(3)], fill=DRK, width=1)

    # Footer
    draw.rectangle([0,FOOTER_Y,W,H], fill=BLK)
    draw.text((s(6),FOOTER_Y+s(4)), "CAUGHT  2026-06-02 14:37", font=fM7, fill=DRK)
    fs=d["fleet_note"]
    draw.text((W-tw(draw,fs,fM7)-s(6), FOOTER_Y+s(4)), fs, font=fM7, fill=MID)
    return img


# ── BACK ──────────────────────────────────────────────────────────────────────
def compose_back(d):
    img  = Image.new("L",(W,H),WHT)
    draw = ImageDraw.Draw(img)
    GEO_Y=s(22); GEO_H=s(64)
    SEP_Y=GEO_Y+GEO_H; POS_Y=SEP_Y+s(4); POS_H=s(28)
    RAD_Y=POS_Y+POS_H+s(4)

    draw_header(draw, d["tc"], d["label"], d["serial"])
    draw.text((s(80),s(6)), "◄ BACK", font=fM7, fill=MID)

    geo=[("DISTANCE",d["dist_str"]),("BEARING",d["bearing_str"]),
         ("ELEVATION",d["elev_str"]),("RSSI",d["rssi_str"])]
    half=W//2
    for i,(lbl,val) in enumerate(geo):
        col,row=i%2,i//2
        x=col*half+s(8); y=GEO_Y+row*s(32)+s(4)
        draw.text((x,y),       lbl, font=fM7,  fill=MID)
        draw.text((x,y+s(11)), val, font=fMB11, fill=BLK)

    draw.line([s(8),SEP_Y,W-s(8),SEP_Y], fill=MID, width=1)
    draw.text((s(6),    POS_Y),       "PLANE", font=fM7, fill=DRK)
    draw.text((s(6),    POS_Y+s(12)), d["plane_pos"], font=fM8, fill=BLK)
    draw.text((half+s(6),POS_Y),      "YOU",   font=fM7, fill=DRK)
    draw.text((half+s(6),POS_Y+s(12)),d["my_pos"],   font=fM8, fill=BLK)
    draw.line([s(8),POS_Y+POS_H,W-s(8),POS_Y+POS_H], fill=MID, width=1)

    # Radar
    rcx=W//2; rcy=RAD_Y+s(26); R=s(24)
    for frac in(1.0,0.67,0.33):
        r=round(R*frac)
        draw.ellipse([rcx-r,rcy-r,rcx+r,rcy+r], outline=MID, width=1)
    draw.line([rcx-R,rcy,rcx+R,rcy], fill=MID, width=1)
    draw.line([rcx,rcy-R,rcx,rcy+R], fill=MID, width=1)
    draw.text((rcx-s(2),rcy-R-s(9)), "N",   font=fM7, fill=MID)
    draw.text((rcx+R+s(2),rcy-s(4)),"5mi", font=fM7, fill=MID)
    draw.ellipse([rcx-s(3),rcy-s(3),rcx+s(3),rcy+s(3)], fill=BLK)
    draw.text((rcx+s(4),rcy-s(9)), "YOU", font=fM7, fill=DRK)

    br=math.radians(d["bearing_val"]-90)
    dn=min(d["dist_norm"],0.90)
    px=rcx+round(R*dn*math.cos(br)); py=rcy+round(R*dn*math.sin(br))
    hr=math.radians(d["hdg"]-90)
    tl,tr=s(6),s(3)
    tip=(px+round(tl*math.cos(hr)),py+round(tl*math.sin(hr)))
    bl =(px+round(tr*math.cos(hr+2.5)),py+round(tr*math.sin(hr+2.5)))
    brp=(px+round(tr*math.cos(hr-2.5)),py+round(tr*math.sin(hr-2.5)))
    draw.polygon([tip,bl,brp], fill=BLK)
    return img


# ── Data ──────────────────────────────────────────────────────────────────────
aircraft = [
    dict(tc="B738",name="Boeing 737-800",subtitle="narrowbody · 1997",
         label="COML-COMM",serial=1,
         operator="Delta Air Lines",reg="N384DA",callsign="DAL2291",
         alt=35000,spd=460,hdg=270,sqk="2145",rssi=-3.2,first_flight=1997,
         fleet_note="1 of ~5,200 in service worldwide",
         dist_str="15.3 mi",bearing_str="045°",elev_str="23°",rssi_str="-3.2 dB",
         bearing_val=45,dist_norm=0.55,
         plane_pos="37.812°N 122.406°W",my_pos="37.557°N 122.218°W"),
    dict(tc="C172",name="Cessna 172 Skyhawk",subtitle="GA piston · 1956",
         label="PRIV-COMM",serial=2,
         operator="Private",reg="N52847",callsign="N52847",
         alt=3500,spd=122,hdg=45,sqk="1200",rssi=-8.1,first_flight=1956,
         fleet_note="1 of ~26,000+ registered",
         dist_str="3.7 mi",bearing_str="270°",elev_str="8°",rssi_str="-8.1 dB",
         bearing_val=270,dist_norm=0.35,
         plane_pos="37.557°N 122.271°W",my_pos="37.557°N 122.218°W"),
    dict(tc="F35B",name="Lockheed F-35B",subtitle="stealth STOVL · 2015",
         label="MIL-RARE",serial=3,
         operator="USMC VMX-1",reg="169161",callsign="VIPER01",
         alt=22000,spd=830,hdg=180,sqk="7700",rssi=-12.4,first_flight=2015,
         fleet_note="1 of ~98 in active service",
         dist_str="42.1 mi",bearing_str="195°",elev_str="15°",rssi_str="-12.4 dB",
         bearing_val=195,dist_norm=0.80,
         plane_pos="37.071°N 122.604°W",my_pos="37.557°N 122.218°W"),
]

# ── Composite ─────────────────────────────────────────────────────────────────
PAD=20; LBL=44
COLS,ROWS=3,2
comp_w=COLS*W+(COLS+1)*PAD
comp_h=ROWS*H+(ROWS+1)*PAD+LBL

comp=Image.new("L",(comp_w,comp_h),200)
dc=ImageDraw.Draw(comp)
lf=ImageFont.truetype(MONO,22)

for col,d in enumerate(aircraft):
    for row,(fn,tag) in enumerate([(compose_front,"FRONT"),(compose_back,"BACK")]):
        card=fn(d)
        x=PAD+col*(W+PAD)
        y=LBL+PAD+row*(H+PAD)
        comp.paste(card,(x,y))
        dc.rectangle([x-1,y-1,x+W,y+H], outline=0, width=1)
        lbl=f"{d['tc']}  {tag}  {d['label']}"
        dc.text((x, y-LBL+6), lbl, font=lf, fill=0)

comp.save("/sessions/intelligent-dazzling-cerf/mnt/outputs/card_mockups.png")
for d in aircraft:
    compose_front(d).save(f"/sessions/intelligent-dazzling-cerf/mnt/outputs/card_{d['tc']}_front.png")
    compose_back(d).save(f"/sessions/intelligent-dazzling-cerf/mnt/outputs/card_{d['tc']}_back.png")
print("done")
