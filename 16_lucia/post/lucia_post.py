"""lucia_post.py (built from xmas_post.py): audio + captions for "In this town, everyone is trying to crack Lucia... except me".
- spot SFX synthesized (sneeze, inflate, twang, fireworks, fanfare, barks, meows, boings, treat rattle), no ambience beds
- ROM-COM score (F major / D minor, 116 bpm), sectioned: bouncy pizz + glockenspiel for the opener -> tuba/pizz comic groove for the
  suitors -> scrappier reed groove for the dogs -> minor staccato rescue pulse for the cat -> treat-shake tick + warm pad/celesta for the
  catch and Lucia -> happy groove for "after" -> tiptoe minor pizz + sly sting for the twist
- one-word captions at the real word times, yellow key words, last line in caps
usage: python lucia_post.py [nframes]"""
import json, os, re, subprocess, sys, wave, numpy as np
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SR = 48000; R = np.random.default_rng(41)
src = open(os.path.join((os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))), "vendor", "audio_core.py"), encoding="utf8").read().splitlines()
G = dict(np=np, butter=butter, sosfilt=sosfilt, SR=SR, R=R); exec("\n".join(src[7:119]), G)
t_, env, filt, sweep, thud, grains = G["t_"], G["env"], G["filt"], G["sweep"], G["thud"], G["grains"]
NF = int(sys.argv[1]) if len(sys.argv) > 1 else 1088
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



def sneeze():
    t = t_(.55); f = 380 + 420 * (t / .55) ** 2; ah = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), .05, .05) * .5
    t2 = t_(.35); choo = filt(R.standard_normal(len(t2)), 900, 7000) * env(len(t2), .005, .3) * 1.4
    return np.concatenate([ah, choo])
def inflate(d=1.0): t = t_(d); f = 300 + 900 * (t / d) ** 1.4; return np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + .4 * np.sin(2 * np.pi * 45 * t)) * env(len(t), .03, .05) * .7
def boing(f0=180, d=.6): t = t_(d); f = f0 * (1 + 1.6 * np.exp(-t * 7)) * (1 + .1 * np.sin(2 * np.pi * 14 * t)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) * env(len(t), .003, .05)
def twang(f=196, d=1.6, dist=3.0):
    n = int(d * SR); p = int(SR / f); buf = R.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = .5 * (buf[i % p] + buf[(i + 1) % p]) * .996
    return np.tanh(out * dist)
def fwhistle(d=.7): t = t_(d); f = 900 + 2200 * t / d; return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .5 + .3 * filt(R.standard_normal(len(t)), 2000, 8000)) * env(len(t), .02, .05)
def fwbang():
    t = t_(1.2); x = .9 * np.pad(thud(60, .5), (0, len(t)))[:len(t)] + filt(R.standard_normal(len(t)), 300, 6000) * np.exp(-t * 18)
    for _ in range(40):
        i = R.integers(int(.15 * SR), len(t) - 900); x[i:i + 900] += filt(R.standard_normal(900), 2500, 9000) * np.exp(-np.arange(900) / 120) * R.uniform(.2, .5)
    return x
def fanfare():
    out = []
    for f, d in ((349, .14), (440, .14), (523, .14), (698, .5)):
        t = t_(d); x = filt(2 * ((f * t) % 1) - 1, 200, 3000) * env(len(t), .01, .06); out.append(x)
    return np.concatenate(out)
def bark(f=430):
    t = t_(.16); ff = f * (1 + .5 * np.exp(-t * 30)); x = np.sign(np.sin(2 * np.pi * np.cumsum(ff) / SR)) * .5 + filt(R.standard_normal(len(t)), 400, 3000) * .5
    return filt(x, 300, 2800) * env(len(t), .005, .08)
def barks(n=4, f=430):
    out = []
    for k in range(n): out += [bark(f * R.uniform(.8, 1.25)), np.zeros(int(R.uniform(.05, .14) * SR))]
    return np.concatenate(out)
def meow(d=.7):
    t = t_(d); f = 520 + 380 * np.sin(np.pi * t / d) ** 1.5
    x = sum(a * np.sin(2 * np.pi * m * np.cumsum(f) / SR) for m, a in ((1, 1), (2, .5), (3, .3), (4, .15)))
    return filt(x, 300, 4000) * env(len(t), .06, .2)
def purr(d=1.2): t = t_(d); return filt(R.standard_normal(len(t)), 40, 400) * (.5 + .5 * np.sin(2 * np.pi * 24 * t)) * env(len(t), .2, .3)
def pop(): t = t_(.08); return np.sin(2 * np.pi * np.cumsum(900 - 500 * t / .08) / SR) * np.exp(-t * 60)
S.update({k: norm(v) for k, v in dict(sneeze=sneeze(), inflate=inflate(), boing=boing(), boing2=boing(240, .5), boing3=boing(300, .7),
          twang=twang(), twangbig=twang(98, 2.0, 6.0), fwhistle=fwhistle(), fwbang=fwbang(), fanfare=fanfare(), barks=barks(), barks2=barks(6, 520),
          bigbarks=barks(9, 380), meow=meow(), meow2=meow(.5), purr=purr(), pop=pop(), treatshake=rattle(1.0)).items()})

ev = [('pop', 1.76, .35), ('twinkle', 1.96, .3), ('whip', 2.40, .3),
      ('pop', 4.25, .3), ('pop', 4.55, .3), ('pop', 4.85, .3), ('pop', 5.15, .3), ('twinkle', 4.6, .25),
      ('wink', 6.4, .3), ('sneeze', 7.06 + .25, .7), ('inflate', 7.9, .55), ('squeak', 8.9, .3),
      ('twang', 9.6, .35), ('twang', 11.32, .6), ('twangbig', 11.88, .9), ('twangbig', 12.24, .8), ('twangbig', 12.6, .7),
      ('fwhistle', 12.95, .35), ('fwbang', 13.2, .5), ('fwbang', 13.55, .45), ('fwbang', 13.9, .5), ('wah', 14.75, .35),
      ('fanfare', 15.5, .4), ('whip', 15.9, .35), ('wah', 17.2, .35), ('pop', 17.66, .25),
      ('deep', 18.36, .25), ('barks', 18.9, .35), ('barks2', 20.5, .35), ('whoosh', 21.1, .35), ('barks', 21.4, .3), ('scratch', 21.6, .25),
      ('laugh', 22.4, .4), ('laugh', 22.9, .35),
      ('meow', 24.2, .45), ('deep', 23.62, .3), ('meow2', 25.1, .35),
      ('whoosh', 25.45, .3), ('creak', 26.9, .4), ('wah', 27.7, .3),
      ('twangbig', 28.6, .7), ('meow2', 29.3, .35), ('meow', 30.2, .35),
      ('boing', 30.55, .45), ('boing2', 31.0, .45), ('boing3', 31.3, .5), ('thud', 31.85, .5), ('meow2', 32.3, .3),
      ('treatshake', 33.0, .55), ('treatshake', 33.6, .45), ('meow', 34.15, .35), ('bigwhoosh', 34.55, .45), ('body', 35.2, .45), ('purr', 35.3, .4),
      ('deep', 36.25, .3), ('twinkle', 37.45, .35), ('purr', 37.1, .3),
      ('barks2', 38.3, .4), ('bigbarks', 40.0, .45), ('wah', 40.5, .3),
      ('chime', 41.15, .3), ('twinkle', 41.7, .3), ('twinkle', 42.0, .25),
      ('creak', 42.95, .35), ('meow2', 43.6, .3), ('treatshake', 43.75, .25), ('wink', 44.35, .45)]
ev = [e for e in ev if e[0] in S]
for t in np.arange(25.5, 26.7, .14): ev.append(('step', t, .18))          # the boys sprint in
trk = np.zeros(N + SR * 4)
for name, t, g in ev:
    s = S[name] * .8; i = int(t * SR)
    if i < N: trk[i:i + len(s)] += s[:len(trk) - i] * g
trk = np.tanh(trk[:N] * 1.1) * .8

# ------------------------------------------------------------------ rom-com score (F major / D minor, 116 bpm)
BPM = 116; spb = 60 / BPM
mf = lambda n: 440 * 2 ** ((n - 69) / 12)
def pizz(f, d=.28): t = t_(d); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 25)) * np.exp(-t * 14) * env(len(t), .002, .04)
def celesta(f, d=1.2): return bell(f, d, 3.5) * .7
def glock(f, d=.9): return bell(f, d, 4.5) * .7
def reed(f, d=.22): t = t_(d); x = 2 * ((f * t) % 1) - 1; return filt(x, 60, 1400) * env(len(t), .01, .06)
def tuba(f, d=.3): t = t_(d); return (np.sin(2 * np.pi * f * t) + .5 * filt(2 * ((f * t) % 1) - 1, 40, 500)) * np.exp(-t * 6) * env(len(t), .01, .05)
def kick(): t = t_(.3); return np.sin(2 * np.pi * np.cumsum(50 + 100 * np.exp(-t * 30)) / SR) * np.exp(-t * 10)
def snap(): t = t_(.08); return filt(R.standard_normal(len(t)), 1500, 8000) * np.exp(-t * 60)
def shaker(): t = t_(.07); return filt(R.standard_normal(len(t)), 5000, 11000) * np.exp(-t * 70)
def pad(fs, d, bright=.3):
    t = t_(d); x = sum(np.sin(2 * np.pi * f * t + .3 * np.sin(2 * np.pi * .4 * t)) + bright * np.sin(4 * np.pi * f * t) for f in fs) / len(fs)
    return x * env(len(t), min(.5, d / 3), min(.8, d / 3))
MAJ = [(41, [65, 69, 72]), (46, [65, 70, 74]), (48, [64, 67, 72]), (41, [65, 69, 72])]      # F Bb C F
MIN = [(38, [62, 65, 69]), (46, [62, 65, 70]), (45, [61, 64, 69]), (38, [62, 65, 69])]      # Dm Bb A Dm
TUNE = [72, 76, 77, 79, 81, 79, 77, 76, 74, 77, 76, 74, 72, 74, 76, 72]                     # original bouncy tune, 2 notes / bar
SEC = [(0.0, 3.18, "open"), (3.18, 18.36, "suitors"), (18.36, 23.58, "dogs"), (23.58, 32.76, "rescue"), (32.76, 35.2, "treats"),
       (35.2, 38.14, "love"), (38.14, 42.80, "after"), (42.80, DUR, "twist")]
GAIN = {"open": 1.5, "suitors": 1.4, "dogs": 1.4, "rescue": 1.5, "treats": 1.2, "love": 1.5, "after": 1.5, "twist": 1.5}
mus = np.zeros(N + SR * 6)
def put(x, t, g):
    i = int(t * SR)
    if 0 <= i < N: mus[i:i + len(x)] += x[:len(mus) - i] * g
for b in range(int(DUR / spb) + 1):
    s = b * spb; bar, q = divmod(b, 4)
    md = next((m_ for a_, b_, m_ in SEC if a_ <= s < b_), None)
    if md is None: continue
    gg = GAIN[md]
    minor = md in ("rescue", "twist")
    rt, c = (MIN if minor else MAJ)[bar % 4]
    tn = TUNE[(bar * 2 + q // 2) % 16] - (1 if minor and TUNE[(bar * 2 + q // 2) % 16] % 12 in (9, 4) else 0)
    if md in ("open", "after"):                                 # bouncy pizz oom-pah + glockenspiel tune + shaker
        if q in (0, 2): put(pizz(mf(rt - 12 + (7 if q == 2 else 0)), .4), s, .55 * gg); put(kick(), s, .25 * gg)
        else:
            for n in c: put(pizz(mf(n)), s, .12 * gg)
        if q in (0, 2): put(glock(mf(tn + 12), .8), s, .24 * gg)
        put(shaker(), s + spb / 2, .1 * gg); put(snap(), s + spb / 2, .08 * gg if q in (1, 3) else 0)
        if q == 0: put(pad([mf(n) for n in c], spb * 4, .2), s, .12 * gg)
    elif md == "suitors":                                       # comic groove: tuba + pizz + snaps, celesta answers
        if q in (0, 2): put(tuba(mf(rt - 12 + (7 if q == 2 else 0)), .35), s, .7 * gg); put(kick(), s, .35 * gg)
        else:
            for n in c: put(pizz(mf(n)), s, .13 * gg)
        put(snap(), s + spb / 2, .14 * gg)
        if q == 1: put(celesta(mf(tn + 12), .6), s, .2 * gg)
    elif md == "dogs":                                          # scrappier: reed bass walking, pizz offbeats, shaker
        put(reed(mf([41, 43, 45, 46, 48, 46, 45, 43][b % 8]), .2), s, .45 * gg)
        if q in (1, 3):
            for n in c: put(pizz(mf(n)), s, .12 * gg)
        put(shaker(), s + spb / 2, .12 * gg); put(kick(), s, .25 * gg if q in (0, 2) else 0)
    elif md == "rescue":                                        # minor staccato pulse, building
        k = (s - 23.58) / (32.76 - 23.58)
        put(pizz(mf(rt - 12), .25), s, (.5 + .3 * k) * gg); put(pizz(mf(rt - 12), .2), s + spb / 2, (.35 + .3 * k) * gg)
        if q in (1, 3): put(pizz(mf(c[(bar + q) % 3] + 12)), s, .3 * gg)
        if q == 0: put(pad([mf(rt - 12), mf(c[0]), mf(c[2])], spb * 4, .15), s, (.18 + .15 * k) * gg)
        put(kick(), s, (.25 + .25 * k) * gg if q in (0, 2) else 0); put(snap(), s + spb / 2, .1 * gg)
    elif md == "treats":                                        # held breath: ticking + suspended pad
        put(shaker(), s, .14 * gg); put(shaker(), s + spb / 2, .1 * gg)
        if q == 0: put(pad([mf(53), mf(60), mf(67)], spb * 4.2, .1), s, .3 * gg)
    elif md == "love":                                          # warm: pad + celesta melody, no drums
        if q == 0: put(pad([mf(rt - 12), mf(c[0]), mf(c[1]), mf(c[2])], spb * 4.2, .25), s, .45 * gg)
        if q in (0, 2): put(celesta(mf(tn + 12), 1.4), s, .3 * gg)
    elif md == "twist":                                         # tiptoe: low pizz walk + reed, sly
        put(pizz(mf([38, 41, 40, 45, 44, 43, 42, 41][b % 8]), .2), s, .6 * gg)
        if q in (1, 3): put(reed(mf(c[(bar + q) % 3]), .14), s + spb / 2, .3 * gg)
        put(snap(), s + spb / 2, .1 * gg)
        if q == 0: put(pad([mf(rt - 12), mf(c[0])], spb * 4, .1), s, .2 * gg)
mus = mus[:N]
for a, b in ((34.25, 35.15),):                                  # riser into the catch
    n = int((b - a) * SR); qq = filt(R.standard_normal(n), 400, 9000) * np.linspace(0, 1, n) ** 2.5 * .2 + .2 * sweep(150, 900, b - a)[:n] * np.linspace(0, 1, n) ** 2
    put(qq, a, 1.0)
for t, g in ((23.62, .35), (35.2, .5), (42.85, .45)): put(G["deep"](2.2), t, g)
for k, n in enumerate((74, 77, 81, 86)): put(glock(mf(n + 12), 1.4), 44.3 + k * .08, .3)   # sly sparkle on "roof"
mus = mus / np.max(np.abs(mus))
fade = np.ones(N); fl = int(.4 * SR); fade[-fl:] = np.linspace(1, .4, fl); mus *= fade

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
KEY = {"lucia", "crack", "roses", "allergic", "beach", "guitar", "note", "loud", "fireworks", "wrong", "mayor", "statue", "potato",
       "dogs", "six", "hair", "cat", "roof", "ladder", "short", "trampoline", "stuck", "treats", "arms", "try", "nine", "dance", "never"}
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
