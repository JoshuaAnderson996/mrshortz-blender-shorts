"""music_my.py: quirky pizzicato bed (same synth style as roblox-family-shorts audio_core) for the sister short,
ducked under the narration, then VO + SFX + music -> mix.wav at exactly -14 LUFS (two-pass: measure, gain, limit)."""
import json, os, re, subprocess, wave, numpy as np
from scipy.signal import butter, sosfilt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, "09_post")
SR = 48000; R = np.random.default_rng(11)
src = open(os.path.join((os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))), "vendor", "audio_core.py"), encoding="utf8").read().splitlines()
G = dict(np=np, butter=butter, sosfilt=sosfilt, SR=SR, R=R); exec("\n".join(src[7:119]), G)
t_, env, filt, thud = G["t_"], G["env"], G["filt"], G["thud"]

def rd(p):
    x = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(x, np.float32).astype(float)
vo = rd(os.path.join(ROOT, "03_audio", "narration.mp3")); sfx = rd(os.path.join(OUT, "sfx.wav"))
DUR = 1135 / 24; N = int(DUR * SR)
vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]; sfx = np.pad(sfx, (0, max(0, N - len(sfx))))[:N]

BPM = 128; bars = round(DUR / (4 * 60 / BPM)); spb = DUR / (bars * 4)
mus = np.zeros(N + SR * 3)
def pluck(f, d=.35, br=1):
    t = t_(d); return (np.sin(2*np.pi*f*t) + .5*np.sin(2*np.pi*2*f*t)*np.exp(-t*14) + .25*np.sin(2*np.pi*4*f*t)*np.exp(-t*30)*br) * np.exp(-t*9) * env(len(t), .003, .08)
def mput(x, beat, g):
    i = int(beat * spb * SR)
    if 0 <= i < len(mus): mus[i:i + len(x)] += x[:len(mus) - i] * g
mf = lambda m: 440 * 2 ** ((m - 69) / 12)
CH = [(48, [60, 64, 67]), (45, [57, 60, 64]), (53, [60, 65, 69]), (43, [59, 62, 67])]
ME = [[72, None, 76, None, 79, 76, None, 74], [72, None, 69, None, 72, None, 76, None],
      [77, None, 76, 74, None, 72, None, 69], [71, None, 74, None, 79, None, 77, 74]]
# sparse "lullaby" bars while she naps (She pointed at Grandma... -> Then three hours), full groove elsewhere
words = json.load(open(os.path.join(ROOT, "03_audio", "narration_words.json")))
def wt(word, after=0.0):
    return next(a for w, a, b in words if re.sub(r"[^a-z]", "", w.lower()) == word and a >= after)
NAP = (wt("nap", 40) - 0.15, wt("now", 44) - 0.1)
sparse = lambda s: NAP[0] <= s < NAP[1]
for b in range(bars):
    root, c = CH[b % 4]
    last = b == bars - 1
    for q in range(4):
        s = (b * 4 + q) * spb; bt = b * 4 + q
        if last:
            if q == 0:
                mput(pluck(mf(root), 1.2, 0), bt, .6)
                for n in c: mput(pluck(mf(n + 12), 1.0), bt, .18)
            continue
        if sparse(s):
            if q in (0, 2): mput(pluck(mf(c[q // 2] + 12), .9, 0), bt, .16)
            continue
        mput(pluck(mf(root if q % 2 == 0 else root + 7), .4, 0), bt, .5)
        for n in c: mput(pluck(mf(n), .16), bt + .5, .13)
        for e in (0, 1):
            m = ME[b % 4][q * 2 + e]
            if m and (b % 8 < 6 or b % 2 == 0): mput(pluck(mf(m), .3), bt + e * .5, .22)
        mput(filt(R.standard_normal(int(.04 * SR)), 6000, None) * np.exp(-t_(.04) * 90), bt + .5, .07)
        if q % 2 == 0: mput(thud(60, .15), bt, .22)
mus = filt(mus[:N], 60, 9000); mus /= np.max(np.abs(mus))
# duck under the voice (same envelope as audio_core: ~-10 dB while talking, back up in the gaps)
k = int(.06 * SR); g = np.convolve((np.abs(vo) > .02).astype(float), np.ones(k) / k, "same"); g = np.minimum(1, g * 3)
a = int(.15 * SR); g = np.convolve(g, np.ones(a) / a, "same")
music = mus * .36 * (1 - .68 * g)
fade = np.ones(N); fl = int(.08 * SR); fade[:fl] = np.linspace(0, 1, fl); music *= fade
mix = (vo + sfx * .55 * (1 - .22 * g) + music) * .7
def save(n, x):
    o = wave.open(os.path.join(OUT, n), "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR)
    o.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()); o.close()
save("music.wav", music); save("mix_raw.wav", mix)
j = subprocess.run(["ffmpeg", "-i", os.path.join(OUT, "mix_raw.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
J = json.loads(j[j.rindex("{"):j.rindex("}") + 1])
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(OUT, "mix_raw.wav"), "-af",
                f"volume={-14 - float(J['input_i'])}dB,alimiter=limit=0.84:level=0:attack=3:release=60", "-ar", "48000", "-ac", "2",
                os.path.join(OUT, "mix.wav")], check=True)
# the limiter shaves ~1.3 dB of loudness: measure again and top up once
m = subprocess.run(["ffmpeg", "-hide_banner", "-i", os.path.join(OUT, "mix.wav"), "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
I2 = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", m)[-1])
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(OUT, "mix.wav"), "-af", f"volume={-14 - I2}dB,alimiter=limit=0.89:level=0:attack=3:release=60",
                os.path.join(OUT, "mix2.wav")], check=True); os.replace(os.path.join(OUT, "mix2.wav"), os.path.join(OUT, "mix.wav"))
print(f"music: {bars} bars @ {60 / spb:.1f} bpm, nap section {NAP[0]:.2f}-{NAP[1]:.2f}s; raw mix {J['input_i']} LUFS -> -14")
