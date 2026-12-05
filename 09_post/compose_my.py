"""compose_my.py: reference compose.py retimed to MY narration (03_audio/narration_words.json).
- sfx_lib: synthesized from ~/roblox-family-shorts/engine/audio_core.py (own SFX, no downloads)
- SFX events: reference times pushed through the same warp() the animation uses
- captions: one word per event at the REAL word times (whisper+script force-align), yellow key words
Writes 09_post/sfx.wav and 09_post/caps.ass."""
import json, os, re, sys, wave, numpy as np
from scipy.signal import butter, sosfilt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "09_post")
SR = 48000; R = np.random.default_rng(7)
src = open(os.path.join((os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))), "vendor", "audio_core.py"), encoding="utf8").read().splitlines()
lib = "\n".join(src[7:119])            # the synth defs only (t_ .. slide)
G = dict(np=np, butter=butter, sosfilt=sosfilt, SR=SR, R=R); exec(lib, G)

def norm(x): x = np.asarray(x, float); return x / (np.max(np.abs(x)) + 1e-9)
t_, sweep, env, filt = G["t_"], G["sweep"], G["env"], G["filt"]
def twinkle():
    out = np.zeros(int(.6 * SR))
    for k, f in enumerate((1760, 2349, 2637, 3136)):
        d = G["ding"](f, .45) * .6; i = int(k * .06 * SR); out[i:i + len(d)] += d[:len(out) - i]
    return out
def rise(d=.6): return sweep(300, 1400, d) * env(int(d * SR), .3, .05) * .7 + G["grains"](d, 40, 2000, 8000, 30) * np.linspace(0, 1, int(d * SR)) * .5
def water(d=.5):
    x = np.zeros(int(d * SR))
    for k in range(9):
        b = sweep(600 + R.random() * 900, 1800 + R.random() * 1200, .05) * env(int(.05 * SR), .002, .03); i = int(R.random() * (d - .06) * SR); x[i:i + len(b)] += b
    return x + filt(R.standard_normal(len(x)), 1500, 6000) * .15 * env(len(x), .05, .2)
def siren(d=1.2): t = t_(d); f = 700 + 300 * np.sin(2 * np.pi * 1.6 * t); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), .05, .3)
def ticks(d=.9):
    x = np.zeros(int(d * SR))
    for k in range(int(d / .25)): tk = G["tick"](); i = int(k * .25 * SR); x[i:i + len(tk)] += tk
    return x
S = {k: norm(v) for k, v in dict(whoosh=G["whoosh"](), boing=G["boing"](), twinkle=twinkle(), pop=G["pop"](), chime=G["ding"](),
     rise=rise(), water=water(), impact=G["thud"](60, .5), gasp=G["gasp"](), siren=siren(), snore=G["snore"](1.0),
     ticks=ticks()).items()}
np.save(os.path.join(OUT, "sfx_lib.npy"), S, allow_pickle=True)

# warp: reference time -> my narration time (same anchors as my_overrides.py)
ov = open(os.path.join(ROOT, "08_sister_blender", "scripts", "my_overrides.py"), encoding="utf8").read()
WARP = eval(re.search(r"WARP = (\[.*?\])\n", ov, re.S).group(1))
def warp(t):
    for (a0, b0), (a1, b1) in zip(WARP, WARP[1:]):
        if t <= a1: return b0 + (t - a0) * (b1 - b0) / (a1 - a0) if a1 > a0 else b0
    return WARP[-1][1] + t - WARP[-1][0]

SCENE_CUTS = [5.20, 8.25, 12.15, 20.47, 26.29, 32.25, 40.34, 45.59]
COPIES = [2.95, 5.55, 8.6, 14.45, 20.9, 29.0, 35.75, 41.9]
ev = [('whoosh', c - 0.22, 0.7) for c in SCENE_CUTS]
for t in COPIES: ev += [('boing', t - 0.04, 0.55), ('twinkle', t + 0.05, 0.6)]
ev += [('water', 5.25, 0.55), ('water', 6.0, 0.45), ('chime', 7.0, 0.8), ('pop', 7.45, 0.6),
       ('rise', 9.7, 0.6), ('chime', 10.75, 0.7), ('pop', 11.0, 0.9),
       ('whoosh', 13.0, 0.6), ('impact', 15.15, 0.9), ('pop', 17.05, 0.8), ('gasp', 17.15, 0.5),
       ('whoosh', 21.95, 0.8), ('rise', 22.1, 0.6), ('impact', 24.1, 0.8), ('siren', 25.2, 0.7),
       ('pop', 29.95, 0.9), ('pop', 30.6, 0.9), ('impact', 31.15, 0.8),
       ('impact', 32.3, 0.8), ('gasp', 34.0, 0.7), ('whoosh', 37.95, 0.9), ('chime', 39.35, 0.9),
       ('snore', 42.75, 0.9), ('snore', 44.4, 0.8), ('ticks', 44.35, 0.8), ('boing', 47.45, 0.6), ('pop', 48.05, 0.7)]
words = json.load(open(os.path.join(ROOT, "03_audio", "narration_words.json")))
END = words[-1][2] + 0.4
N = int(SR * END); trk = np.zeros(N)
for name, t, g in ev:
    s = S[name] * 0.8; i = max(0, int(warp(t) * SR)); e = min(N, i + len(s)); trk[i:e] += s[:e - i] * g
trk = np.tanh(trk * 1.1) * 0.8
w = wave.open(os.path.join(OUT, "sfx.wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((trk * 32767).astype(np.int16).tobytes()); w.close()

KEY = {"dad", "teacher", "bully", "pigeon", "coach", "robber", "robbers", "grandma", "him", "detention", "hoodie", "trash",
       "grader", "nap", "hours", "two", "cop", "next", "faster", "cried", "fly", "roof", "chips", "bench", "board", "sink", "anyone", "ten"}
FONT = sys.argv[1] if len(sys.argv) > 1 else "Segoe UI Black"
def ts(x): return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "", "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       f"Style: Cap,{FONT},96,&H00FFFFFF,&H00FFFFFF,&H00141414,&H64000000,-1,0,0,0,100,100,0,0,1,5,5,2,60,60,600,1", "",
       "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
prev_end = 0.0
TAG = "{" + chr(92) + "fscx80" + chr(92) + "fscy80" + chr(92) + "t(0,70," + chr(92) + "fscx106" + chr(92) + "fscy106)" + chr(92) + "t(70,140," + chr(92) + "fscx100" + chr(92) + "fscy100)}"
YEL = "{" + chr(92) + "c&H22D8FF&}"
for i, (wd, a, b) in enumerate(words):
    nxt = words[i + 1][1] if i + 1 < len(words) else END
    a = max(a, prev_end); prev_end = None
    e = nxt if nxt - b < 0.45 else b + 0.3          # hold the word through short gaps
    e = max(e, a + 0.08)
    clean = re.sub(r"[^A-Za-z]", "", wd).lower()
    shown = wd.strip('"').rstrip(",.!?").replace("...", "").strip('"')
    col = YEL if clean in KEY else ""
    ass.append(f"Dialogue: 0,{ts(a)},{ts(e)},Cap,,0,0,0,,{TAG}{col}{shown}"); prev_end = e
open(os.path.join(OUT, "caps.ass"), "w", encoding="utf8").write("\n".join(ass) + "\n")
print(len(ev), "sfx;", len(words), "words; end", round(END, 2), "s; font", FONT)
