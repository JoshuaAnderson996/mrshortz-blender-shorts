"""xmas_post.py (built from snow_post.py): audio + captions for "In this town, everyone FORGETS Christmas every night... except me".
- spot SFX synthesized (audio_core defs + snow/paw extras + unwrap, sizzle, marker squeak, bells), no ambience beds
- CHRISTMAS-MYSTERY score (A minor / C major, 104 bpm), sectioned: sleigh-bell music box loop for the same-day gags ->
  bouncy pizz/tuba for the tests -> drone + lonely celesta for "weird" -> the clock strikes, everything freezes (near silence) ->
  tip-toe reed -> Santa: low bells + deep hits + minor music box -> fake-cheery morning -> the tune turns minor at the end
- one-word captions at the real word times, yellow key words, last line in caps
usage: python xmas_post.py [nframes]"""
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


def unwrap(d=.5):
    n = int(d * SR); x = np.zeros(n)
    for _ in range(int(d * 40)):
        i = R.integers(0, n - 3000); t = t_(.05); x[i:i + len(t)] += filt(R.standard_normal(len(t)), 1500, 8000) * np.exp(-t * 60) * R.uniform(.3, 1)
    return x * env(n, .02, .1)
def sizzle(d=1.2): t = t_(d); return filt(R.standard_normal(len(t)), 3000, 11000) * env(len(t), .05, .3) * (.6 + .4 * np.abs(np.sin(2 * np.pi * 9 * t)))
def mark(): t = t_(.16); f = 1800 + 600 * t / .16; return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), .01, .03) * .5 + .3 * filt(R.standard_normal(len(t)), 2500, 7000) * env(len(t), .01, .03)
def strike(): return bell(523, 2.4, 1.1) + .6 * np.pad(bell(784, 2.0, 1.4), (0, int(.4 * SR)))
S.update({k: norm(v) for k, v in dict(unwrap=unwrap(), sizzle=sizzle(), mark=mark(), strike=strike(), lowsleigh=sleigh(1.6)).items()})

ev = [('deep', 0.02, .3), ('sleigh', 0.05, .35), ('twinkle', 0.3, .25),
      ('whoosh', 0.98, .3), ('wink', 2.34, .3),
      ('unwrap', 3.9, .55), ('magic', 4.84, .35), ('twinkle', 4.9, .35),
      ('sizzle', 6.12, .45), ('poof', 6.25, .5),
      ('laugh', 8.2, .35), ('laugh', 9.3, .3), ('wah', 10.85, .35),
      ('mark', 11.45, .6), ('mark', 11.75, .6),
      ('swish', 14.7, .4), ('poof', 15.0, .55), ('twinkle', 15.1, .2),
      ('unwrap', 18.3, .4), ('magic', 18.6, .35), ('body', 18.8, .5),
      ('laugh', 20.32, .4), ('body', 20.95, .6), ('laugh', 21.1, .45), ('laugh', 21.6, .4),
      ('deep', 22.3, .55),
      ('tick', 26.25, .7), ('tock', 26.4, .7), ('strike', 26.54, .9), ('deep', 26.56, .5),
      ('pdown', 27.02, .5), ('deep', 27.05, .55),
      ('tick', 29.7, .8), ('deep', 29.95, .3),
      ('twinkle', 30.85, .3),
      ('lowsleigh', 31.9, .35), ('rumble', 31.95, .5), ('thud', 32.75, .9), ('body', 32.78, .5),
      ('deep', 33.3, .6), ('wink', 33.9, .3),
      ('body', 35.42, .45), ('thud', 36.08, .7), ('magic', 36.3, .3), ('twinkle', 36.38, .35),
      ('sleigh', 36.85, .4), ('chime', 36.9, .4), ('unwrap', 37.85, .55), ('magic', 38.6, .4), ('twinkle', 38.7, .4),
      ('laugh', 40.15, .3), ('deep', 41.15, .75)]
ev = [e for e in ev if e[0] in S]
for t in np.arange(12.5, 13.8, .26): ev.append(('step', t, .25))          # tiptoe with the turkey
for t in np.arange(14.65, 15.6, 4 / 24): ev.append(('swish', t, .18))     # carving
for t in np.arange(28.25, 29.5, .3): ev.append(('step', t, .12))
trk = np.zeros(N + SR * 4)
for name, t, g in ev:
    s = S[name] * .8; i = int(t * SR)
    if i < N: trk[i:i + len(s)] += s[:len(trk) - i] * g
trk = np.tanh(trk[:N] * 1.1) * .8

# ------------------------------------------------------------------ Christmas-mystery score (A minor / C major, 104 bpm)
BPM = 104; spb = 60 / BPM
mf = lambda n: 440 * 2 ** ((n - 69) / 12)
def pizz(f, d=.28): t = t_(d); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 25)) * np.exp(-t * 14) * env(len(t), .002, .04)
def celesta(f, d=1.2): return bell(f, d, 3.5) * .7
def mbox(f, d=1.4): return bell(f, d, 2.2) * .7
def reed(f, d=.22): t = t_(d); x = 2 * ((f * t) % 1) - 1; return filt(x, 60, 1200) * env(len(t), .01, .06)
def tuba(f, d=.3): t = t_(d); return (np.sin(2 * np.pi * f * t) + .5 * filt(2 * ((f * t) % 1) - 1, 40, 500)) * np.exp(-t * 6) * env(len(t), .01, .05)
def kick(): t = t_(.3); return np.sin(2 * np.pi * np.cumsum(50 + 100 * np.exp(-t * 30)) / SR) * np.exp(-t * 10)
def snap(): t = t_(.08); return filt(R.standard_normal(len(t)), 1500, 8000) * np.exp(-t * 60)
def jingle(): t = t_(.1); return sum(np.sin(2 * np.pi * f * t) for f in (4200, 5600)) * np.exp(-t * 45)
def pad(fs, d, bright=.3):
    t = t_(d); x = sum(np.sin(2 * np.pi * f * t + .3 * np.sin(2 * np.pi * .4 * t)) + bright * np.sin(4 * np.pi * f * t) for f in fs) / len(fs)
    return x * env(len(t), min(.5, d / 3), min(.8, d / 3))
MAJ = [(48, [64, 67, 72]), (53, [65, 69, 72]), (55, [62, 67, 71]), (48, [64, 67, 72])]      # C F G C  (the same day, again)
MIN = [(45, [64, 69, 72]), (41, [65, 69, 72]), (40, [64, 68, 71]), (45, [64, 69, 72])]      # Am F E Am
TUNE = [76, 79, 81, 79, 76, 72, 74, 76, 77, 76, 74, 72, 74, 71, 72, 72]                     # original music-box tune, 2 notes / bar
SEC = [(0.0, 0.98, "open"), (0.98, 1.96, "night"), (1.96, 11.25, "loop"), (11.25, 22.20, "tests"), (22.20, 26.25, "weird"),
       (26.25, 27.0, "clock"), (27.0, 28.10, "freeze"), (28.10, 31.88, "sneak"), (31.88, 36.80, "santa"), (36.80, 40.0, "morning"),
       (40.0, DUR, "end")]
GAIN = {"open": 1.6, "night": 1.4, "loop": 1.7, "tests": 1.4, "weird": 1.6, "clock": 4.0, "freeze": 1.0, "sneak": 1.4, "santa": 1.0,
        "morning": 1.6, "end": 0.9}
mus = np.zeros(N + SR * 6)
def put(x, t, g):
    i = int(t * SR)
    if 0 <= i < N: mus[i:i + len(x)] += x[:len(mus) - i] * g
for b in range(int(DUR / spb) + 1):
    s = b * spb; bar, q = divmod(b, 4)
    md = next((m_ for a_, b_, m_ in SEC if a_ <= s < b_), None)
    if md is None: continue
    gg = GAIN[md]
    minor = md in ("night", "weird", "sneak", "santa", "end", "freeze", "clock")
    rt, c = (MIN if minor else MAJ)[bar % 4]
    tn = TUNE[(bar * 2 + q // 2) % 16] - (3 if minor and TUNE[(bar * 2 + q // 2) % 16] % 12 in (4, 9) else 0)
    if md in ("open", "loop", "morning"):                     # sleigh-bell music box, oom-pah pizz
        if q in (0, 2): put(pizz(mf(rt - 12 + (7 if q == 2 else 0)), .4), s, .55 * gg)
        else:
            for n in c: put(pizz(mf(n)), s, .12 * gg)
        if q in (0, 2): put(mbox(mf(tn + 12), 1.0), s, .26 * gg)
        put(jingle(), s + spb / 2, .1 * gg); put(jingle(), s, .07 * gg)
        if q == 0: put(pad([mf(n) for n in c], spb * 4, .2), s, .14 * gg)
    elif md == "night":
        if q == 0: put(pad([mf(rt - 12), mf(c[0]), mf(c[2])], spb * 4, .2), s, .45 * gg)
        if q in (0, 2): put(mbox(mf(tn + 12), 1.2), s, .25 * gg)
    elif md == "tests":                                        # bouncy comic groove: tuba + pizz + snaps, a bit faster feel
        if q in (0, 2): put(tuba(mf(rt - 12 + (7 if q == 2 else 0)), .35), s, .7 * gg); put(kick(), s, .35 * gg)
        else:
            for n in c: put(pizz(mf(n)), s, .13 * gg)
        put(snap(), s + spb / 2, .14 * gg)
        if q == 1: put(celesta(mf(tn + 12), .6), s, .2 * gg)
        put(jingle(), s + spb / 2, .06 * gg)
    elif md == "weird":                                        # mystery: low drone + lonely celesta questions
        if q == 0: put(pad([mf(33), mf(40), mf(48)], spb * 4.2, .1), s, .42 * gg)
        if q in (0, 2) or (q == 3 and bar % 2): put(celesta(mf(c[(bar * 3 + q) % 3] + 12 + (1 if q == 3 else 0))), s + .05, .25 * gg)
    elif md == "clock":
        if q == 0: put(pad([mf(33), mf(40)], spb * 4.2, .1), s, .35 * gg)
    elif md == "freeze":                                       # everything stops: one thin high shimmer
        if q == 0 and s < 27.2: put(pad([mf(88), mf(95)], 1.1, .05), s, .1 * gg)
    elif md == "sneak":                                        # tiptoe reed + pizz in the dark
        put(reed(mf([45, 44, 43, 42, 41, 40, 38, 40][b % 8]), .2), s, .5 * gg)
        if q in (1, 3): put(pizz(mf(c[(bar + q) % 3] + 12)), s + spb / 2, .35 * gg)
        put(snap(), s + spb / 2, .12 * gg)
    elif md == "santa":                                        # low bells + deep pulse + the tune as a creepy minor music box
        if q == 0: put(pad([mf(33), mf(40), mf(45)], spb * 4.2, .12), s, .45 * gg); put(kick(), s, .45 * gg)
        if q in (0, 2): put(mbox(mf(tn), 1.4), s, .3 * gg)
        if q == 2: put(jingle(), s, .1 * gg)
    elif md == "end":                                          # the tune, minor, slowing, music box alone
        if q in (0, 2): put(mbox(mf(tn + 12), 1.6), s, .34 * gg)
        if q == 0: put(pad([mf(rt - 12), mf(c[0]), mf(c[2])], spb * 4, .15), s, .3 * gg)
mus = mus[:N]
for a, b in ((31.0, 31.9),):                                    # riser into the boots
    n = int((b - a) * SR); q = filt(R.standard_normal(n), 400, 9000) * np.linspace(0, 1, n) ** 2.5 * .2 + .2 * sweep(120, 700, b - a)[:n] * np.linspace(0, 1, n) ** 2
    put(q, a, 1.0)
for t, g in ((22.3, .4), (26.54, .55), (32.75, .6), (35.42, .45), (38.6, .4), (41.15, .8)): put(G["deep"](2.2), t, g)
for k, n in enumerate((76, 72, 69, 68)): put(mbox(mf(n + 12), 1.8), 41.25 + k * .25, .3)
mus = mus / np.max(np.abs(mus))
fade = np.ones(N); fl = int(.5 * SR); fade[-fl:] = np.linspace(1, .35, fl); mus *= fade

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
KEY = {"christmas", "night", "socks", "turkey", "reindeer", "hundred", "tested", "ninety", "pillow", "weird", "present", "photo",
       "midnight", "freezes", "tree", "clock", "snow", "boots", "chimney", "santa", "box", "bow", "biggest", "boy"}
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
