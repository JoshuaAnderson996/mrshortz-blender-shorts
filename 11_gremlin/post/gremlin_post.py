"""gremlin_post.py: everything audio + captions for "In this town, only my brother and I can see the GREMLIN".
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
NF = int(sys.argv[1]) if len(sys.argv) > 1 else 1184
DUR = NF / 24; N = int(DUR * SR)
words = json.load(open(os.path.join(ROOT, "audio", "narration_words.json")))
def norm(x): x = np.asarray(x, float); return x / (np.max(np.abs(x)) + 1e-9)

# helper sfx from the whistle film
def rumble(d=2.0, grow=True):
    n = int(d * SR); x = filt(R.standard_normal(n), 20, 140) * 3 + .4 * filt(R.standard_normal(n), 140, 600)
    a = np.linspace(.25, 1, n) ** 1.5 if grow else np.ones(n)
    return x * a * (1 + .3 * np.sin(2 * np.pi * 7 * t_(d))) * env(n, .2, .3)
def rattle(d=1.0): return grains(d, int(d * 60), 1500, 7000, 60) * env(int(d * SR), .03, .2)
def creak(d=.35): t = t_(d); f = 380 + 160 * np.sin(np.pi * t / d); return filt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (R.random(len(t)) > .25), 300, 2500) * np.sin(np.pi * t / d)
def crash():
    s = G["shatter"]() if "shatter" in G else grains(.6, 50, 800, 8000, 80)
    c = G["crack"](); n = max(len(s), len(c)); return np.pad(s, (0, n - len(s))) * .6 + np.pad(c, (0, n - len(c)))

# ------------------------------------------------------------------ sfx
def giggle(n=5, f=1100):
    out = []
    for k in range(n):
        d = .055 + .01 * (k % 2); out += [sweep(f * (1 + .08 * k), f * (1.35 + .08 * k), d) * env(int(d * SR), .003, .02), np.zeros(int(.035 * SR))]
    return np.concatenate(out)
def gstep(): return thud(210, .07) * .8 + .2 * filt(R.standard_normal(int(.07 * SR)), 2000, 6000) * np.exp(-t_(.07) * 60)
def clink(f=2600): return G["ding"](f, .25) * .6
def metal_bend(d=.7):
    t = t_(d); f = 160 + 90 * np.sin(np.pi * t / d) + 40 * np.sin(2 * np.pi * 13 * t)
    x = filt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (R.random(len(t)) > .2), 120, 1800)
    g = grains(d, 16, 300, 3000, 40); n = min(len(x), len(g))
    return x[:n] * np.sin(np.pi * t[:n] / d) + .4 * g[:n]
def clang():
    a, b, c = G["ding"](420, .9) * .7, G["ding"](611, .7) * .4, thud(90, .3)
    out = np.zeros(max(len(a), len(b), len(c))); out[:len(a)] += a; out[:len(b)] += b; out[:len(c)] += c; return out
def scrape(d=.8): t = t_(d); return filt(R.standard_normal(len(t)), 400, 3500) * (.6 + .4 * np.sin(2 * np.pi * 9 * t)) * env(len(t), .05, .1)
def groan(d=.9):
    t = t_(d); f = 70 * (1 + .25 * np.sin(np.pi * t / d)); x = filt(2 * ((np.cumsum(f) / SR) % 1) - 1, 40, 700)
    c = creak(d); n = min(len(x), len(c))
    return x[:n] * env(n, .1, .2) + .3 * c[:n]
def hollow(f=92):
    t = t_(1.6); return (np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 2.02 * t) * np.exp(-t * 2) + .4 * np.sin(2 * np.pi * f * 3.1 * t) * np.exp(-t * 3)) * np.exp(-t * 2.2) * env(len(t), .002, .3)
def pencil(): t = t_(.18); return filt(R.standard_normal(len(t)), 1500, 7000) * np.abs(np.sin(2 * np.pi * 11 * t)) * env(len(t), .005, .04)
def rip(d=.9):
    g = grains(d, int(d * 110), 700, 9000, 90); n = len(g)
    x = g + .5 * filt(R.standard_normal(n), 500, 5000) * (R.random(n) > .6)
    return x * np.linspace(.4, 1, n) * env(n, .02, .1)
def paper_fall(d=1.2):
    t = t_(d); w = G["whoosh"](d, 120, 600); n = min(len(t), len(w))
    return (filt(R.standard_normal(len(t)), 150, 2200) * (.5 + .5 * np.abs(np.sin(2 * np.pi * 3.2 * t))) * env(len(t), .15, .3))[:n] + .5 * w[:n]
def clunk():
    x = thud(65, .45) * 1.2; c = G["crack"]()[:int(.12 * SR)] * .25; x[:len(c)] += c[:len(x)]; return x
def neck():
    c = creak(.22) * .7; w = G["whoosh"](.18, 300, 1400) * .5; out = np.zeros(max(len(c), len(w))); out[:len(c)] += c; out[:len(w)] += w; return out
def wobble(): t = t_(.5); return filt(R.standard_normal(len(t)), 120, 900) * np.abs(np.sin(2 * np.pi * 7 * t)) * env(len(t), .01, .2)

S = {k: norm(v) for k, v in dict(
    deep=G["deep"](3.0), giggle=giggle(), giggle2=giggle(4, 1350), gstep=gstep(), step=G["step"](), clink=clink(), clink2=clink(3100),
    whoosh=G["whoosh"](), bend=metal_bend(), clang=clang(), creak=creak(), crack=G["crack"](), thud=thud(70, .3), scrape=scrape(),
    wind=G["whoosh"](.55, 200, 900), kick=thud(120, .18), groan=groan(1.0), crash=crash(), rumble=rumble(2.0), hollow=hollow(),
    hollow2=hollow(70), pencil=pencil(), freeze=G["freeze"](), tick=G["tick"](), rip=rip(.7), riplong=rip(1.0), fall=paper_fall(1.2),
    clunk=clunk(), neck=neck(), wobble=wobble(), gasp=G["gasp"](), heart=G["heart"](), flap=G["flap"](),
).items()}

ev = [('deep', 0.0, .5), ('giggle', 1.62, .45), ('giggle2', 4.05, .35),
      ('clink', 4.92, .3), ('clink2', 5.18, .25), ('clink', 5.42, .3),
      ('whoosh', 6.0, .3), ('bend', 6.22, .6), ('clang', 6.84, .55), ('giggle', 7.05, .3),
      ('creak', 8.1, .35), ('creak', 8.38, .35), ('crack', 8.72, .7), ('thud', 8.96, .5), ('scrape', 9.05, .35),
      ('wind', 10.5, .45),
      ('kick', 11.22, .7), ('groan', 11.35, .55), ('crash', 12.1, .9), ('rumble', 12.1, .6),
      ('hollow', 12.44, .6), ('hollow2', 12.92, .5),
      ('pencil', 16.62, .35), ('pencil', 16.86, .35), ('pencil', 17.4, .6),
      ('freeze', 20.52, .3),
      ('deep', 23.42, .55), ('whoosh', 25.9, .25),
      ('neck', 27.62, .55), ('neck', 27.7, .45), ('neck', 27.78, .4), ('gasp', 29.14, .35),
      ('creak', 28.62, .45), ('giggle2', 28.85, .35),
      ('rip', 34.25, .55), ('riplong', 34.62, .85), ('fall', 35.30, .9), ('thud', 36.32, .6), ('deep', 36.36, .6),
      ('freeze', 39.6, .25), ('wobble', 41.0, .45),
      ('scrape', 43.4, .3), ('pencil', 43.5, .3), ('pencil', 43.8, .3),
      ('pencil', 45.6, .35), ('pencil', 45.9, .35), ('creak', 47.55, .4), ('giggle', 48.45, .45), ('clunk', 48.98, .9)]
for t in (44.46, 44.56, 44.66, 44.76, 44.84, 44.90): ev.append(('clunk', t, .75))
for t in np.arange(2.36, 3.35, .125): ev.append(('gstep', t, .3))
for t in np.arange(7.34, 8.0, .33): ev.append(('step', t, .3))
for t in np.arange(13.44, 13.96, .33): ev.append(('step', t, .3))
for t in np.arange(14.8, 16.45, .125): ev.append(('gstep', t, .28))
for t in np.arange(23.45, 24.95, .125): ev.append(('gstep', t, .2))
for t in np.arange(32.22, 33.5, .17): ev.append(('tick', t, .5))
for t in np.arange(43.3, 44.35, .125): ev.append(('gstep', t, .22))
trk = np.zeros(N + SR * 4)
for name, t, g in ev:
    s = S[name] * .8; i = int(t * SR); trk[i:i + len(s)] += s[:len(trk) - i] * g
trk = np.tanh(trk[:N] * 1.1) * .8

# ------------------------------------------------------------------ mystery score
tt = np.arange(N) / SR
SIL0, SIL1 = 39.50, 42.26                                                       # hard silence on the reveal line
CURVE = [(0, .40), (2.3, .45), (10.9, .55), (12.3, .62), (14.8, .5), (23.42, .62), (27.44, .8), (32.2, .9), (34.6, 1.0),
         (39.4, 1.0), (SIL0, 0), (SIL1, 0), (42.28, .55), (47.0, .7), (48.9, .95), (48.98, 1.0), (DUR, .9)]
I = np.interp(tt, [a for a, b in CURVE], [b for a, b in CURVE])
saw = lambda f: 2 * ((f * tt) % 1) - 1
root = 49.0
pad = sum(saw(root * m * (1 + d)) for m in (1, 1.5, 2, 2.38) for d in (-.003, 0, .0035)) / 12
dark = filt(pad, 30, 170); bright = filt(pad, 40, 1100)
m = dark * (.5 + .5 * np.minimum(1, I * 2)) + bright * np.clip(I - .4, 0, 1) * 1.3
m += .07 * np.sin(2 * np.pi * root * 16 * tt + .8 * np.sin(2 * np.pi * .13 * tt)) * (.6 + .4 * np.sin(2 * np.pi * .21 * tt)) * np.minimum(1, I * 3)
def put(x, t, g):
    i = int(t * SR)
    if 0 <= i < N: m[i:i + len(x)] += x[:N - i] * g
BPM = 96; spb = 60 / BPM
for a, b in ((23.42, 27.44), (27.44, 32.2)):
    for s0 in np.arange(a, b, spb * (2 if b < 27.5 else 1)): put(G["heart"](), s0, .6)
for s0 in np.arange(15.7, 23.4, spb): put(G["tick"](), s0, .8)                  # clock ticks under the clues

# ---- light mysterious bed: music-box celesta arpeggios + pizzicato bass, D minor, 96 bpm
mf = lambda n: 440 * 2 ** ((n - 69) / 12)
def celesta(f, d=1.3):
    t = t_(d); return (np.sin(2*np.pi*f*t) + .35*np.sin(2*np.pi*2*f*t)*np.exp(-t*6) + .18*np.sin(2*np.pi*4.02*f*t)*np.exp(-t*14)) * np.exp(-t*3.0) * env(len(t), .004, .25)
def pizz(f, d=.5):
    t = t_(d); return (np.sin(2*np.pi*f*t) + .4*np.sin(2*np.pi*2*f*t)*np.exp(-t*12) + .15*np.sin(2*np.pi*3*f*t)*np.exp(-t*20)) * np.exp(-t*7) * env(len(t), .003, .08)
CH = [(38, [62, 65, 69, 74]), (34, [62, 65, 70, 74]), (31, [62, 67, 70, 74]), (33, [61, 64, 69, 73])]
MEL = {0: [(0, 81), (1.5, 77), (2, 76), (3, 74)], 2: [(0, 79), (1, 77), (1.5, 76), (2.5, 73), (3, 74)]}
SEC = [(0.0, 14.78, "arp"), (14.78, 23.42, "night"), (23.42, 32.2, "tense"), (32.2, 39.45, "big"), (42.28, 48.9, "lull")]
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
for n in (50, 62, 65, 69, 74): bput(celesta(mf(n + 12), 2.5) if n > 50 else pizz(mf(n), 1.5), 48.98, .35)   # final Dm hit with the lamp
bed = bed[:N] / np.max(np.abs(bed[:N]))
m = m / np.max(np.abs(m)) * .45
for a, b in ((30.6, 32.2), (33.9, 35.26), (47.4, 48.98)):
    n = int((b - a) * SR); q = filt(R.standard_normal(n), 300, 9000) * np.linspace(0, 1, n) ** 2.5 * .5 + .3 * sweep(110, 880, b - a)[:n] * np.linspace(0, 1, n) ** 2
    put(q, a, 1.0)
for t in (35.26, 48.98): put(G["deep"](2.5), t, .5)
m = m + bed
gate = np.convolve(np.minimum(1, I * 6), np.ones(1200) / 1200, "same")
gate[int(SIL0 * SR):int(SIL1 * SR)] = 0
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
KEY = {"gremlin", "kneehigh", "grey", "tools", "stop", "swings", "wind", "hollow", "random", "clipboard", "same", "pigeons",
       "friday", "look", "head", "us", "sky", "paper", "dark", "shelves", "real", "set", "crew", "over", "characters", "next", "town"}
def ts(x): return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "", "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: Cap,Segoe UI Black,96,&H00FFFFFF,&H00FFFFFF,&H00141414,&H64000000,-1,0,0,0,100,100,0,0,1,5,5,2,60,60,600,1", "",
       "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
BS = chr(92)
TAG = "{" + BS + "fscx80" + BS + "fscy80" + BS + "t(0,70," + BS + "fscx106" + BS + "fscy106)" + BS + "t(70,140," + BS + "fscx100" + BS + "fscy100)}"
YEL = "{" + BS + "c&H22D8FF&}"
END = DUR; prev_end = 0.0; first_town = True
for i, (wd, a, b) in enumerate(words):
    nxt = words[i + 1][1] if i + 1 < len(words) else END
    a = max(a, prev_end)
    e = nxt if nxt - b < 0.45 else b + 0.3
    if i == len(words) - 1: e = END
    e = max(e, a + 0.08)
    clean = re.sub(r"[^A-Za-z]", "", wd).lower()
    shown = wd.strip('"').rstrip(',.!?"').strip('"')
    key = clean in KEY
    if clean == "town" and first_town: key = False; first_town = False
    if i >= len(words) - 4: shown = shown.upper()
    ass.append(f"Dialogue: 0,{ts(a)},{ts(e)},Cap,,0,0,0,,{TAG}{YEL if key else ''}{shown}"); prev_end = e
open(os.path.join(HERE, "caps.ass"), "w", encoding="utf8").write("\n".join(ass) + "\n")
print(f"{len(ev)} sfx; {len(words)} caps; dur {DUR:.2f}s; raw mix {J['input_i']} -> final {I2:.2f} LUFS")
