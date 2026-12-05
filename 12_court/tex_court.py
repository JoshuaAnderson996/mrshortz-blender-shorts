"""tex_court.py: textures for the court short -> 12_court/tex/*.png"""
import os, math, random
from PIL import Image, ImageDraw, ImageFont
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex"); os.makedirs(D, exist_ok=True)
FW = "C:/Windows/Fonts/"
HAND = lambda s: ImageFont.truetype(FW + "segoeprb.ttf", s)
BLACK = lambda s: ImageFont.truetype(FW + "seguibl.ttf", s)
INK = (25, 40, 120)

def scribble(d, x0, x1, y, rnd, w=7):
    pts = []
    x = x0
    while x < x1:
        pts.append((x, y + rnd.uniform(-9, 9))); x += rnd.uniform(14, 26)
    pts.append((x1, y))
    d.line(pts, fill=INK, width=w, joint="curve")
    d.line([(p[0], p[1] + rnd.uniform(-5, 5)) for p in pts[::-1]], fill=INK, width=w - 2, joint="curve")

LISTS = {"pool": ("POOL PARTY", ["Mia", "Leo", "Sam", "Ava", "Max", "Zoe", "Eli"]),
         "pizza": ("PIZZA PARTY", ["Leo", "Max", "Ava", "Noah", "Mia", "Kai"]),
         "bday": ("BIRTHDAY PARTY", ["Zoe", "Sam", "Eli", "Mia", "Noah", "Max", "Ava"])}
COL = {"pool": (180, 225, 245), "pizza": (250, 222, 170), "bday": (245, 200, 225)}
for k, (title, names) in LISTS.items():
    rnd = random.Random(k)
    im = Image.new("RGB", (600, 820), (250, 248, 238)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 600, 130), fill=COL[k])
    f = BLACK(58 if len(title) < 12 else 46); w = d.textlength(title, font=f); d.text(((600 - w) / 2, 30), title, font=f, fill=(40, 40, 50))
    d.text((40, 150), "guest list:", font=HAND(40), fill=(90, 90, 100))
    for i, n in enumerate(names):
        y = 215 + i * 78
        d.text((70, y), n, font=HAND(60), fill=INK)
        if n == "Max":
            tw = d.textlength(n, font=HAND(60)); scribble(d, 58, 82 + tw, y + 44, rnd)
            d.text((90 + tw, y + 4), "NO.", font=HAND(44), fill=INK)
    d.text((420, 740), "- J", font=HAND(56), fill=INK)
    im.save(os.path.join(D, f"list_{k}.png"))

# the new kid's list: Theo, NOT crossed (the cross is a separate alpha stroke animated in Blender)
im = Image.new("RGB", (600, 820), (250, 248, 238)); d = ImageDraw.Draw(im)
d.rectangle((0, 0, 600, 130), fill=(200, 235, 190))
f = BLACK(50); t = "BEACH PARTY"; w = d.textlength(t, font=f); d.text(((600 - w) / 2, 34), t, font=f, fill=(40, 40, 50))
d.text((40, 150), "guest list:", font=HAND(40), fill=(90, 90, 100))
for i, n in enumerate(["Mia", "Leo", "Theo", "Ava", "Sam", "Zoe"]):
    d.text((70, 215 + i * 78), n, font=HAND(60), fill=INK)
d.text((420, 740), "- Max", font=HAND(52), fill=INK)
im.save(os.path.join(D, "list_new.png"))
im = Image.new("RGBA", (300, 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im); scribble(d, 8, 292, 40, random.Random(3), w=9)
im.save(os.path.join(D, "cross.png"))

# invite card
im = Image.new("RGB", (512, 360), (255, 214, 90)); d = ImageDraw.Draw(im)
d.rectangle((14, 14, 498, 346), outline=(220, 60, 90), width=10)
for i in range(26):
    r = random.Random(i); x, y = r.randint(20, 490), r.randint(20, 340)
    d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=[(220, 60, 90), (60, 140, 220), (60, 180, 110)][i % 3])
f = BLACK(64); t = "YOU'RE"; w = d.textlength(t, font=f); d.text(((512 - w) / 2, 70), t, font=f, fill=(40, 30, 60))
t = "INVITED!"; w = d.textlength(t, font=f); d.text(((512 - w) / 2, 150), t, font=f, fill=(220, 60, 90))
t = "- Jaylen"; f2 = HAND(46); w = d.textlength(t, font=f2); d.text(((512 - w) / 2, 250), t, font=f2, fill=(40, 30, 60))
im.save(os.path.join(D, "invite.png"))

# scoreboard
im = Image.new("RGB", (800, 400), (20, 22, 28)); d = ImageDraw.Draw(im)
d.rectangle((10, 10, 790, 390), outline=(90, 90, 100), width=8)
f = BLACK(60); d.text((90, 40), "US", font=f, fill=(255, 220, 80)); d.text((520, 40), "THEM", font=f, fill=(255, 220, 80))
f = BLACK(170); d.text((60, 150), "51", font=f, fill=(255, 70, 50)); d.text((500, 150), "21", font=f, fill=(255, 70, 50))
im.save(os.path.join(D, "score.png"))

# pizza top
S = 512; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.ellipse((6, 6, S - 6, S - 6), fill=(214, 150, 70, 255)); d.ellipse((36, 36, S - 36, S - 36), fill=(236, 190, 70, 255))
r = random.Random(7)
for i in range(18):
    a = r.uniform(0, 6.28); rr = r.uniform(30, 190); x, y = S / 2 + rr * math.cos(a), S / 2 + rr * math.sin(a)
    d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=(190, 50, 40, 255))
for k in range(4):
    a = k * math.pi / 4; d.line((S / 2 - 250 * math.cos(a), S / 2 - 250 * math.sin(a), S / 2 + 250 * math.cos(a), S / 2 + 250 * math.sin(a)), fill=(170, 110, 50, 255), width=5)
im.save(os.path.join(D, "pizza.png"))

# basketball (equirect UV for a sphere): orange with black seams
W, H = 1024, 512; im = Image.new("RGB", (W, H), (226, 110, 40)); d = ImageDraw.Draw(im)
for i in range(4000):
    r = random.Random(i); x, y = r.randint(0, W), r.randint(0, H); c = r.randint(-14, 8)
    d.point((x, y), fill=(226 + c, 110 + c, 40 + c // 2))
d.line((0, H / 2, W, H / 2), fill=(25, 20, 18), width=8)
for x in (W * 0.25, W * 0.75): d.line((x, 0, x, H), fill=(25, 20, 18), width=8)
for cx in (W * 0.0, W * 0.5, W * 1.0):
    pts = [(cx + 120 * math.sin(t / 40 * math.pi), t / 40 * H) for t in range(41)]
    d.line(pts, fill=(25, 20, 18), width=8)
im.save(os.path.join(D, "ball.png"))
print(sorted(os.listdir(D)))
