"""paw_post.py: audio + captions for "In this town, nobody makes WISHES" (the monkey paw).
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
NF = int(sys.argv[1]) if len(sys.argv) > 1 else 1014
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

ev = [('deep', 0.02, .35),
      ('puff', 1.96, .55), ('puff', 2.04, .4),                       # candles out
      ('whoosh', 2.5, .3), ('twinkle', 2.55, .4),                    # shooting star
      ('rain', 3.42, .3), ('squelch', 4.15, .4), ('wah', 4.40, .3),   # soaking wet
      ('scratch', 4.86, .35),                                        # the bully's beat
      ('shop', 6.42, .45),                                           # junk-shop door bell
      ('chomp', 7.55, .45), ('chomp', 8.2, .4),
      ('creak', 8.9, .35), ('creak', 10.3, .45),                     # the paw
      ('whoosh', 10.84, .2),
      ('deep', 13.12, .7),                                           # "Just wrong."
      ('paper', 14.18, .4), ('paper', 14.31, .35), ('paper', 14.44, .35), ('till', 14.62, .3),
      ('crack', 16.40, .85), ('deep', 16.42, .45),
      ('hum', 17.12, .14), ('wah', 18.66, .45),                      # two inches... forever
      ('laugh', 19.32, .4),
      ('snore', 20.05, .35),
      ('crack', 22.98, .85), ('deep', 23.0, .45),
      ('sbell', 23.58, .4),
      ('thud', 25.25, .45),                                          # suitcase down
      ('crack', 28.62, .9), ('deep', 28.66, .55), ('bigwhoosh', 28.78, .4), ('magic', 28.8, .35),
      ('poof', 29.62, .45), ('wink', 29.8, .3),                      # cloud gone
      ('whoosh', 31.52, .35), ('body', 31.74, .85), ('slap', 31.75, .4),   # face-plant
      ('magic', 32.42, .5), ('bigwhoosh', 32.5, .45),
      ('bigwhoosh', 34.2, .4), ('thud', 34.52, .3),
      ('poof', 35.18, .6), ('deep', 35.18, .4),
      ('deep', 36.0, .7), ('hoots', 36.12, .5),                      # she was a monkey
      ('whip', 37.86, .45),                                          # snatch
      ('click', 38.86, .9), ('crack', 38.88, .3),                    # clicked it on
      ('wink', 39.44, .45),
      ('crack', 39.95, .35), ('wink', 40.76, .35), ('hoots', 41.15, .3), ('wink', 41.75, .4)]
for t in np.arange(3.5, 4.8, .33): ev.append(('squelch', t, .25))
for t in np.arange(4.4, 4.82, .5): ev.append(('rain', t, .2))
for t in np.arange(16.95, 18.6, .25): ev.append(('flap', t, .22))
for t in np.arange(24.4, 25.2, .34): ev.append(('step', t, .3))
for t in np.arange(29.32, 29.6, .5): ev.append(('rain', t, .15))
trk = np.zeros(N + SR * 4)
for name, t, g in ev:
    s = S[name] * .8; i = int(t * SR)
    if i < N: trk[i:i + len(s)] += s[:len(trk) - i] * g
trk = np.tanh(trk[:N] * 1.1) * .8

# ------------------------------------------------------------------ sneaky mystery-comedy score (D minor, 100 bpm)
BPM = 100; spb = 60 / BPM
mf = lambda n: 440 * 2 ** ((n - 69) / 12)
def pizz(f, d=.28): t = t_(d); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 25)) * np.exp(-t * 14) * env(len(t), .002, .04)
def celesta(f, d=1.2): return bell(f, d, 3.5) * .7
def reed(f, d=.22):                                               # bassoon-ish staccato
    t = t_(d); x = 2 * ((f * t) % 1) - 1; return filt(x, 60, 1200) * env(len(t), .01, .06)
def tuba(f, d=.3): t = t_(d); return (np.sin(2 * np.pi * f * t) + .5 * filt(2 * ((f * t) % 1) - 1, 40, 500)) * np.exp(-t * 6) * env(len(t), .01, .05)
def kick(): t = t_(.3); return np.sin(2 * np.pi * np.cumsum(50 + 100 * np.exp(-t * 30)) / SR) * np.exp(-t * 10)
def snap(): t = t_(.08); return filt(R.standard_normal(len(t)), 1500, 8000) * np.exp(-t * 60)
def pad(fs, d, bright=.3):
    t = t_(d); x = sum(np.sin(2 * np.pi * f * t + .3 * np.sin(2 * np.pi * .4 * t)) + bright * np.sin(4 * np.pi * f * t) for f in fs) / len(fs)
    return x * env(len(t), min(.5, d / 3), min(.8, d / 3))
SNEAK = [(50, [62, 65, 69]), (46, [62, 65, 70]), (43, [62, 67, 70]), (45, [61, 64, 69])]     # Dm Bb Gm A
WALK = [50, 49, 48, 47, 46, 45, 43, 45]                                                       # creeping chromatic bass
HAPPY = [(48, [60, 64, 67]), (53, [60, 65, 69]), (55, [59, 62, 67]), (48, [60, 64, 67])]     # C F G C
SEC = [(0.0, 6.38, "sneak"), (6.38, 13.76, "creep"), (13.76, 14.88, "sneak"), (14.88, 16.40, "wish"), (16.40, 20.86, "goofy"),
       (20.86, 22.98, "wish"), (22.98, 26.56, "goofy"), (26.56, 28.62, "wish"), (29.30, 32.38, "happy"), (32.38, 34.02, "magic"),
       (34.02, 36.0, "hollow"), (36.0, 40.54, "sneak2"), (40.54, DUR, "end")]
GAIN = {"sneak": 1.0, "creep": .8, "wish": 1.7, "goofy": 1.0, "happy": 1.0, "magic": 1.4, "hollow": .6, "sneak2": 1.0, "end": 1.0}
mus = np.zeros(N + SR * 6)
def put(x, t, g):
    i = int(t * SR)
    if 0 <= i < N: mus[i:i + len(x)] += x[:len(mus) - i] * g
for b in range(int(DUR / spb) + 1):
    s = b * spb; bar, q = divmod(b, 4)
    md = next((m_ for a_, b_, m_ in SEC if a_ <= s < b_), None)
    if md is None: continue
    rt, c = SNEAK[bar % 4]; gg = GAIN[md]
    if md in ("sneak", "sneak2"):                                  # tip-toe pizzicato + staccato reed walking bass
        put(reed(mf(WALK[b % 8]), .2), s, .5 * gg)
        if q in (1, 3): put(pizz(mf(c[(bar + q) % 3] + 12)), s + spb / 2, .35 * gg)
        if q == 0: put(pizz(mf(c[0] + 12)), s, .3 * gg); put(pizz(mf(c[2] + 12)), s + spb * .25, .2 * gg)
        put(snap(), s + spb / 2, (.12 if md == "sneak" else .2) * gg)
        if md == "sneak2":
            if q in (0, 2): put(kick(), s, .45 * gg)
            if q == 3: put(celesta(mf(c[1] + 24), .8), s, .12 * gg)
    elif md == "creep":                                            # low drone + lonely celesta notes
        if q == 0: put(pad([mf(38), mf(45)], spb * 4.2, .1), s, .35 * gg)
        if q in (0, 2) or (q == 3 and bar % 2): put(celesta(mf(c[(bar * 3 + q) % 3] + 12 + (1 if q == 3 else 0))), s + .05, .22 * gg)
    elif md == "wish":                                             # shimmer: rising arpeggio
        put(celesta(mf(c[q % 3] + 24), .9), s, .14 * gg); put(celesta(mf(c[(q + 1) % 3] + 24), .9), s + spb / 2, .1 * gg)
        if q == 0: put(pad([mf(n + 12) for n in c], spb * 4, .2), s, .25 * gg)
    elif md == "goofy":                                            # oom-pah: tuba on 1/3, pizz chord on 2/4
        if q in (0, 2): put(tuba(mf(rt - 12 + (7 if q == 2 else 0))), s, .7 * gg); put(kick(), s, .35 * gg)
        else:
            for n in c: put(pizz(mf(n)), s, .16 * gg)
            put(snap(), s, .25 * gg)
        if q == 3 and bar % 2: put(reed(mf(c[2] + 12), .15), s + spb / 2, .3 * gg)
    elif md == "happy":                                            # bright major bounce
        hr, hc = HAPPY[bar % 4]
        if q in (0, 2): put(tuba(mf(hr - 12)), s, .6 * gg); put(kick(), s, .4 * gg)
        else:
            for n in hc: put(pizz(mf(n + 12)), s, .16 * gg)
        put(celesta(mf(hc[q % 3] + 24), .5), s + spb / 2, .1 * gg)
    elif md == "magic":
        put(celesta(mf([74, 77, 81, 86][q] + 12), 1.0), s, .2 * gg); put(celesta(mf([74, 77, 81, 86][q] + 7), 1.0), s + spb / 2, .14 * gg)
        if q == 0: put(pad([mf(62), mf(69), mf(74)], spb * 4.2, .3), s, .35 * gg)
    elif md == "hollow":
        if q == 0 and bar % 2 == 0: put(pad([mf(38), mf(44)], spb * 6, .05), s, .4 * gg)
        if q == 2: put(celesta(mf(75), 1.4), s, .15 * gg)
    elif md == "end":                                              # cheeky full sneak with drums, stop on the last wink
        if s > 41.75: continue
        put(reed(mf(WALK[b % 8]), .2), s, .55 * gg); put(kick(), s, .5 * gg if q in (0, 2) else 0)
        for n in c: put(pizz(mf(n + 12)), s + spb / 2, .14 * gg)
        put(snap(), s + spb / 2, .25 * gg)
mus = mus[:N]
for a, b in ((26.9, 28.62),):                                       # riser into the last curl
    n = int((b - a) * SR); q = filt(R.standard_normal(n), 400, 9000) * np.linspace(0, 1, n) ** 2.5 * .25 + .2 * sweep(150, 1200, b - a)[:n] * np.linspace(0, 1, n) ** 2
    put(q, a, 1.0)
for t, g in ((13.12, .5), (16.40, .4), (22.98, .4), (28.62, .55), (34.02, .35), (36.0, .6), (41.75, .5)): put(G["deep"](2.2), t, g)
for t in (16.40, 22.98, 28.62):                                     # comic "wrong" sting: tritone pizz stab after each curl
    for n in (50, 56): put(pizz(mf(n + 12), .4), t + .12, .3)
put(pizz(mf(62 + 12), .5), 41.75, .4); put(pizz(mf(69 + 12), .6), 41.75, .3); put(pizz(mf(74 + 12), .8), 41.75, .3)
mus = mus / np.max(np.abs(mus))
fade = np.ones(N); fl = int(.5 * SR); fade[-fl:] = np.linspace(1, .3, fl); mus *= fade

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
KEY = {"wishes", "mailman", "wet", "rhymes", "hand", "pocket", "monkey", "paw", "wrong", "fly", "inches", "ceiling", "school", "bunk",
       "normal", "sorry", "face", "undone", "forty"}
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
    if i >= len(words) - 4: shown = shown.upper()
    ass.append(f"Dialogue: 0,{ts(a)},{ts(e)},Cap,,0,0,0,,{TAG}{YEL if key else ''}{shown}"); prev_end = e
open(os.path.join(HERE, "caps.ass"), "w", encoding="utf8").write("\n".join(ass) + "\n")
print(f"{len(ev)} sfx; {len(words)} caps; dur {DUR:.2f}s; raw mix {J['input_i']} -> final {I2:.2f} LUFS")
