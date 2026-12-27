"""tex_chair.py: textures for "In this town, we always set one EXTRA chair" -> 17_chair/tex/*.png   (run with plain `python`, not `python -I`)"""
import os
from PIL import Image, ImageDraw, ImageFont
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex"); os.makedirs(D, exist_ok=True)


def font(names, size):
    """first font that exists: Windows fonts, then common Linux/macOS ones, then PIL's built-in."""
    for n in names:
        for d in ("C:/Windows/Fonts/", "/usr/share/fonts/truetype/dejavu/", "/Library/Fonts/", "/System/Library/Fonts/Supplemental/", ""):
            try: return ImageFont.truetype(d + n, size)
            except OSError: pass
    return ImageFont.load_default(size)


BLACK = lambda s: font(["seguibl.ttf", "DejaVuSans-Bold.ttf", "Arial Black.ttf"], s)
HAND = lambda s: font(["segoeprb.ttf", "Comic Sans MS.ttf", "DejaVuSans-Bold.ttf"], s)


def ctext(d, W, y, t, f, fill):
    w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill=fill)


# EXAMPLE: the lawn sign used by world_chair.sign() -- replace with this film's signs, plaques, labels, cards
W, H = 1000, 600
im = Image.new("RGBA", (W, H), (244, 238, 222, 255)); d = ImageDraw.Draw(im)
d.rectangle((14, 14, W - 15, H - 15), outline=(60, 40, 25, 255), width=10)
ctext(d, W, 150, "WELCOME TO", BLACK(90), (60, 40, 25, 255))
ctext(d, W, 290, "OUR TOWN", BLACK(150), (200, 40, 40, 255))
im.save(os.path.join(D, "sign.png"))
print("textures ->", D)
