"""make_voice.py: ElevenLabs "Roger" narration -> speed trick -> word timings.

    python 04_blender/scripts/make_voice.py [script.txt]

1. Reads the API key from ../../.elevenlabs_key (never printed).
   (Or skip ElevenLabs: put any TTS/recorded take at $VOICE_DIR/$VOICE_RAW first and it is used as-is.)
2. Finds the voice named $VOICE_NAME (default "Roger") in your ElevenLabs library and reads the whole script in ONE take
   -> 03_audio/narration_raw.mp3   (skipped if it already exists; delete it to regenerate and spend credits again)
3. Speed trick from templates/voice-settings.txt: 1.5x speed, +45% pitch -> 03_audio/narration.mp3
4. faster-whisper word timestamps -> 03_audio/narration_words.json, and prints each sentence with its times.
"""
import json, os, re, subprocess, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AUD = os.environ.get("VOICE_DIR") or os.path.join(ROOT, "03_audio")
SCRIPT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "02_script", "script.txt")
RAW, OUT, WORDS = (os.path.join(AUD, n) for n in (os.environ.get("VOICE_RAW", "narration_raw.mp3"), "narration.mp3", "narration_words.json"))
SPEED, PITCH = float(os.environ.get("VOICE_SPEED", 1.5)), 1.45


def key():
    p = os.path.join(ROOT, ".elevenlabs_key")
    if not os.path.exists(p): sys.exit("no .elevenlabs_key in " + ROOT)
    return open(p).read().strip()


def api(path, body=None):
    h = {"xi-api-key": key(), "Accept": "application/json" if body is None else "audio/mpeg"}
    data = None
    if body is not None:
        h["Content-Type"] = "application/json"; data = json.dumps(body).encode()
    r = urllib.request.urlopen(urllib.request.Request("https://api.elevenlabs.io" + path, data=data, headers=h), timeout=300)
    return r.read()


VOICE_NAME = os.environ.get("VOICE_NAME", "Roger")   # any voice in your ElevenLabs library


def roger_id():
    vs = json.loads(api("/v1/voices"))["voices"]
    for v in vs:
        if v["name"].split(" - ")[0].strip().lower() == VOICE_NAME.lower():
            return v["voice_id"], v["name"]
    sys.exit(f"no voice named {VOICE_NAME} in your ElevenLabs voices: " + ", ".join(v["name"] for v in vs[:30]))


def tts(text):
    vid, name = roger_id()
    print("voice:", name, flush=True)
    audio = api(f"/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
                {"text": text, "model_id": "eleven_multilingual_v2"})
    os.makedirs(AUD, exist_ok=True); open(RAW, "wb").write(audio)


MAX_PAUSE = float(os.environ.get("VOICE_MAXPAUSE", 0.55))   # seconds of silence kept between lines in the RAW take (= ~0.37 s after the 1.5x speed-up, like the Roger VO)


def tighten(src, dst, thresh_db=-40.0, max_pause=MAX_PAUSE):
    """cap every pause longer than max_pause (keeps the start/end of each pause so breaths are not clipped)."""
    import numpy as np, wave
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-f", "f32le", "-ac", "1", "-ar", "48000", "-"],
                                     capture_output=True, check=True).stdout, np.float32)
    hop = 480; n = len(x) // hop
    db = 20 * np.log10(np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    quiet = db < thresh_db; keep = np.ones(len(x), bool); i = 0; cut = 0.0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]: j += 1
            L = (j - i) * hop / 48000
            lim = max_pause if (i > 0 and j < n) else 0.08          # leading/trailing silence -> almost none
            if L > lim:
                a = i * hop + int(lim / 2 * 48000); b = j * hop - int(lim / 2 * 48000)
                keep[a:b] = False; cut += (b - a) / 48000
            i = j
        else:
            i += 1
    y = (np.clip(x[keep], -1, 1) * 32767).astype(np.int16)
    w = wave.open(dst, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes(y.tobytes()); w.close()
    return cut


def speed_trick():
    # +45% pitch (asetrate) then bring tempo to 1.5x overall (atempo = speed / pitch)
    tight = os.path.join(AUD, "narration_tight.wav")
    print(f"pauses capped at {MAX_PAUSE}s: cut {tighten(RAW, tight):.2f}s", flush=True)
    af = f"aresample=48000,asetrate={int(48000 * PITCH)},aresample=48000,atempo={SPEED / PITCH:.6f}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tight, "-af", af, "-b:a", "192k", OUT], check=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


def align(text):
    from faster_whisper import WhisperModel
    import numpy as np
    m = WhisperModel("small.en", device="cpu", compute_type="int8")
    # decode with ffmpeg ourselves (faster-whisper's own decoder breaks on newer PyAV versions)
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", OUT, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    # no initial_prompt / no conditioning: with them whisper skipped the opening and hallucinated repeats
    segs, _ = m.transcribe(np.frombuffer(pcm, np.float32), word_timestamps=True, condition_on_previous_text=False)
    heard = [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for s in segs for w in s.words]
    # force-align onto the SCRIPT words: matched words take whisper's times, unmatched ones are interpolated
    import difflib
    norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    script = text.split()
    sm = difflib.SequenceMatcher(None, [norm(w) for w in script], [norm(w[0]) for w in heard], autojunk=False)
    t = [None] * len(script)
    for a, b, size in sm.get_matching_blocks():
        for k in range(size): t[a + k] = (heard[b + k][1], heard[b + k][2])
    matched = sum(x is not None for x in t)
    for i in range(len(script)):
        if t[i] is None:
            p = next((t[j] for j in range(i - 1, -1, -1) if t[j]), (0.0, 0.0))
            q = next(((j, t[j]) for j in range(i + 1, len(script)) if t[j]), None)
            if q:
                gap = [k for k in range(i, q[0])]; step = (q[1][0] - p[1]) / (len(gap) + 1)
                t[i] = (round(p[1] + step * (gap.index(i) + .2), 3), round(p[1] + step * (gap.index(i) + 1), 3))
            else:
                t[i] = (p[1], round(p[1] + 0.3, 3))
    words = [[w, a, b] for w, (a, b) in zip(script, t)]
    print(f"whisper heard {len(heard)} words; {matched}/{len(script)} script words matched, rest interpolated")
    json.dump(words, open(WORDS, "w"), indent=0)
    i = 0
    for sent in re.findall(r"[^.!?]+[.!?\"]*", text):
        n = len(sent.split())
        if not n or i >= len(words): continue
        a, b = words[i][1], words[min(i + n, len(words)) - 1][2]
        print(f"{a:6.2f}-{b:6.2f}  {sent.strip()}"); i += n
    print(len(words), "words aligned;", len(text.split()), "in script")


if __name__ == "__main__":
    text = " ".join(open(SCRIPT, encoding="utf-8").read().split())
    if not os.path.exists(RAW): tts(text)
    print(f"raw {dur(RAW):.2f}s", flush=True)
    speed_trick(); print(f"narration {dur(OUT):.2f}s (target ~48 s for the sister script)", flush=True)
    align(text)
