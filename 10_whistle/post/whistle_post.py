"""whistle_post.py: everything audio + captions for "In this town, it's ILLEGAL to whistle".
- SFX synthesized from ~/roblox-family-shorts/engine/audio_core.py defs (+ a few new ones: whistle note, rumble, giant bark)
- MYSTERY score (own, not the playful bed): detuned low drone on an intensity curve, glassy high tone, clock ticks under
  the clues, heartbeat under the dogs/shake, risers, HARD SILENCE on the reveal line, low hit + bark on "Walkies"
- one-word captions at the real word times, yellow key words
- VO + SFX + ducked score -> mix.wav at exactly -14 LUFS
usage: python whistle_post.py [nframes]"""
import json, os, re, subprocess, sys, wave, numpy as np
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SR = 48000; R = np.random.default_rng(23)
src = open(os.path.join((os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))), "vendor", "audio_core.py"), encoding="utf8").read().splitlines()
G = dict(np=np, butter=butter, sosfilt=sosfilt, SR=SR, R=R); exec("\n".join(src[7:119]), G)
t_, env, filt, sweep, thud, grains = G["t_"], G["env"], G["filt"], G["sweep"], G["thud"], G["grains"]
NF = int(sys.argv[1]) if len(sys.argv) > 1 else 1156
DUR = NF / 24; N = int(DUR * SR)
words = json.load(open(os.path.join(ROOT, "audio", "narration_words.json")))
def norm(x): x = np.asarray(x, float); return x / (np.max(np.abs(x)) + 1e-9)

# ------------------------------------------------------------------ sfx
def whistle_note(d=.6, f=1750):
    t = t_(d); fm = f * (1 + .012 * np.sin(2 * np.pi * 6 * t)) * (1 + .03 * np.minimum(1, t / .06))
    x = np.sin(2 * np.pi * np.cumsum(fm) / SR) + .12 * filt(R.standard_normal(len(t)), 1200, 4000)
    return x * env(len(t), .03, .12)
def rumble(d=2.0, grow=True):
    n = int(d * SR); x = filt(R.standard_normal(n), 20, 140) * 3 + .4 * filt(R.standard_normal(n), 140, 600)
    a = np.linspace(.25, 1, n) ** 1.5 if grow else np.ones(n)
    return x * a * (1 + .3 * np.sin(2 * np.pi * 7 * t_(d))) * env(n, .2, .3)
def rattle(d=1.0): return grains(d, int(d * 60), 1500, 7000, 60) * env(int(d * SR), .03, .2)
def creak(d=.35): t = t_(d); f = 380 + 160 * np.sin(np.pi * t / d); return filt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (R.random(len(t)) > .25), 300, 2500) * np.sin(np.pi * t / d)
def bell_ring(d=1.1):
    out = np.zeros(int(d * SR))
    for k in range(int(d / .07)):
        b = G["ding"](2100 + 30 * (k % 2), .12); i = int(k * .07 * SR); out[i:i + len(b)] += b[:len(out) - i]
    return out * env(len(out), .005, .2)
def sniff(d=.55):
    n = int(d * SR); x = filt(R.standard_normal(n), 200, 1400)
    return x * np.concatenate([np.sin(np.linspace(0, np.pi, n // 3)) ** 2] * 3 + [np.zeros(n - 3 * (n // 3))])
def big_sniff(): return np.concatenate([sniff(.5), np.zeros(int(.05 * SR)), sniff(.5)]) * 1.0 + .4 * rumble(1.05, False)
def glow(d=.7): t = t_(d); return (filt(R.standard_normal(len(t)), 1500, 7000) * .3 + np.sin(2 * np.pi * 120 * t) * .4) * np.linspace(0, 1, len(t)) * env(len(t), .1, .1)
def bark(f0=210, d=.32):
    t = t_(d); f = f0 * (1 + .5 * np.exp(-t * 14)) * np.exp(-t * .8)
    x = 2 * ((np.cumsum(f) / SR) % 1) - 1
    return filt(x, 60, 1600) * env(len(t), .005, .12) + .3 * filt(R.standard_normal(len(t)), 200, 2000) * np.exp(-t * 18)
def giant_bark():
    b = bark(95, .7); return filt(b, 30, 900) * 1.2 + .8 * np.pad(thud(45, .6), (0, max(0, len(b) - int(.6 * SR))))[:len(b)]
def crash():
    s = G["shatter"]() if "shatter" in G else grains(.6, 50, 800, 8000, 80)
    c = G["crack"](); n = max(len(s), len(c)); return np.pad(s, (0, n - len(s))) * .6 + np.pad(c, (0, n - len(c)))
def wag(): return G["whoosh"](.32, 180, 900)

S = {k: norm(v) for k, v in dict(
    whistle=whistle_note(), whistle2=whistle_note(.75, 1650), whistle3=whistle_note(.65, 1850), deep=G["deep"](3.0),
    rumble=rumble(6.5), bell=bell_ring(), sniff=sniff(), big_sniff=big_sniff(), glow=glow(), tick=G["tick"](),
    thud=thud(70, .3), step=G["step"](), creak=creak(), rattle=rattle(1.05), crack=G["crack"](), crash=crash(),
    wag=wag(), whoosh=G["whoosh"](), flap=G["flap"](), mug=np.concatenate([G["crunch"](), G["splat"]() * .6]),
    snore=G["snore"](1.1), bark=bark(), giant_bark=giant_bark(), gasp=G["gasp"](), heart=G["heart"](), freeze=G["freeze"](),
).items()}

ev = [('deep', 0.0, .55),
      ('glow', 4.85, .5), ('bell', 5.95, .55),
      ('flap', 8.3, .25),
      ('deep', 11.86, .5), ('deep', 12.5, .45), ('thud', 14.6, .55), ('deep', 14.75, .4),
      ('sniff', 17.25, .55),
      ('whistle', 20.05, .45), ('whistle2', 21.9, .65),
      ('freeze', 23.45, .35), ('thud', 24.42, .45), ('whoosh', 25.05, .3), ('whoosh', 25.4, .3),
      ('mug', 27.02, .7), ('rumble', 27.40, .95),
      ('creak', 28.75, .5), ('creak', 29.15, .5), ('creak', 29.55, .55), ('creak', 29.95, .55),
      ('rattle', 30.36, .7), ('gasp', 31.45, .45),
      ('crack', 33.90, .9), ('deep', 33.92, .8), ('flap', 34.85, .8), ('whoosh', 34.88, .6),
      ('big_sniff', 36.15, .8),
      ('wag', 38.15, .6), ('wag', 38.6, .6), ('wag', 39.1, .65), ('crash', 39.42, .95), ('wag', 39.65, .6), ('wag', 40.1, .6),
      ('thud', 40.28, .9), ('crack', 40.3, .6),
      ('deep', 42.24, .7), ('snore', 43.4, .45), ('snore', 44.5, .35),
      ('whistle3', 46.62, .6), ('giant_bark', 47.28, 1.0)]
for i, t in enumerate(np.arange(31.45, 32.95, .19)): ev.append(('step', t, .35))
trk = np.zeros(N + SR * 4)
for name, t, g in ev:
    s = S[name] * .8; i = int(t * SR); trk[i:i + len(s)] += s * g
trk = np.tanh(trk[:N] * 1.1) * .8

# ------------------------------------------------------------------ mystery score
tt = np.arange(N) / SR
CURVE = [(0, .40), (1.6, .45), (10.4, .5), (11.86, .62), (15.5, .62), (18.54, .45), (21.78, .55), (22.86, .72),
         (27.4, .85), (31.4, .92), (33.88, 1.0), (40.5, 1.0), (40.70, 0), (42.20, 0), (42.24, .55), (44.9, .55),
         (47.20, .95), (47.28, 1.0), (DUR, 0.9)]
I = np.interp(tt, [a for a, b in CURVE], [b for a, b in CURVE])
saw = lambda f: 2 * ((f * tt) % 1) - 1
root = 49.0                                                          # G1: low and uneasy
pad = sum(saw(root * m * (1 + d)) for m in (1, 1.5, 2, 2.38) for d in (-.003, 0, .0035)) / 12      # minor-ish (2.38 ~ m10th)
dark = filt(pad, 30, 170); bright = filt(pad, 40, 1100)
m = dark * (.5 + .5 * np.minimum(1, I * 2)) + bright * np.clip(I - .4, 0, 1) * 1.3
m += .07 * np.sin(2 * np.pi * root * 16 * tt + .8 * np.sin(2 * np.pi * .13 * tt)) * (.6 + .4 * np.sin(2 * np.pi * .21 * tt)) * np.minimum(1, I * 3)
def put(x, t, g):
    i = int(t * SR)
    if 0 <= i < N: m[i:i + len(x)] += x[:N - i] * g
BPM = 96; spb = 60 / BPM
for a, b in ((22.86, 27.4), (27.4, 33.88)):                                     # heartbeat on the beat, doubles in the shake
    for s0 in np.arange(a, b, spb * (2 if b < 27.5 else 1)): put(G["heart"](), s0, .6)

# ---- light mysterious bed: music-box celesta arpeggios + pizzicato bass, D minor, 96 bpm
mf = lambda n: 440 * 2 ** ((n - 69) / 12)
def celesta(f, d=1.3):
    t = t_(d); return (np.sin(2*np.pi*f*t) + .35*np.sin(2*np.pi*2*f*t)*np.exp(-t*6) + .18*np.sin(2*np.pi*4.02*f*t)*np.exp(-t*14)) * np.exp(-t*3.0) * env(len(t), .004, .25)
def pizz(f, d=.5):
    t = t_(d); return (np.sin(2*np.pi*f*t) + .4*np.sin(2*np.pi*2*f*t)*np.exp(-t*12) + .15*np.sin(2*np.pi*3*f*t)*np.exp(-t*20)) * np.exp(-t*7) * env(len(t), .003, .08)
CH = [(38, [62, 65, 69, 74]), (34, [62, 65, 70, 74]), (31, [62, 67, 70, 74]), (33, [61, 64, 69, 73])]   # Dm Bb Gm A(C# = the uneasy note)
MEL = {0: [(0, 81), (1.5, 77), (2, 76), (3, 74)], 2: [(0, 79), (1, 77), (1.5, 76), (2.5, 73), (3, 74)]}
SEC = [(0.0, 11.86, "arp"), (11.86, 18.54, "night"), (18.54, 27.4, "arp"), (27.4, 33.88, "tense"), (33.88, 40.66, "big"), (42.24, 47.2, "lull")]
bed = np.zeros(N + SR * 3)
def bput(x, t, gn):
    i = int(t * SR)
    if 0 <= i < N: bed[i:i + len(x)] += x[:len(bed) - i] * gn
for b in range(int(DUR / spb)):
    s = b * spb; bar, q = divmod(b, 4)
    md = next((m_ for a_, b_, m_ in SEC if a_ <= s < b_), None)
    if md is None: continue
    root_n, c = CH[bar % 4]
    if q in (0, 2) and md != "lull": bput(pizz(mf(root_n + (7 if q == 2 else 0))), s, .5 if md != "night" else .35)
    if md == "tense": bput(pizz(mf(root_n + 12)), s + spb / 2, .25)
    for e in (0, 1):
        n = c[(q * 2 + e) % 4] + (12 if md in ("big", "night", "lull") else 0)
        if md == "night" and e: continue
        if md == "lull" and (e or q % 2): continue
        bput(celesta(mf(n)), s + e * spb / 2, {"arp": .2, "night": .16, "tense": .18, "big": .24, "lull": .22}[md])
        if md == "big": bput(celesta(mf(n - 12)), s + e * spb / 2, .1)
    if q == 0 and md in ("arp", "big", "lull"):
        for off, n in MEL.get(bar % 4, []): bput(celesta(mf(n), 1.6), s + off * spb, .3)
for n in (50, 62, 65, 69, 74): bput(celesta(mf(n + 12), 2.5) if n > 50 else pizz(mf(n), 1.5), 47.28, .35)   # final Dm hit
bed = bed[:N] / np.max(np.abs(bed[:N]))
m = m / np.max(np.abs(m)) * .45                                                 # drone/heartbeat now sits under the bed
for a, b in ((31.6, 33.88), (45.2, 47.26)):                                     # risers into the lift and into "Walkies"
    n = int((b - a) * SR); q = filt(R.standard_normal(n), 300, 9000) * np.linspace(0, 1, n) ** 2.5 * .5 + .3 * sweep(110, 880, b - a)[:n] * np.linspace(0, 1, n) ** 2
    put(q, a, 1.0)
for t in (33.88, 47.28): put(G["deep"](2.5), t, .5)                            # low hits
m = m + bed
gate = np.convolve(np.minimum(1, I * 6), np.ones(1200) / 1200, "same")
gate[int(40.70 * SR):int(42.22 * SR)] = 0                                       # HARD silence on the reveal line
m *= gate
mus = m / np.max(np.abs(m))

# ------------------------------------------------------------------ mix
def rd(p):
    x = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(x, np.float32).astype(float)
vo = rd(os.path.join(ROOT, "audio", "narration.mp3")); vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
k = int(.06 * SR); g = np.convolve((np.abs(vo) > .02).astype(float), np.ones(k) / k, "same"); g = np.minimum(1, g * 3)
a = int(.15 * SR); g = np.convolve(g, np.ones(a) / a, "same")
music = mus * .85 * (1 - .5 * g)                                            # ~-6 dB under speech (user: louder bed), up in the gaps
fl = int(.03 * SR); music[-fl:] *= np.linspace(1, 0, fl)
mix = (vo + trk * .6 * (1 - .22 * g) + music) * .7
def save(n, x):
    o = wave.open(os.path.join(HERE, n), "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR)
    o.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()); o.close()
save("sfx.wav", trk); save("music.wav", music); save("mix_raw.wav", mix)
j = subprocess.run(["ffmpeg", "-i", os.path.join(HERE, "mix_raw.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
J = json.loads(j[j.rindex("{"):j.rindex("}") + 1])
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(HERE, "mix_raw.wav"), "-af",
                f"volume={-14 - float(J['input_i'])}dB,alimiter=limit=0.84:level=0:attack=3:release=60", "-ar", "48000", "-ac", "2",
                os.path.join(HERE, "mix.wav")], check=True)
for _ in range(2):                                                             # limiter eats loudness: measure + top up
    mm = subprocess.run(["ffmpeg", "-hide_banner", "-i", os.path.join(HERE, "mix.wav"), "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
    I2 = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", mm)[-1])
    if abs(I2 + 14) < .15: break
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(HERE, "mix.wav"), "-af", f"volume={-14 - I2}dB,alimiter=limit=0.89:level=0:attack=3:release=60",
                    os.path.join(HERE, "mix2.wav")], check=True); os.replace(os.path.join(HERE, "mix2.wav"), os.path.join(HERE, "mix.wav"))

# ------------------------------------------------------------------ captions
KEY = {"illegal", "whistle", "kettles", "glow", "bell", "birds", "hill", "warm", "up", "down", "wind", "food", "brother",
       "note", "dog", "sat", "coffee", "shake", "swings", "rattled", "moving", "ears", "nose", "tail", "tower", "sleeping", "walkies"}
def ts(x): return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "", "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: Cap,Segoe UI Black,96,&H00FFFFFF,&H00FFFFFF,&H00141414,&H64000000,-1,0,0,0,100,100,0,0,1,5,5,2,60,60,600,1", "",
       "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
BS = chr(92)
TAG = "{" + BS + "fscx80" + BS + "fscy80" + BS + "t(0,70," + BS + "fscx106" + BS + "fscy106)" + BS + "t(70,140," + BS + "fscx100" + BS + "fscy100)}"
YEL = "{" + BS + "c&H22D8FF&}"
END = DUR; prev_end = 0.0
for i, (wd, a, b) in enumerate(words):
    nxt = words[i + 1][1] if i + 1 < len(words) else END
    a = max(a, prev_end)
    e = nxt if nxt - b < 0.45 else b + 0.3
    if i == len(words) - 1: e = END
    e = max(e, a + 0.08)
    clean = re.sub(r"[^A-Za-z]", "", wd).lower()
    shown = wd.strip('"').rstrip(",.!?").strip('"')
    if clean == "walkies": shown = "WALKIES!"
    ass.append(f"Dialogue: 0,{ts(a)},{ts(e)},Cap,,0,0,0,,{TAG}{YEL if clean in KEY else ''}{shown}"); prev_end = e
open(os.path.join(HERE, "caps.ass"), "w", encoding="utf8").write("\n".join(ass) + "\n")
print(f"{len(ev)} sfx; {len(words)} caps; dur {DUR:.2f}s; raw mix {J['input_i']} -> final {I2:.2f} LUFS")
