"""court_post.py: audio + captions for "In this town, everyone gets invited out... except ME".
- spot SFX synthesized from ~/roblox-family-shorts/engine/audio_core.py defs (+ ball bounce, rim clang, sneaker squeak,
  crowd ooh/cheer, laugh, pen scratch) - no ambience beds
- UNDERDOG lo-fi score (A minor, 88 bpm), sectioned to the story: party bounce -> lonely night keys -> tension riser into
  "Again." -> driving montage beat -> hype game (impact on "sat down") -> party groove -> HOLLOW drop on "My name" ->
  cool half-time on "Losers practice" -> dark sting on "crossed him out"
- one-word captions at the real word times, yellow key words, last line in caps
- VO + SFX + ducked score -> mix.wav at -14 LUFS
usage: python court_post.py [nframes]"""
import json, os, re, subprocess, sys, wave, numpy as np
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SR = 48000; R = np.random.default_rng(31)
src = open(os.path.join((os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))), "vendor", "audio_core.py"), encoding="utf8").read().splitlines()
G = dict(np=np, butter=butter, sosfilt=sosfilt, SR=SR, R=R); exec("\n".join(src[7:119]), G)
t_, env, filt, sweep, thud, grains = G["t_"], G["env"], G["filt"], G["sweep"], G["thud"], G["grains"]
NF = int(sys.argv[1]) if len(sys.argv) > 1 else 1086
DUR = NF / 24; N = int(DUR * SR)
words = json.load(open(os.path.join(ROOT, "audio", "narration_words.json")))
def norm(x): x = np.asarray(x, float); return x / (np.max(np.abs(x)) + 1e-9)

# ------------------------------------------------------------------ sfx
def bounce(flat=False):
    d = .22 if flat else .3
    t = t_(d); f = 95 if flat else 140
    body = np.sin(2 * np.pi * np.cumsum(f * (1 + .6 * np.exp(-t * 40))) / SR) * np.exp(-t * (26 if flat else 14))
    slapn = filt(R.standard_normal(len(t)), 600, 4000) * np.exp(-t * 90) * (.3 if flat else .7)
    ring = .15 * np.sin(2 * np.pi * 520 * t) * np.exp(-t * 30) * (0 if flat else 1)
    return body + slapn + ring
def rim():
    t = t_(.9)
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in ((612, 1, 6), (1490, .5, 9), (2310, .35, 12), (3870, .2, 16)))
    return x + .5 * filt(R.standard_normal(len(t)), 800, 6000) * np.exp(-t * 60)
def sneaker():
    t = t_(.16); f = 2300 + 900 * np.sin(np.pi * t / .16)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + .5 * np.sin(2 * np.pi * 70 * t)) * env(len(t), .006, .05)
def crowd(d=1.6, ooh=False):
    n = int(d * SR); t = t_(d)
    if ooh:
        f = 260 + 60 * np.sin(np.pi * t / d)
        v = sum(filt(2 * ((np.cumsum(f * (1 + .02 * k)) / SR) % 1) - 1, 200, 1400) for k in range(-3, 4)) / 7
        return v * np.sin(np.pi * t / d) ** .7 + .3 * filt(R.standard_normal(n), 300, 2500) * np.sin(np.pi * t / d)
    c = G["cheer"](d); c = np.pad(c, (0, max(0, n - len(c))))[:n]
    return c * env(n, .08, .5) + .4 * filt(R.standard_normal(n), 400, 3500) * env(n, .1, .5)
def laugh(n=5, f=210):
    out = []
    for k in range(n):
        d = .11; t = t_(d); ff = f * (1.08 - .03 * k)
        v = filt(2 * ((np.cumsum(ff * (1 + .15 * np.sin(np.pi * t / d))) / SR) % 1) - 1, 150, 2600) * np.sin(np.pi * t / d)
        out += [v, np.zeros(int(.06 * SR))]
    return np.concatenate(out)
def pen(d=.3):
    t = t_(d); return filt(R.standard_normal(len(t)), 1800, 8000) * (.5 + .5 * np.abs(np.sin(2 * np.pi * 14 * t))) * env(len(t), .01, .05)
def squawk(): t = t_(.22); return filt(np.sign(np.sin(2 * np.pi * np.cumsum(1300 - 600 * t / .22) / SR)), 600, 4000) * env(len(t), .005, .08)
def wah(): t = t_(.6); f = 260 * np.exp(-t * .9); return filt(2 * ((np.cumsum(f) / SR) % 1) - 1, 150, 1800) * (.6 + .4 * np.sin(2 * np.pi * 5 * t)) * env(len(t), .03, .2)
def splash(): s = G["splat"](); w = G["whoosh"](.4, 300, 2000); n = max(len(s), len(w)); return np.pad(s, (0, n - len(s))) + .5 * np.pad(w, (0, n - len(w))) + .4 * np.pad(grains(.5, 40, 900, 7000, 50), (0, max(0, n - int(.5 * SR))))[:n]
def thunder(d=2.2): t = t_(d); return filt(R.standard_normal(len(t)), 25, 260) * (np.exp(-t * 1.6) + .5 * np.exp(-((t - .5) * 6) ** 2)) * env(len(t), .02, .6)
def whip(): return G["whoosh"](.18, 700, 3200)
def body(): return thud(60, .35) * 1.2 + .3 * np.pad(G["slap"](), (0, int(.26 * SR)))[:int(.35 * SR)]

S = {k: norm(v) for k, v in dict(
    bounce=bounce(), flat=bounce(True), rim=rim(), sneaker=sneaker(), cheer=crowd(1.8), cheer2=crowd(1.2), ooh=crowd(1.0, True),
    laugh=laugh(), pen=pen(), penlong=pen(.34), squawk=squawk(), wah=wah(), splash=splash(), thunder=thunder(), whip=whip(),
    body=body(), step=G["step"](), flap=G["flap"](), paper=G["paper"](.4), ding=G["ding"](1568, .5), horn=G["horn"](),
    deep=G["deep"](3.0), scratch=G["scratch"](), clap=G["slap"](), whoosh=G["whoosh"](), thud=thud(70, .3),
).items()}

ev = [('cheer2', 0.05, .28), ('horn', 0.6, .18),
      ('scratch', 1.78, .4),                                       # "Except me." - the party cuts out
      ('wah', 2.74, .45),                                          # "loser"
      ('ding', 3.34, .4),                                          # "So are you." points at us
      ('splash', 4.25, .5), ('paper', 4.96, .2), ('horn', 5.74, .3),
      ('whip', 6.9, .25), ('paper', 6.98, .3), ('whip', 7.2, .25), ('paper', 7.28, .3),
      ('flat', 11.91, .55), ('flat', 12.41, .5),
      ('whoosh', 13.04, .3), ('bounce', 13.4, .55), ('bounce', 13.7, .3),
      ('whoosh', 13.78, .35),
      ('whoosh', 14.36, .25), ('thud', 14.8, .55), ('squawk', 14.82, .55), ('flap', 14.86, .7),
      ('whip', 17.95, .3), ('flat', 18.55, .2),
      ('deep', 19.80, .7),                                         # "Again."
      ('whoosh', 20.42, .3), ('rim', 20.8, .55), ('whoosh', 21.12, .3), ('rim', 21.46, .5),
      ('thunder', 23.86, .55),
      ('sneaker', 24.82, .55), ('body', 25.06, .7), ('bounce', 24.9, .35),
      ('sneaker', 25.5, .4), ('deep', 25.9, .35),
      ('cheer', 26.45, .55),
      ('laugh', 29.62, .55), ('laugh', 30.1, .4),
      ('sneaker', 31.1, .5), ('sneaker', 31.25, .45), ('whip', 31.2, .35), ('body', 31.52, .8), ('deep', 31.82, .6),
      ('ooh', 31.6, .55), ('cheer', 31.95, .7), ('clap', 32.72, .9),
      ('cheer2', 33.35, .35), ('paper', 34.8, .5),
      ('deep', 35.26, .7),                                         # "My name" - hollow drop
      ('pen', 36.7, .5), ('pen', 36.95, .45), ('penlong', 37.3, .45),
      ('whip', 38.48, .2),
      ('cheer2', 40.25, .3), ('paper', 40.3, .25),
      ('whoosh', 42.36, .3), ('bounce', 42.78, .5), ('bounce', 43.05, .3),
      ('penlong', 43.14, .7), ('pen', 43.38, .5),
      ('deep', 43.70, .55)]
for t in np.arange(8.95, 11.6, .5): ev.append(('step', t, .25))
for t in (15.37, 15.79): ev.append(('bounce', t, .4))
for t in np.arange(18.95, 19.75, .33): ev.append(('step', t, .25))
for t in np.arange(21.77, 23.2, .42): ev.append(('bounce', t, .35))
for t in np.arange(23.3, 23.9, .21): ev.append(('step', t, .3))
for t in np.arange(24.08, 24.74, .36): ev.append(('bounce', t, .4))
for t in (30.98, 31.2, 31.44): ev.append(('bounce', t, .5))
for t in np.arange(33.4, 34.2, .33): ev.append(('step', t, .2))
for t in np.arange(41.45, 42.0, .33): ev.append(('step', t, .25))
for t in np.arange(43.93, DUR - .1, .46): ev.append(('bounce', t, .35))
trk = np.zeros(N + SR * 4)
for name, t, g in ev:
    s = S[name] * .8; i = int(t * SR)
    if i < N: trk[i:i + len(s)] += s[:len(trk) - i] * g
trk = np.tanh(trk[:N] * 1.1) * .8

# ------------------------------------------------------------------ underdog lo-fi score
BPM = 88; spb = 60 / BPM
mf = lambda n: 440 * 2 ** ((n - 69) / 12)
def keys(f, d=1.4, bright=1.0):                                   # Rhodes-ish: sine + bell partial + tremolo
    t = t_(d); x = np.sin(2 * np.pi * f * t) + .25 * bright * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 4) + .12 * bright * np.sin(2 * np.pi * 7.02 * f * t) * np.exp(-t * 18)
    return x * np.exp(-t * 1.6) * (1 + .18 * np.sin(2 * np.pi * 4.5 * t)) * env(len(t), .006, .3)
def bass(f, d=.6): t = t_(d); return (np.sin(2 * np.pi * f * t) + .2 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 2.5) * env(len(t), .005, .1)
def kick(): t = t_(.32); return np.sin(2 * np.pi * np.cumsum(48 + 110 * np.exp(-t * 30)) / SR) * np.exp(-t * 9)
def snare(): t = t_(.22); return (filt(R.standard_normal(len(t)), 1200, 7000) * np.exp(-t * 22) + .5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30))
def hat(o=False): d = .12 if o else .04; t = t_(d); return filt(R.standard_normal(len(t)), 6000, 12000) * np.exp(-t * (25 if o else 110))
def pluck(f, d=.35): t = t_(d); return (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 20)) * np.exp(-t * 9) * env(len(t), .002, .05)
CH = [(45, [57, 60, 64, 67, 71]), (41, [57, 60, 64, 65, 69]), (48, [55, 59, 60, 64, 67]), (40, [56, 59, 62, 64, 68])]   # Am9 Fmaj7 Cmaj7 E7
SEC = [(0.0, 1.78, "party"), (2.0, 4.0, "night"), (4.0, 8.82, "party"), (8.82, 15.16, "night"), (15.16, 19.80, "tense"), (19.80, 26.42, "drive"),
       (26.42, 33.28, "hype"), (33.28, 35.26, "party"), (35.26, 39.16, "hollow"), (39.16, 43.02, "half"), (43.02, DUR, "dark")]
GAIN = {"party": .9, "night": .7, "tense": .75, "drive": 1.0, "hype": 1.1, "hollow": .65, "half": .95, "dark": .8}
mus = np.zeros(N + SR * 4)
def put(x, t, g):
    i = int(t * SR)
    if 0 <= i < N: mus[i:i + len(x)] += x[:len(mus) - i] * g
for b in range(int(DUR / spb) + 1):
    s = b * spb; bar, q = divmod(b, 4)
    md = next((m_ for a_, b_, m_ in SEC if a_ <= s < b_), None)
    if md is None: continue
    rt, c = CH[bar % 4]; gg = GAIN[md]
    if md == "party":                                              # bouncy: plucks on 8ths, kick/snare light
        for e in (0, 1): put(pluck(mf(c[(q * 2 + e) % 5] + 12)), s + e * spb / 2, .22 * gg)
        if q in (0, 2): put(kick(), s, .55 * gg); put(bass(mf(rt)), s, .5 * gg)
        if q in (1, 3): put(snare(), s, .3 * gg)
        put(hat(), s + spb / 2, .18 * gg)
    elif md == "night":                                            # lonely: one soft chord per bar, no drums
        if q == 0:
            for n in c[:4]: put(keys(mf(n), 2.6, .6), s, .14 * gg)
            put(bass(mf(rt), 2.0), s, .35 * gg)
        if q == 2: put(keys(mf(c[4] + 12), 1.6, .5), s, .12 * gg)
    elif md == "tense":                                            # pulse on every beat, rising
        put(bass(mf(rt), .4), s, .45 * gg); put(keys(mf(c[q % 5] + 12), .5, .8), s, .1 * gg)
        if q in (0, 2): put(kick(), s, .3 * gg)
    elif md in ("drive", "hype"):                                  # full beat
        for n in c[:4]: put(keys(mf(n), spb * 1.9), s, (.07 if q in (0, 2) else .04) * gg)
        put(bass(mf(rt + (7 if q == 3 else 0))), s, .55 * gg)
        if q in (0, 2): put(kick(), s, .8 * gg)
        if q == 2 or (md == "hype" and q == 0): put(kick(), s + spb / 2, .45 * gg)
        if q in (1, 3): put(snare(), s, .55 * gg)
        for e in ((0, .5) if md == "drive" else (0, .25, .5, .75)): put(hat(e == .5), s + e * spb, .2 * gg)
        if md == "hype" and q == 0: put(keys(mf(c[4] + 24), .8, 1.2), s, .1 * gg)
    elif md == "hollow":                                           # drums gone, one low held chord
        if q == 0 and bar % 2 == 0:
            for n in (45, 57, 60, 64): put(keys(mf(n), 3.2, .3), s, .14 * gg)
    elif md == "half":                                             # cool half-time: kick on 1, snare on 3, lazy keys
        if q == 0: put(kick(), s, .8 * gg); put(bass(mf(rt), 1.2), s, .6 * gg)
        if q == 2: put(snare(), s, .55 * gg)
        if q in (0, 2):
            for n in c[:4]: put(keys(mf(n), 1.5, .7), s + .04, .07 * gg)
        put(hat(), s, .14 * gg); put(hat(), s + spb / 2, .1 * gg)
    elif md == "dark":
        if q == 0:
            for n in (45, 48, 51, 56): put(keys(mf(n), 2.6, .4), s, .13 * gg)
            put(bass(mf(33), 2.2), s, .6 * gg)
mus = mus[:N]
tt = np.arange(N) / SR
for a, b in ((17.9, 19.78), (25.6, 26.42)):                        # risers into "Again." and into the game
    n = int((b - a) * SR); q = filt(R.standard_normal(n), 400, 9000) * np.linspace(0, 1, n) ** 2.5 * .25 + .2 * sweep(150, 1200, b - a)[:n] * np.linspace(0, 1, n) ** 2
    put(q, a, 1.0)
for t, g in ((19.80, .5), (26.42, .45), (31.82, .6), (35.26, .55), (39.16, .4), (43.02, .5)): put(G["deep"](2.2), t, g)
put(G["scratch"](), 1.6, .35)                                      # needle off on "Except me."
mus[int(1.78 * SR):int(2.0 * SR)] *= np.linspace(1, 0.15, int(.22 * SR))
mus = mus / np.max(np.abs(mus))
fade = np.ones(N); fl = int(1.0 * SR); fade[-fl:] = np.linspace(1, .35, fl); mus *= fade

# ------------------------------------------------------------------ mix
def rd(p):
    x = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(x, np.float32).astype(float)
vo = rd(os.path.join(ROOT, "audio", "narration.mp3")); vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
k = int(.06 * SR); g = np.convolve((np.abs(vo) > .02).astype(float), np.ones(k) / k, "same"); g = np.minimum(1, g * 3)
a = int(.15 * SR); g = np.convolve(g, np.ones(a) / a, "same")
music = mus * .8 * (1 - .5 * g)                                    # ~-6 dB under speech, up in the gaps (user wants it audible)
music[-int(.03 * SR):] *= np.linspace(1, 0, int(.03 * SR))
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
for _ in range(3):                                                 # limiter eats loudness: measure + top up
    mm = subprocess.run(["ffmpeg", "-hide_banner", "-i", os.path.join(HERE, "mix.wav"), "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
    I2 = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", mm)[-1])
    if abs(I2 + 14) < .15: break
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(HERE, "mix.wav"), "-af", f"volume={-14 - I2}dB,alimiter=limit=0.89:level=0:attack=3:release=60",
                    os.path.join(HERE, "mix2.wav")], check=True); os.replace(os.path.join(HERE, "mix2.wav"), os.path.join(HERE, "mix.wav"))

# ------------------------------------------------------------------ captions
KEY = {"invited", "loser", "you", "jaylen", "jaylens", "court", "pigeon", "again", "rain", "thirty", "list", "handwriting", "practice", "crossed"}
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
    shown = wd.strip('"').rstrip(',.!?"').strip('"')
    key = clean in KEY
    if i >= len(words) - 6: shown = shown.upper()
    ass.append(f"Dialogue: 0,{ts(a)},{ts(e)},Cap,,0,0,0,,{TAG}{YEL if key else ''}{shown}"); prev_end = e
open(os.path.join(HERE, "caps.ass"), "w", encoding="utf8").write("\n".join(ass) + "\n")
print(f"{len(ev)} sfx; {len(words)} caps; dur {DUR:.2f}s; raw mix {J['input_i']} -> final {I2:.2f} LUFS")
