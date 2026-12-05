# python sheet_my.py <qa_dir> : contact sheets, 4 shots (x3 stills) per row, 12 shots per sheet
import sys, os, glob, json
from PIL import Image, ImageDraw
D = sys.argv[1]; fs = sorted(glob.glob(D + "/s*_f*.png"))
shots = {}
for f in fs: shots.setdefault(int(os.path.basename(f)[1:3]), []).append(f)
W, H = 180, 320; per = 12; keys = sorted(shots)
for k in range(0, len(keys), per):
    ks = keys[k:k + per]; rows = (len(ks) + 3) // 4
    im = Image.new("RGB", (4 * 3 * W + 3 * 10, rows * (H + 18)), (30, 30, 30)); d = ImageDraw.Draw(im)
    for j, s in enumerate(ks):
        r, c = j // 4, j % 4
        for q, f in enumerate(shots[s][:3]):
            t = Image.open(f).convert("RGB").resize((W, H)); x = c * (3 * W + 10) + q * W; y = r * (H + 18) + 18
            im.paste(t, (x, y))
        d.text((c * (3 * W + 10) + 4, r * (H + 18) + 3), f"shot {s:02d}  f{os.path.basename(shots[s][0])[5:9]}", fill=(255, 255, 0))
    im.save(f"{D}/sheet_{k // per}.jpg", quality=88)
print("ok")
