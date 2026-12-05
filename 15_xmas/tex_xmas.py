"""tex_xmas.py: textures for "everyone FORGETS Christmas" -> 15_xmas/tex/*.png (photos come from photo_xmas.py)"""
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex"); os.makedirs(D, exist_ok=True)
FW = "C:/Windows/Fonts/"
HAND = lambda s: ImageFont.truetype(FW + "segoeprb.ttf", s)
BLACK = lambda s: ImageFont.truetype(FW + "seguibl.ttf", s)


def ctext(d, W, y, t, f, fill):
    w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill=fill)


# gift tags (paper, string hole, handwriting)
def tag(name, lines, col=(250, 246, 232)):
    W, H = 600, 360
    im = Image.new("RGB", (W, H), col); d = ImageDraw.Draw(im)
    d.rectangle((8, 8, W - 9, H - 9), outline=(200, 40, 40), width=10)
    d.ellipse((30, H / 2 - 22, 74, H / 2 + 22), fill=(120, 90, 60))
    y = 60 if len(lines) == 2 else 110
    for t, s in lines:
        f = HAND(s); w = d.textlength(t, font=f); d.text((90 + (W - 90 - w) / 2, y), t, font=f, fill=(30, 30, 40)); y += s * 1.35
    im.save(os.path.join(D, name))


tag("tag_dad.png", [("To: DAD", 110)])
tag("tag_mom.png", [("To: MOM", 110)])
tag("tag_gran.png", [("To: GRANDMA", 92)])
tag("tag_dad2.png", [("To: DAD", 110)], (240, 250, 240))
tag("tag_box.png", [("To: MOM", 96), ("From: S.", 80)])

# stocking cuff names
for n in ("DAD", "MOM", "GRAN"):
    im = Image.new("RGB", (400, 200), (250, 250, 250)); d = ImageDraw.Draw(im)
    ctext(d, 400, 30, n, BLACK(120), (200, 30, 40)); im.save(os.path.join(D, f"sock_{n.lower()}.png"))

# Max's tally board (whiteboard): 400 days of tally marks
W, H = 1600, 930
im = Image.new("RGB", (W, H), (246, 248, 250)); d = ImageDraw.Draw(im)
d.rectangle((0, 0, W - 1, H - 1), outline=(150, 155, 165), width=18)
d.text((60, 30), "CHRISTMAS AGAIN", font=BLACK(96), fill=(200, 40, 40))
r = random.Random(4); x, y = 70, 190; n = 0
while n < 80 and y < 660:
    for k in range(4):
        xx = x + k * 18 + r.uniform(-2, 2)
        d.line((xx, y + r.uniform(-3, 3), xx + r.uniform(-4, 4), y + 78), fill=(30, 50, 120), width=6)
    d.line((x - 8, y + 62, x + 72, y + 14), fill=(30, 50, 120), width=6)
    n += 1; x += 110
    if x > W - 140: x = 70; y += 118
d.text((1040, 800), "DAY 400 ?!", font=HAND(90), fill=(200, 40, 40))
im.save(os.path.join(D, "tally.png"))
print("tex ok")
