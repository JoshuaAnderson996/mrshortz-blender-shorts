"""tex_lucia.py: textures for "everyone is trying to crack Lucia" -> 16_lucia/tex/*.png"""
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex"); os.makedirs(D, exist_ok=True)
FW = "C:/Windows/Fonts/"
HAND = lambda s: ImageFont.truetype(FW + "segoeprb.ttf", s)
BLACK = lambda s: ImageFont.truetype(FW + "seguibl.ttf", s)
random.seed(7)


def ctext(d, W, y, t, f, fill):
    w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill=fill)


# fireworks in the sky: "LUSHA" in sparkle dots + a heart, on black (used as emission + alpha)
W, H = 2400, 1100
mask = Image.new("L", (W, H), 0); d = ImageDraw.Draw(mask)
f = BLACK(560)
t = "LUSHA"
tw = d.textlength(t, font=f); d.text(((W - tw) / 2 - 120, 160), t, font=f, fill=255)
# heart after the word
cx, cy, r = W - 230, 520, 150
d.ellipse((cx - r - 70, cy - r - 40, cx + 30, cy + 60), fill=255); d.ellipse((cx - 30, cy - r - 40, cx + r + 70, cy + 60), fill=255)
d.polygon([(cx - r - 64, cy + 10), (cx + r + 64, cy + 10), (cx, cy + r + 120)], fill=255)
# turn solid letters into sparkle dots
dots = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(dots)
px = mask.load()
cols = [(255, 214, 90), (255, 120, 190), (255, 250, 235), (120, 220, 255)]
for y in range(0, H, 22):
    for x in range(0, W, 22):
        if px[x, y] > 128:
            c = random.choice(cols); rr = random.randint(6, 11)
            dd.ellipse((x - rr, y - rr, x + rr, y + rr), fill=c + (255,))
glow = dots.filter(ImageFilter.GaussianBlur(10))
out = Image.alpha_composite(glow, dots)
out.save(os.path.join(D, "fw_lusha.png"))

# a firework burst (radial sparks)
for i, c in enumerate([(255, 120, 190), (255, 214, 90), (120, 220, 255)]):
    S = 1024; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(64):
        a = k / 64 * 2 * math.pi + random.random() * 0.05
        for j in range(10):
            rr = 120 + j * 36; x, y = S / 2 + math.cos(a) * rr, S / 2 + math.sin(a) * rr; s = 9 - j * 0.6
            d.ellipse((x - s, y - s, x + s, y + s), fill=c + (255 - j * 18,))
    im = Image.alpha_composite(im.filter(ImageFilter.GaussianBlur(8)), im)
    im.save(os.path.join(D, f"fw_burst{i}.png"))

# statue plaque
im = Image.new("RGB", (900, 300), (196, 160, 70)); d = ImageDraw.Draw(im)
d.rectangle((10, 10, 889, 289), outline=(120, 90, 30), width=14)
ctext(d, 900, 40, "LUCIA", BLACK(150), (70, 50, 15))
ctext(d, 900, 210, "from the Mayor", HAND(52), (70, 50, 15))
im.save(os.path.join(D, "plaque.png"))

# treat bag label
im = Image.new("RGB", (500, 600), (230, 70, 60)); d = ImageDraw.Draw(im)
d.ellipse((120, 70, 380, 330), fill=(250, 240, 220))
# paw print
d.ellipse((205, 180, 295, 270), fill=(120, 60, 40))
for dx, dy in ((-70, -60), (-25, -95), (25, -95), (70, -60)):
    d.ellipse((250 + dx - 25, 225 + dy - 25, 250 + dx + 25, 225 + dy + 25), fill=(120, 60, 40))
ctext(d, 500, 380, "TREATS", BLACK(110), (255, 255, 255))
im.save(os.path.join(D, "treats.png"))

# dance invitation card
im = Image.new("RGB", (700, 460), (255, 182, 210)); d = ImageDraw.Draw(im)
d.rectangle((14, 14, 685, 445), outline=(220, 40, 110), width=12)
ctext(d, 700, 50, "DANCE?", BLACK(130), (200, 20, 90))
ctext(d, 700, 230, "Friday 7pm", HAND(70), (90, 30, 60))
ctext(d, 700, 330, "- Lucia", HAND(64), (90, 30, 60))
im.save(os.path.join(D, "invite.png"))

# moving box label
im = Image.new("RGB", (500, 300), (196, 150, 98)); d = ImageDraw.Draw(im)
ctext(d, 500, 70, "LUCIA'S", HAND(110), (60, 40, 25))
ctext(d, 500, 190, "STUFF", HAND(80), (60, 40, 25))
im.save(os.path.join(D, "box.png"))
print("tex ok")
