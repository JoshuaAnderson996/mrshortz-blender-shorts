# kit-style tiling textures + sign images for the Blender sets (same palettes as engine/world.js)
from PIL import Image, ImageDraw, ImageFont
import random
D = "tex/"; N = 256
def new(c): im = Image.new("RGB", (N, N), c); return im, ImageDraw.Draw(im)
im, d = new("#5fb548"); d.ellipse((N/2+5-70, N/2+7-70, N/2+5+70, N/2+7+70), fill="#54a63f"); d.ellipse((N/2-70, N/2-70, N/2+70, N/2+70), fill="#68bf50"); im.save(D + "grass.png")
im, d = new("#c98f55")
for i in range(4):
    d.rectangle((0, i*64, N, i*64+64), fill="#bf8449" if i % 2 else "#c98f55"); d.rectangle((0, i*64, N, i*64+4), fill="#9a6a3c"); x = 60 if i % 2 else 180; d.rectangle((x, i*64, x+4, i*64+64), fill="#9a6a3c")
im.save(D + "wood.png")
for nm, a, b in (("check", "#f3efe2", "#cfe3dc"), ("check2", "#f4f4f4", "#d9dfe6")):
    im, d = new(a); d.rectangle((0, 0, N/2, N/2), fill=b); d.rectangle((N/2, N/2, N, N), fill=b); im.save(D + nm + ".png")
for nm, a, b, m in (("brick", "#b9573f", "#a84b36", "#d8c3ae"),):
    im, d = new(m)
    for r in range(4):
        for c in range(-1, 3):
            x = c*128 + (r % 2)*64 + 5; d.rectangle((x, r*64+5, x+118, r*64+59), fill=a if (r+c) % 2 else b)
    im.save(D + nm + ".png")
for nm, a, b in (("paper", "#f5d9a6", "#efcd91"), ("bluepaper", "#bcd9f2", "#aacdec"), ("greenpaper", "#cfe8c4", "#bfe0b2"), ("classwall", "#f1e3b8", "#ead9a8")):
    im, d = new(a)
    for i in range(4): d.rectangle((i*64, 0, i*64+30, N), fill=b)
    im.save(D + nm + ".png")
r = random.Random(4); im, d = new("#5f646c")
for _ in range(900): x, y = r.randrange(N), r.randrange(N); v = r.randint(-14, 14); d.point((x, y), fill=(95+v, 100+v, 108+v))
im.save(D + "asphalt.png")
im, d = new("#d98a4a")
for i in range(8): d.rectangle((0, i*32, N, i*32+2), fill="#c27a3e")
im.save(D + "court.png")
def sign(txt, fn, w, h, fg, bg, size):
    im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im); f = ImageFont.truetype("C:/Windows/Fonts/ariblk.ttf", size)
    bb = d.textbbox((0, 0), txt, font=f); d.text(((w-bb[2]-bb[0])/2, (h-bb[3]-bb[1])/2 - bb[1]/2), txt, font=f, fill=fg); im.save(D + fn)
sign("SCHOOL", "sign_school.png", 1024, 220, "#ffffff", "#2f5fd0", 170)
sign("FRESH MART", "sign_mart.png", 1200, 220, "#ffffff", "#1f9a8a", 150)
sign("MATH", "sign_math.png", 600, 200, "#2c6b50", "#f5f2e6", 140)
print("ok")
