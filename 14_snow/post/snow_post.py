"""snow_post.py (built from paw_post.py): audio + captions for "In this town, nobody makes WISHES" (the monkey paw).
- spot SFX synthesized from ~/roblox-family-shorts/engine/audio_core.py defs (+ candle puff, star twinkle, cloud rain, shop bell,
  banana chomp, bone-crack finger curls, float hum, snore, school bell, magic sweep, poof, monkey hoots, click, wink ding)
  - no ambience beds
- SNEAKY MYSTERY-COMEDY score (D minor, 100 bpm), sectioned to the story: pizzicato sneak -> creepy celesta + drone in the junk shop
  (sting on "Just wrong") -> shimmer under each wish -> bone-crack sting on every curl -> bouncy tuba gag groove for the wrong
  results -> bright major "normal" -> magic swell on "undone" -> hollow drop -> reveal hit + the sneak returns, now cheeky
- one-word captions at the real word times, yellow key words, last line in caps
- VO + SFX + ducked score -> mix.wav at -14 LUFS
usage: python paw_post.py [nframes]"""
import json, os, re, subprocess, sys, wave, numpy as np
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SR = 48000; R = np.random.default_rng(41)
src = open(os.path.join((os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))), "vendor", "audio_core.py"), encoding="utf8").read().splitlines()
G = dict(np=np, butter=butter, sosfilt=sosfilt, SR=SR, R=R); exec("\n".join(src[7:119]), G)
t_, env, filt, sweep, thud, grains = G["t_"], G["env"], G["filt"], G["sweep"], G["thud"], G["grains"]
NF = int(sys.argv[1]) if len(sys.argv) > 1 else 922
DUR = NF / 24; N = int(DUR * SR)
words = json.load(open(os.path.join(ROOT, "audio", "narration_words.json")))
def norm(x): x = np.asarray(x, float); return x / (np.max(np.abs(x)) + 1e-9)

# ------------------------------------------------------------------ sfx
def puff(): t = t_(.22); return filt(R.standard_normal(len(t)), 120, 1400) * env(len(t), .01, .15)
def bell(f, d=1.2, k=3.0):
    t = t_(d); return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * k * m ** .5) for m, a in ((1, 1), (2.76, .45), (5.4, .25), (8.93, .12)))
def twinkle(): return np.concatenate([np.pad(bell(f, .5, 6), (0, 0))[:int(.09 * SR)] for f in (2093, 2637, 3136, 4186)] + [bell(5274, .6, 5)])
def rain(d=1.4):
    n = int(d * SR); x = np.zeros(n)
    for _ in range(int(d * 90)):
        i = R.integers(0, n - 800); f = R.uniform(2500, 7000); t = t_(.012)
        x[i:i + len(t)] += np.sin(2 * np.pi * f * t) * np.exp(-t * 400) * R.uniform(.3, 1)
    return filt(x, 1200, 9000) * env(n, .1, .2)
def chomp(): t = t_(.12); return filt(R.standard_normal(len(t)), 300, 3000) * np.exp(-t * 40) + .5 * np.pad(thud(120, .1), (0, len(t)))[:len(t)]
def crack():
    n = int(.35 * SR); x = np.zeros(n)
    for k in range(5):
        i = int((k * .018 + R.uniform(0, .006)) * SR); t = t_(.01)
        x[i:i + len(t)] += filt(R.standard_normal(len(t)), 1500, 9000) * np.exp(-t * 600) * (1 - k * .15)
    return x + .8 * np.pad(thud(55, .3), (0, n))[:n]
def creak(d=.6):
    t = t_(d); f = 140 + 40 * np.sin(2 * np.pi * 1.3 * t)
    pulses = (np.sin(2 * np.pi * np.cumsum(f) / SR) > .97).astype(float)
    return filt(pulses, 300, 3000) * env(len(t), .05, .2)
def hum(d=2.0): t = t_(d); return (np.sin(2 * np.pi * 220 * t + 2 * np.sin(2 * np.pi * 5 * t)) + .4 * np.sin(2 * np.pi * 440 * t)) * env(len(t), .2, .4)
def snore(d=.9): t = t_(d); return filt(R.standard_normal(len(t)), 80, 700) * np.sin(np.pi * t / d) ** 2 * (1 + .6 * np.sin(2 * np.pi * 32 * t)) + .3 * np.sin(2 * np.pi * 70 * t) * np.sin(np.pi * t / d)
def school_bell(d=1.0): t = t_(d); return bell(1180, d, 1.0) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 18 * t))) * env(len(t), .005, .2)
def magic(d=1.6):
    t = t_(d); x = sum(np.sin(2 * np.pi * f * (1 + .5 * t / d) * t) for f in (523, 659, 784, 1047)) / 4
    return x * np.sin(np.pi * t / d) + .4 * G["whoosh"](d, 300, 4000)[:len(t)]
def poof(): t = t_(.5); return filt(R.standard_normal(len(t)), 200, 3000) * env(len(t), .005, .4) + .6 * np.pad(thud(90, .25), (0, len(t)))[:len(t)]
def hoots():
    out = []
    for k, (a, b) in enumerate(((420, 620), (460, 680), (520, 980), (560, 1100))):
        d = .16 if k < 2 else .22; t = t_(d); f = np.linspace(a, b, len(t))
        v = (np.sin(2 * np.pi * np.cumsum(f) / SR) + .3 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * t / d) * (1 + .2 * np.sin(2 * np.pi * 30 * t))
        out += [v, np.zeros(int(.05 * SR))]
    return np.concatenate(out)
def click(): t = t_(.06); return (np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 300) + filt(R.standard_normal(len(t)), 2000, 9000) * np.exp(-t * 500))
def wah(): t = t_(.7); f = 240 * np.exp(-t * .9); return filt(2 * ((np.cumsum(f) / SR) % 1) - 1, 150, 1800) * (.6 + .4 * np.sin(2 * np.pi * 5 * t)) * env(len(t), .03, .2)
def laugh(n=5, f=260):
    out = []
    for k in range(n):
        d = .1; t = t_(d); ff = f * (1.08 - .03 * k)
        out += [filt(2 * ((np.cumsum(ff * (1 + .15 * np.sin(np.pi * t / d))) / SR) % 1) - 1, 150, 2600) * np.sin(np.pi * t / d), np.zeros(int(.05 * SR))]
    return np.concatenate(out)
def squelch(): t = t_(.14); return filt(R.standard_normal(len(t)), 300, 2500) * np.exp(-t * 30) * (1 + np.sin(2 * np.pi * 40 * t))

S = {k: norm(v) for k, v in dict(
    puff=puff(), twinkle=twinkle(), rain=rain(), chomp=chomp(), crack=crack(), creak=creak(), hum=hum(), snore=snore(),
    sbell=school_bell(), magic=magic(), poof=poof(), hoots=hoots(), click=click(), wah=wah(), laugh=laugh(), squelch=squelch(),
    shop=np.concatenate([bell(1568, .35, 5)[:int(.14 * SR)], bell(1318, 1.0, 4)]), wink=bell(2637, .7, 5), till=bell(2093, .6, 6),
    deep=G["deep"](2.5), whoosh=G["whoosh"](), bigwhoosh=G["whoosh"](.9, 200, 3000), whip=G["whoosh"](.18, 700, 3200),
    paper=G["paper"](.25), step=G["step"](), flap=G["flap"](), thud=thud(70, .3), body=thud(60, .35), scratch=G["scratch"](), slap=G["slap"](),
).items()}


def bang(): t = t_(.18); return filt(R.standard_normal(len(t)), 800, 6000) * np.exp(-t * 45) + .9 * np.pad(thud(110, .15), (0, len(t)))[:len(t)]
def clank(f=900):
    t = t_(.4); return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * 9 * m ** .4) for m, a in ((1, 1), (1.47, .6), (2.31, .4), (3.7, .2))) + .3 * filt(R.standard_normal(len(t)), 2000, 8000) * np.exp(-t * 80)
def knock(): t = t_(.25); return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * 28) for f, a in ((1650, 1), (2480, .6), (3900, .3))) + .7 * np.pad(thud(180, .12), (0, len(t)))[:len(t)]
def tick(f=3200): t = t_(.05); return np.sin(2 * np.pi * f * t) * np.exp(-t * 220) + .4 * filt(R.standard_normal(len(t)), 3000, 9000) * np.exp(-t * 400)
def rumble(d=1.5): t = t_(d); return filt(R.standard_normal(len(t)), 25, 160) * env(len(t), .15, .4) * (1 + .4 * np.sin(2 * np.pi * 7 * t))
def rattle(d=1.2):
    n = int(d * SR); x = np.zeros(n)
    for _ in range(int(d * 60)):
        i = R.integers(0, n - 2000); x[i:i + 2000] += clank(R.uniform(1800, 4200))[:2000] * R.uniform(.2, .6) * np.exp(-np.arange(2000) / 300)
    return x * env(n, .03, .2)
def sleigh(d=1.2):
    n = int(d * SR); x = np.zeros(n)
    for k in range(int(d * 14)):
        i = int(k / 14 * SR + R.uniform(0, .01) * SR)
        b = sum(np.sin(2 * np.pi * f * t_(.12)) for f in (R.uniform(3800, 4400), R.uniform(5200, 5900))) * np.exp(-t_(.12) * 40)
        if i + len(b) < n: x[i:i + len(b)] += b * (.6 + .4 * (k % 2))
    return x * env(n, .02, .2)
def swish(d=1.2): t = t_(d); return filt(R.standard_normal(len(t)), 900, 5000) * env(len(t), .05, .3) * (.7 + .3 * np.sin(2 * np.pi * 3 * t))
def slurp(): t = t_(.45); f = 300 + 500 * t / .45; return filt(R.standard_normal(len(t)), 400, 2600) * (.5 + .5 * np.sin(2 * np.pi * 30 * t)) * env(len(t), .02, .1) + .2 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), .05, .1)
def lampclick(): t = t_(.12); return (np.sin(2 * np.pi * 1300 * t) * np.exp(-t * 120) + filt(R.standard_normal(len(t)), 1500, 9000) * np.exp(-t * 260)) + .6 * np.pad(thud(160, .08), (0, len(t)))[:len(t)]
def powerdown(d=.7): t = t_(d); f = 600 * np.exp(-t * 4); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), .01, .2) * .6
def coo(): t = t_(.5); f = 520 + 90 * np.sin(2 * np.pi * 3 * t); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / .5) ** 2 * (1 + .3 * np.sin(2 * np.pi * 26 * t))
def squeak(d=.6): t = t_(d); f = 1400 + 700 * np.sin(2 * np.pi * 2.2 * t); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), .04, .1) * (1 + .5 * np.sin(2 * np.pi * 60 * t))
def giggle(): return laugh(6, 520)
def wet(): t = t_(.5); return filt(R.standard_normal(len(t)), 200, 1800) * env(len(t), .01, .3) * (1 + np.sin(2 * np.pi * 18 * t)) + .5 * np.pad(squelch(), (0, len(t)))[:len(t)]
S.update({k: norm(v) for k, v in dict(bang=bang(), clank=clank(), clank2=clank(640), knock=knock(), tick=tick(), tock=tick(2100), rumble=rumble(),
          longrumble=rumble(2.2), rattle=rattle(), sleigh=sleigh(), swish=swish(), slurp=slurp(), lamp=lampclick(), pdown=powerdown(), coo=coo(),
          squeak=squeak(), giggle=giggle(), wet=wet(), chime=bell(1046, 2.0, 1.5), chime2=bell(784, 2.2, 1.4), clink=bell(3136, .5, 7)).items()})

ev = [('deep', 0.02, .3), ('sleigh', 0.75, .35), ('twinkle', 0.82, .3),
      ('clink', 2.46, .35),                                          # July
      ('wah', 3.32, .3),                                             # swim shorts
      ('slurp', 4.5, .5),                                            # soup
      ('swish', 5.02, .55), ('sleigh', 5.1, .3), ('whoosh', 5.9, .3),   # sled
      ('pizz_', 6.66, .0),
      ('tock', 10.75, .5), ('tick', 11.0, .45), ('tock', 11.15, .8), ('chime', 11.18, .55), ('chime2', 11.5, .5),
      ('creak', 12.22, .7), ('rumble', 12.24, .9), ('bigwhoosh', 12.3, .45), ('body', 12.8, .5), ('rattle', 12.92, .8), ('longrumble', 12.92, .6),
      ('magic', 13.5, .45), ('twinkle', 13.6, .35),
      ('whoosh', 14.3, .35), ('slurp', 14.62, .4), ('clink', 15.02, .45),
      ('lamp', 17.64, 1.0), ('pdown', 17.66, .45),
      ('deep', 18.66, .6),
      ('whoosh', 20.94, .25),
      ('coo', 21.62, .5), ('coo', 21.95, .4), ('whoosh', 22.3, .45),
      ('knock', 23.66, 1.0), ('body', 23.67, .5), ('wink', 23.7, .25),
      ('knock', 24.42, .55), ('knock', 24.54, .6),
      ('deep', 25.12, .7), ('bigwhoosh', 25.14, .4),
      ('longrumble', 26.8, .55), ('deep', 28.1, .7), ('wink', 28.8, .35),
      ('rattle', 29.4, .9), ('longrumble', 29.3, .8), ('bigwhoosh', 29.5, .5), ('rattle', 30.3, .6),
      ('paper', 31.28, .45),
      ('deep', 32.46, .4), ('deep', 33.94, .35),
      ('giggle', 35.6, .55), ('rumble', 35.3, .4),
      ('wet', 36.56, .8), ('squeak', 36.7, .5), ('squeak', 37.4, .5), ('wet', 37.5, .5), ('deep', 37.06, .7), ('squeak', 37.95, .4)]
ev = [e for e in ev if e[0] in S]
for k in range(30):                                                  # hammer hits on each down-swing
    for t0, t1 in ((7.30, 8.60), (8.60, 9.48)):
        t = t0 + (4 + 8 * k) / 24
        if t < t1 - .05: ev.append(('bang', t, .45))
for t in (9.62, 9.95, 10.3): ev.append(('squelch', t, .45))         # glue
for t in np.arange(19.72, 20.9, .16): ev.append(('clank' if R.random() < .5 else 'clank2', t + R.uniform(0, .05), .3))   # ladders stacked
for a, b in ((20.94, 21.56), (21.56, 22.30), (22.30, 23.10), (23.10, 23.62)):
    for t in np.arange(a + .05, b, 5 / 24 * 2): ev.append(('clank2', t, .2))
for t in np.arange(21.56, 22.3, .18): ev.append(('flap', t, .2))
for t in np.arange(29.8, 31.0, .22): ev.append(('clank', t, .15))
trk = np.zeros(N + SR * 4)
for name, t, g in ev:
    s = S[name] * .8; i = int(t * SR)
    if i < N: trk[i:i + len(s)] += s[:len(trk) - i] * g
trk = np.tanh(trk[:N] * 1.1) * .8

# ------------------------------------------------------------------ whimsical-mysterious winter score (E minor, 100 bpm)
BPM = 100; spb = 60 / BPM
mf = lambda n: 440 * 2 ** ((n - 69) / 12)
def pizz(f, d=.28): t = t_(d); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 25)) * np.exp(-t * 14) * env(len(t), .002, .04)
def celesta(f, d=1.2): return bell(f, d, 3.5) * .7
def mbox(f, d=1.4): return bell(f, d, 2.2) * .7                       # music box
def reed(f, d=.22): t = t_(d); x = 2 * ((f * t) % 1) - 1; return filt(x, 60, 1200) * env(len(t), .01, .06)
def tuba(f, d=.3): t = t_(d); return (np.sin(2 * np.pi * f * t) + .5 * filt(2 * ((f * t) % 1) - 1, 40, 500)) * np.exp(-t * 6) * env(len(t), .01, .05)
def kick(): t = t_(.3); return np.sin(2 * np.pi * np.cumsum(50 + 100 * np.exp(-t * 30)) / SR) * np.exp(-t * 10)
def snap(): t = t_(.08); return filt(R.standard_normal(len(t)), 1500, 8000) * np.exp(-t * 60)
def jingle(): t = t_(.1); return sum(np.sin(2 * np.pi * f * t) for f in (4200, 5600)) * np.exp(-t * 45)
def pad(fs, d, bright=.3):
    t = t_(d); x = sum(np.sin(2 * np.pi * f * t + .3 * np.sin(2 * np.pi * .4 * t)) + bright * np.sin(4 * np.pi * f * t) for f in fs) / len(fs)
    return x * env(len(t), min(.5, d / 3), min(.8, d / 3))
PROG = [(52, [64, 67, 71]), (48, [64, 67, 72]), (45, [64, 69, 72]), (47, [63, 66, 71])]      # Em C Am B
MEL = [76, 79, 83, 81, 79, 76, 74, 71, 72, 76, 79, 76, 75, 71, 75, 78]                       # celesta tune, 2 notes per bar
SEC = [(0.0, 7.30, "sunday"), (7.30, 10.68, "sneak"), (10.68, 11.82, "clock"), (11.82, 13.38, "tip"), (13.38, 15.36, "sunday2"),
       (15.36, 19.62, "creep"), (19.62, 23.10, "climb"), (23.10, 25.12, "glass"), (25.12, 29.04, "reveal"), (29.04, 31.04, "shake"),
       (31.04, 35.22, "box"), (35.22, DUR, "end")]
GAIN = {"sunday": 1.7, "sneak": 1.6, "clock": 10.0, "tip": 1.0, "sunday2": 2.4, "creep": 1.5, "climb": 1.2, "glass": 1.4, "reveal": 1.5,
        "shake": 1.1, "box": 1.6, "end": 1.1}
mus = np.zeros(N + SR * 6)
def put(x, t, g):
    i = int(t * SR)
    if 0 <= i < N: mus[i:i + len(x)] += x[:len(mus) - i] * g
for b in range(int(DUR / spb) + 1):
    s = b * spb; bar, q = divmod(b, 4)
    md = next((m_ for a_, b_, m_ in SEC if a_ <= s < b_), None)
    if md is None: continue
    rt, c = PROG[bar % 4]; gg = GAIN[md]
    if md in ("sunday", "sunday2"):                               # music-box waltz-ish: pizz bass, celesta tune, sleigh bells
        if q in (0, 2): put(pizz(mf(rt - 12 + (7 if q == 2 else 0)), .4), s, .55 * gg)
        else:
            for n in c: put(pizz(mf(n)), s, .12 * gg)
        if q in (0, 2): put(celesta(mf(MEL[(bar * 2 + q // 2) % 16]), 1.0), s, .3 * gg)
        put(jingle(), s + spb / 2, .1 * gg); put(jingle(), s, .06 * gg)
        if md == "sunday" and q == 0: put(pad([mf(n) for n in c], spb * 4, .2), s, .18 * gg)
    elif md == "sneak":                                            # night: tip-toe reed + pizz
        put(reed(mf([52, 51, 50, 49, 48, 47, 45, 47][b % 8]), .2), s, .5 * gg)
        if q in (1, 3): put(pizz(mf(c[(bar + q) % 3] + 12)), s + spb / 2, .35 * gg)
        put(snap(), s + spb / 2, .15 * gg)
    elif md == "clock":                                            # held breath: drone + high celesta
        if q == 0: put(pad([mf(40), mf(47)], spb * 4.2, .1), s, .45 * gg)
        put(celesta(mf(88), .4), s, .08 * gg)
    elif md == "tip":                                              # lurching brass + timpani
        if q in (0, 2): put(tuba(mf(40 - bar % 2), .5), s, .8 * gg); put(kick(), s, .55 * gg)
        if q == 0: put(pad([mf(40), mf(46)], spb * 4, .1), s, .4 * gg)
    elif md == "creep":                                            # mystery: low drone + lonely celesta questions
        if q == 0: put(pad([mf(40), mf(47), mf(55)], spb * 4.2, .1), s, .4 * gg)
        if q in (0, 2) or (q == 3 and bar % 2): put(celesta(mf(c[(bar * 3 + q) % 3] + 12 + (1 if q == 3 else 0))), s + .05, .25 * gg)
    elif md == "climb":                                            # rising arpeggio + building kick
        k = (s - 19.62) / 3.5
        put(celesta(mf(c[q % 3] + 12 + 12 * (k > .5)), .7), s, .22 * gg); put(celesta(mf(c[(q + 1) % 3] + 24), .7), s + spb / 2, .16 * gg)
        put(kick(), s, (.3 + .3 * k) * gg)
        if q == 0: put(pad([mf(n) for n in c], spb * 4, .3), s, .3 * gg)
    elif md == "glass":
        if q == 0: put(pad([mf(52), mf(59), mf(66)], spb * 4.2, .4), s, .4 * gg)
        put(celesta(mf([88, 83, 86, 81][q]), .9), s, .12 * gg)
    elif md == "reveal":                                           # vast eerie chords
        if q == 0: put(pad([mf(rt - 12), mf(c[0]), mf(c[2]), mf(c[1] + 12)], spb * 4.3, .25), s, .5 * gg); put(kick(), s, .4 * gg)
        if q == 2: put(celesta(mf(c[1] + 24), 1.4), s, .14 * gg)
    elif md == "shake":                                            # chaos: jingles + drums
        put(kick(), s, .55 * gg); put(snap(), s + spb / 2, .3 * gg)
        for k in range(4): put(jingle(), s + k * spb / 4, .14 * gg)
        if q == 0: put(tuba(mf(40), .6), s, .6 * gg)
    elif md == "box":                                              # creepy music box (slower, minor) reading the calendar
        put(mbox(mf(MEL[(b) % 16] - 12 + 12), 1.2), s, .3 * gg)
        if q == 0: put(pad([mf(40), mf(47)], spb * 4.2, .1), s, .3 * gg)
    elif md == "end":                                              # comic-horror oom-pah, hard stop then a last music-box note
        if s > 37.0: continue
        if q in (0, 2): put(tuba(mf(rt - 12)), s, .7 * gg); put(kick(), s, .4 * gg)
        else:
            for n in c: put(pizz(mf(n)), s, .16 * gg)
mus = mus[:N]
for a, b in ((21.9, 23.62),):                                       # riser into the bonk
    n = int((b - a) * SR); q = filt(R.standard_normal(n), 400, 9000) * np.linspace(0, 1, n) ** 2.5 * .25 + .2 * sweep(150, 1200, b - a)[:n] * np.linspace(0, 1, n) ** 2
    put(q, a, 1.0)
for t, g in ((12.24, .5), (17.64, .4), (23.66, .55), (25.12, .5), (26.8, .45), (28.1, .55), (37.06, .75)): put(G["deep"](2.2), t, g)
for n, g in ((64, .4), (70, .35), (76, .3)): put(pizz(mf(n), .8), 37.06, g)        # sting on "everything"
for k, n in enumerate((76, 75, 74, 71)): put(mbox(mf(n + 12), 1.6), 37.5 + k * .22, .25)
mus = mus / np.max(np.abs(mus))
fade = np.ones(N); fl = int(.6 * SR); fade[-fl:] = np.linspace(1, .3, fl); mus *= fade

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
KEY = {"snows", "sunday", "july", "snowmen", "soup", "sled", "nails", "glues", "tips", "tea", "click", "thumbprint", "ladder", "glass",
       "giant", "globe", "shook", "calendar", "monday", "brother", "licks"}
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
    if i >= len(words) - 3: shown = shown.upper()
    ass.append(f"Dialogue: 0,{ts(a)},{ts(e)},Cap,,0,0,0,,{TAG}{YEL if key else ''}{shown}"); prev_end = e
open(os.path.join(HERE, "caps.ass"), "w", encoding="utf8").write("\n".join(ass) + "\n")
print(f"{len(ev)} sfx; {len(words)} caps; dur {DUR:.2f}s; raw mix {J['input_i']} -> final {I2:.2f} LUFS")
