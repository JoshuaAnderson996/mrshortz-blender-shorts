"""tex_paw.py: textures for the monkey paw short -> 13_paw/tex/*.png"""
import os, math, random
from PIL import Image, ImageDraw, ImageFont
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex"); os.makedirs(D, exist_ok=True)
FW = "C:/Windows/Fonts/"
HAND = lambda s: ImageFont.truetype(FW + "segoeprb.ttf", s)
BLACK = lambda s: ImageFont.truetype(FW + "seguibl.ttf", s)
SERIF = lambda s: ImageFont.truetype(FW + "georgiab.ttf", s)


def ctext(d, W, y, t, f, fill):
    w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill=fill)


# shop sign: old gold letters on dark green
im = Image.new("RGB", (1400, 300), (34, 58, 44)); d = ImageDraw.Draw(im)
d.rectangle((12, 12, 1388, 288), outline=(205, 165, 80), width=10)
ctext(d, 1400, 40, "JUNK & CURIOS", SERIF(150), (226, 186, 96))
ctext(d, 1400, 215, "est. 1984  -  no refunds  -  no questions", SERIF(42), (190, 160, 100))
im.save(os.path.join(D, "shop_sign.png"))

# NO WISHING sign (road sign + party sign variants)
def no_wish(fn, W, H, title=None, bg=(255, 255, 255)):
    im = Image.new("RGBA", (W, H), bg + (255,)); d = ImageDraw.Draw(im)
    cx, cy, r = W // 2, (H // 2 if not title else int(H * 0.42)), int(min(W, H) * (0.4 if not title else 0.3))
    # star
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = r * (0.62 if i % 2 == 0 else 0.26)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=(255, 200, 40), outline=(40, 40, 40))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(220, 30, 30), width=int(r * 0.16))
    k = r * 0.7; d.line((cx - k, cy - k, cx + k, cy + k), fill=(220, 30, 30), width=int(r * 0.16))
    if title:
        f = BLACK(int(H * 0.11)); ctext(d, W, int(H * 0.76), title, f, (30, 30, 30))
    im.save(os.path.join(D, fn))
no_wish("nowish_road.png", 600, 760, "NO WISHING")
no_wish("nowish_party.png", 700, 900, "NO WISHING!")

# birthday banner
im = Image.new("RGB", (1600, 300), (250, 120, 170)); d = ImageDraw.Draw(im)
ctext(d, 1600, 50, "HAPPY BIRTHDAY", BLACK(170), (255, 255, 255))
im.save(os.path.join(D, "banner.png"))

# price tag (hand lettered)
im = Image.new("RGBA", (360, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((6, 6, 354, 214), 22, fill=(242, 228, 196), outline=(120, 90, 60), width=5)
d.ellipse((22, 100, 42, 120), fill=(60, 40, 30))
ctext(d, 390, 26, "3 WISHES", HAND(50), (110, 20, 20)); ctext(d, 380, 108, "$3", HAND(82), (30, 30, 60))
im.save(os.path.join(D, "tag.png"))

# CLOSED / OPEN sign
for t, c in (("OPEN", (40, 140, 60)), ("CLOSED", (170, 30, 30))):
    im = Image.new("RGB", (500, 220), (240, 232, 210)); d = ImageDraw.Draw(im)
    d.rectangle((8, 8, 492, 212), outline=c, width=10); ctext(d, 500, 40, t, BLACK(120), c)
    im.save(os.path.join(D, f"sign_{t.lower()}.png"))

# whiteboard in the bedroom
im = Image.new("RGB", (1200, 700), (246, 248, 250)); d = ImageDraw.Draw(im)
d.rectangle((0, 0, 1200, 700), outline=(150, 155, 165), width=24)
d.text((70, 60), "ROOM 1  (Max's bedroom)", font=HAND(70), fill=(30, 60, 160))
d.text((70, 200), "Spelling test:", font=HAND(60), fill=(30, 30, 30))
for i, w in enumerate(("1. wish", "2. wrong", "3. ceiling")):
    d.text((110, 300 + i * 95), w, font=HAND(60), fill=(170, 30, 30))
im.save(os.path.join(D, "whiteboard.png"))

# monkey faces (on a tan face plate, alpha outside)
def monkey(fn, wink=False, shock=False):
    W = 512; im = Image.new("RGBA", (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    tan = (222, 182, 140)
    d.ellipse((60, 40, 270, 250), fill=tan); d.ellipse((242, 40, 452, 250), fill=tan)        # eye patches
    d.ellipse((90, 200, 422, 480), fill=tan)                                                   # muzzle
    ink = (25, 15, 10)
    # eyes
    for i, cx in enumerate((170, 342)):
        if wink and i == 1:
            d.arc((cx - 56, 110, cx + 56, 190), 200, 340, fill=ink, width=14)
        else:
            r = 62 if shock else 54
            d.ellipse((cx - r, 145 - r, cx + r, 145 + r), fill=(255, 255, 255), outline=ink, width=8)
            pr = 22 if shock else 28; ox = 8 if not shock else 0
            d.ellipse((cx - pr + ox, 150 - pr, cx + pr + ox, 150 + pr), fill=ink)
            d.ellipse((cx - 8 + ox + 8, 140 - 8, cx + 8 + ox + 8, 140 + 8), fill=(255, 255, 255))
    # brows
    if wink:
        d.line((112, 72, 226, 92), fill=ink, width=14); d.line((290, 70, 400, 58), fill=ink, width=14)
    # nostrils
    d.ellipse((222, 268, 244, 296), fill=ink); d.ellipse((268, 268, 290, 296), fill=ink)
    # mouth
    if shock:
        d.ellipse((206, 340, 306, 450), fill=(90, 20, 20), outline=ink, width=8)
    else:
        d.chord((150, 300, 362, 452), 10, 170, fill=(120, 30, 30), outline=ink, width=8)
        d.rectangle((190, 378, 322, 400), fill=(255, 255, 255))
    im.save(os.path.join(D, fn))
monkey("monkey_open.png"); monkey("monkey_wink.png", wink=True); monkey("monkey_shock.png", shock=True)

# mail bag flap
im = Image.new("RGB", (400, 260), (40, 70, 150)); d = ImageDraw.Draw(im)
ctext(d, 400, 70, "MAIL", BLACK(110), (255, 255, 255))
im.save(os.path.join(D, "mailbag.png"))
print("ok", sorted(os.listdir(D)))
