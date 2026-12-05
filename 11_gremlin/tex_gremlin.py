"""tex_gremlin.py: text/graphic textures for the gremlin short -> 11_gremlin/tex/*.png  (python 11_gremlin/tex_gremlin.py)"""
import os, math
from PIL import Image, ImageDraw, ImageFont

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex"); os.makedirs(D, exist_ok=True)
FW = "C:/Windows/Fonts/"
HAND = ImageFont.truetype(FW + "segoeprb.ttf", 64)
HAND_S = ImageFont.truetype(FW + "segoeprb.ttf", 52)
BLACK = lambda s: ImageFont.truetype(FW + "seguibl.ttf", s)

# ---- clipboard paper (portrait 600x820), lines only; ticks are separate planes
LINES = ["stop sign", "swings", "water tower", "pigeons (x3)", "main street", "sky", "main characters"]
im = Image.new("RGB", (600, 820), (247, 244, 232)); d = ImageDraw.Draw(im)
for y in range(150, 820, 86): d.line((30, y + 58, 570, y + 58), fill=(170, 195, 225), width=3)
d.line((92, 0, 92, 820), fill=(230, 140, 140), width=3)
d.text((110, 40), "TO STRIKE:", font=HAND, fill=(30, 30, 40))
for i, s in enumerate(LINES):
    y = 150 + i * 86
    d.rectangle((40, y + 12, 78, y + 50), outline=(40, 40, 50), width=4)
    if s == "main characters":
        d.text((110, y - 4), s, font=HAND_S, fill=(30, 30, 40))
        d.text((110, y + 50), "-> next town", font=ImageFont.truetype(FW + "segoeprb.ttf", 40), fill=(170, 30, 30))
    else:
        d.text((110, y - 4), s, font=HAND, fill=(30, 30, 40))
im.save(os.path.join(D, "clip_paper.png"))

# ---- tick mark (alpha)
im = Image.new("RGBA", (128, 128), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.line((14, 70, 50, 110, 118, 12), fill=(20, 120, 40, 255), width=16, joint="curve")
im.save(os.path.join(D, "tick.png"))

# ---- stop sign face (alpha outside the octagon)
S = 512; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
def octo(r):
    return [(S / 2 + r * math.cos(math.radians(22.5 + 45 * k)), S / 2 + r * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
d.polygon(octo(250), fill=(255, 255, 255, 255)); d.polygon(octo(228), fill=(205, 30, 36, 255))
f = BLACK(150); w = d.textlength("STOP", font=f); d.text(((S - w) / 2, S / 2 - 105), "STOP", font=f, fill=(255, 255, 255, 255))
im.save(os.path.join(D, "stop.png"))

# ---- clock face
im = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.ellipse((6, 6, 506, 506), fill=(40, 40, 46, 255)); d.ellipse((26, 26, 486, 486), fill=(246, 240, 222, 255))
f = BLACK(56)
for h in range(1, 13):
    a = math.radians(h * 30 - 90); x, y = 256 + 185 * math.cos(a), 256 + 185 * math.sin(a)
    s = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"][h - 1]
    w = d.textlength(s, font=f); d.text((x - w / 2, y - 38), s, font=f, fill=(40, 40, 46, 255))
im.save(os.path.join(D, "clock.png"))

# ---- shelf labels (masking tape look)
for n in ("TOWN 06", "TOWN 07", "TOWN 08", "TOWN 09", "TOWN 10", "TOWN 11", "TOWN 12", "NEXT"):
    im = Image.new("RGB", (512, 160), (232, 214, 160)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FW + "segoeprb.ttf", 92); w = d.textlength(n, font=f)
    d.text(((512 - w) / 2, 4), n, font=f, fill=(25, 25, 30) if n != "NEXT" else (170, 25, 25))
    im.save(os.path.join(D, "label_" + n.replace(" ", "").lower() + ".png"))

# ---- shop signs
for n, bg, fg in (("BAKERY", (232, 120, 70), (255, 245, 225)), ("BOOKS", (70, 110, 170), (250, 240, 210)),
                  ("CAFE", (60, 140, 110), (255, 250, 230)), ("TOYS", (200, 70, 110), (255, 240, 120)),
                  ("HARDWARE", (90, 90, 100), (255, 210, 80)), ("FLOWERS", (150, 90, 170), (255, 240, 250))):
    im = Image.new("RGB", (640, 160), bg); d = ImageDraw.Draw(im)
    f = BLACK(96); w = d.textlength(n, font=f); d.text(((640 - w) / 2, 6), n, font=f, fill=fg)
    im.save(os.path.join(D, "shop_" + n.lower() + ".png"))
print("textures ->", D, sorted(os.listdir(D)))
