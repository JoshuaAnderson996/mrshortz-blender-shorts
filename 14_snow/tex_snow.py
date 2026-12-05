"""tex_snow.py: textures for the snow-globe short -> 14_snow/tex/*.png"""
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex"); os.makedirs(D, exist_ok=True)
FW = "C:/Windows/Fonts/"
HAND = lambda s: ImageFont.truetype(FW + "segoeprb.ttf", s)
BLACK = lambda s: ImageFont.truetype(FW + "seguibl.ttf", s)
SERIF = lambda s: ImageFont.truetype(FW + "georgiab.ttf", s)


def ctext(d, W, y, t, f, fill):
    w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill=fill)


# giant thumbprint: concentric whorl ridges, alpha (greasy smudge on the glass)
W = 1024; im = Image.new("RGBA", (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
cx, cy = W / 2, W * 0.55
for i in range(26):
    r = 18 + i * 17
    rx, ry = r * 0.78, r * 1.0
    a0 = 200 + 8 * math.sin(i)      # leave a gap like a real whorl
    d.arc((cx - rx, cy - ry - i * 3, cx + rx, cy + ry - i * 3), a0, a0 + 330 - (i % 3) * 12, fill=(60, 70, 90, 200), width=7)
im = im.filter(ImageFilter.GaussianBlur(1.6))
# soft oval falloff
mask = Image.new("L", (W, W), 0); md = ImageDraw.Draw(mask); md.ellipse((70, 40, W - 70, W - 20), fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(60))
a = im.split()[3]; a = Image.composite(a, Image.new("L", (W, W), 0), mask); im.putalpha(a)
im.save(os.path.join(D, "thumb.png"))

# the girl's calendar (kid handwriting on a lined page)
CW, CH = 1200, 1500
im = Image.new("RGB", (CW, CH), (255, 252, 240)); d = ImageDraw.Draw(im)
d.rectangle((0, 0, CW, 210), fill=(240, 110, 150))
for x in range(90, CW, 160): d.ellipse((x, 20, x + 40, 60), fill=(90, 60, 70))
ctext(d, CW, 80, "MY WEEK", BLACK(110), (255, 255, 255))
rows = [("SUNDAY:", ["shake the snow globe"], (40, 120, 220)), ("MONDAY:", ["give the old one", "to my little brother"], (220, 60, 60)),
        ("TUESDAY:", ["NEW snow globe!!"], (60, 150, 80))]
y = 250
for day, lines, col in rows:
    d.text((60, y), day, font=BLACK(96), fill=(40, 40, 50)); y += 115
    for ln in lines:
        d.text((60, y), ln, font=HAND(90), fill=col); y += 125
        d.line((40, y + 5, CW - 40, y + 5), fill=(170, 200, 230), width=4)
    y += 50
# heart doodle by Sunday, star by Tuesday
def heart(x, y, s, c):
    d.ellipse((x, y, x + s, y + s), fill=c); d.ellipse((x + s * 0.8, y, x + s * 1.8, y + s), fill=c)
    d.polygon([(x + 0.05 * s, y + 0.65 * s), (x + 1.75 * s, y + 0.65 * s), (x + 0.9 * s, y + 1.7 * s)], fill=c)
heart(1000, 260, 70, (240, 80, 120))
im.save(os.path.join(D, "calendar.png"))

# SOUP sign for the ice cream truck
im = Image.new("RGB", (900, 380), (255, 236, 120)); d = ImageDraw.Draw(im)
d.rounded_rectangle((10, 10, 890, 370), 40, outline=(220, 60, 60), width=16)
ctext(d, 900, 20, "SOUP", BLACK(220), (220, 60, 60))
ctext(d, 900, 285, "hot hot hot!", HAND(56), (90, 60, 40))
im.save(os.path.join(D, "soup.png"))

# summer fair banner
im = Image.new("RGB", (1600, 360), (40, 170, 220)); d = ImageDraw.Draw(im)
for i in range(0, 1600, 80): d.polygon([(i, 0), (i + 40, 46), (i + 80, 0)], fill=(255, 210, 60))
ctext(d, 1600, 70, "SUMMER FAIR", BLACK(150), (255, 255, 255))
ctext(d, 1600, 250, "JULY 14  -  BRING SUNSCREEN", BLACK(62), (255, 230, 90))
im.save(os.path.join(D, "july.png"))

# clock face
W = 800; im = Image.new("RGBA", (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.ellipse((10, 10, W - 10, W - 10), fill=(250, 248, 240), outline=(60, 50, 50), width=30)
f = BLACK(80)
for h in range(1, 13):
    a = math.radians(h * 30 - 90); r = 300
    t = str(h); w = d.textlength(t, font=f)
    d.text((W / 2 + r * math.cos(a) - w / 2, W / 2 + r * math.sin(a) - 52), t, font=f, fill=(40, 40, 50))
im.save(os.path.join(D, "clock.png"))

# baby bib (giant brother)
print("ok", sorted(os.listdir(D)))
