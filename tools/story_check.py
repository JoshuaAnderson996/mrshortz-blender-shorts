"""story_check.py: read a script before you pay for its voice or stage a single shot.

    python tools/story_check.py 17_robot/script.txt                  # the 40-48 s house format
    python tools/story_check.py 17_robot/script.txt --format growth  # the 62-85 s test format
    python tools/story_check.py */script.txt --brief                 # one line per film

It counts things (length, pace, when the catch and the narrator turn up, what repeats) and prints the
questions only a person can answer. It does NOT predict views. The ranges were set from 7 finished MrShortz films and
7 posts by a big channel in this niche, and even on those the score doesn't sort hits from flops: the best-viewed
MrShortz film scores lowest, and a 49K-view post ties a 2.3M one. Use it to catch slips (too long, narrator arrives
late, nothing repeats), not to choose between ideas.
If audio/narration_words.json sits beside the script and still matches it, the real word timings are used instead of an estimate.
The formats are explained in skills/blender-roblox-story-shorts/references/growth.md.
"""
import argparse, collections, json, os, re, sys

# words: (min, max) | secs: (min, max) | wps: pace after the speed-up | hook/me: latest second each should arrive | refrain: fewest repeats
FORMATS = {
    "house": dict(words=(170, 205), secs=(37, 49), wps=(3.8, 4.7), est=4.2, hook=6.0, me=10.0, refrain=3),
    "growth": dict(words=(215, 275), secs=(62, 85), wps=(2.9, 3.7), est=3.3, hook=8.0, me=8.0, refrain=4),
}
# The hook needs a ban, a danger, or a catch that singles the narrator out. Plain word lists: add your story's own with --hook.
HOOK = set("""never don't can't cannot mustn't illegal banned forbidden nobody won't monster monsters creature beast ghost shadow
shadows die dies died dead death kill kills killed eat eats eaten bite bites take takes taken steal steals stole gone vanish vanishes vanished
disappear disappears disappeared missing lost trapped locked chase chases chased hunt hunts hunted scream screams screamed blood teeth claws
danger dangerous curse cursed punish punished arrested jail alone run hide""".split())
CATCH = ["except me", "except for me", "but me", "only i", "only my", "only me", "the catch", "my fault", "not allowed", "aren't allowed",
         "isn't allowed", "you're out", "against the law", "has to", "have to"]
ME = {"i", "me", "my", "i'm", "i've", "i'd", "i'll", "mine", "we", "us", "our"}
STOP = set("""the a an and or of to in it is was he she his her hers him they them their you your at on for with that this but so then had
have has not no said one all every just up out by from as be are were if when what how who its it's he's she's i'd didn't don't can't
into still there here now even like got get him down over back after before never nobody town day night mom dad""".split()) | ME


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("\u2019", "'")).strip("'")


def timed(path, text, wps):
    """[(word, start)] from the real narration if it matches this script, else an even estimate."""
    words = text.split()
    p = os.path.join(os.path.dirname(os.path.abspath(path)), "audio", "narration_words.json")
    if os.path.exists(p):
        W = json.load(open(p, encoding="utf8"))
        if [norm(w[0]) for w in W] == [norm(w) for w in words]:
            return [(w[0], w[1]) for w in W], W[-1][2], True
    return [(w, i / wps) for i, w in enumerate(words)], len(words) / wps, False


def refrain(low):
    """the most repeated sound: a word said back to back ("clap clap clap") or a story word that keeps coming back."""
    c = collections.Counter(w for w in low if len(w) > 2 and w not in STOP)
    return c.most_common(1)[0] if c else ("", 0)


def hook_at(T, low, bag, phrases):
    """(second, the words) of the first ban, danger or catch."""
    for i, (_, t) in enumerate(T):
        for ph in phrases:
            k = ph.split()
            if low[i:i + len(k)] == k: return t, ph
        if low[i] in bag: return t, low[i]
    return None, None


def check(path, fmt, extra):
    F = FORMATS[fmt]
    text = " ".join(open(path, encoding="utf8").read().split())
    if not text: sys.exit(f"{path} is empty")
    if "{{" in text or "Write ~180-200 words" in text: sys.exit(f"{path} is still the template: write the story first")
    T, dur, real = timed(path, text, F["est"])
    low = [norm(w) for w, _ in T]; n = len(low); wps = n / dur
    m = next((t for (_, t), w in zip(T, low) if w in ME), None); word, times = refrain(low)
    d, dword = hook_at(T, low, HOOK, CATCH + extra)
    sents = [s.strip() for s in re.findall(r"[^.!?]+[.!?]+[\"\u201d]?|[^.!?]+$", text) if s.strip()]
    longest = max(sents, key=lambda s: len(s.split()))
    rng = lambda v, r: r[0] <= v <= r[1]
    at = lambda t: "never" if t is None else f"{t:.1f}s"
    src = "real timings" if real else f"estimate at {F['est']} words/s"
    rows = [
        (low[:3] == ["in", "this", "town"], "opens on the rule", " ".join(text.split()[:8]) + " ..."),
        (rng(n, F["words"]), "word count", f"{n} (aim for {F['words'][0]}-{F['words'][1]})"),
        (rng(dur, F["secs"]), "length", f"{dur:.0f}s, {src} (aim for {F['secs'][0]}-{F['secs'][1]}s)"),
        (d is not None and d <= F["hook"], "ban, danger or catch early", f"{at(d)}{f' ({dword})' if dword else ''} (by {F['hook']:.0f}s)"),
        (m is not None and m <= F["me"], "narrator is in it early", f"{at(m)} (by {F['me']:.0f}s)"),
        (times >= F["refrain"], "something repeats", f'"{word}" x{times} (at least {F["refrain"]})'),
        (len(longest.split()) <= 18, "sentences stay short", f"longest is {len(longest.split())} words (18 at most)"),
    ]
    if real: rows.insert(3, (rng(wps, F["wps"]), "pace", f"{wps:.1f} words/s (aim for {F['wps'][0]}-{F['wps'][1]})"))
    return rows, sents


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("scripts", nargs="+"); a.add_argument("--format", choices=FORMATS, default="house")
    a.add_argument("--hook", default="", help="extra hook words or phrases for this story, comma separated (e.g. \"grumbelow,it counts us\")")
    a.add_argument("--brief", action="store_true", help="one line per script")
    o = a.parse_args(); extra = [" ".join(norm(w) for w in ph.split()) for ph in o.hook.split(",") if ph.strip()]
    for p in o.scripts:
        rows, sents = check(p, o.format, extra); ok = sum(r[0] for r in rows)
        if o.brief:
            print(f"{ok}/{len(rows)}  {p}" + ("" if ok == len(rows) else "  look at: " + ", ".join(r[1] for r in rows if not r[0]))); continue
        print(f"\n{p}  [{o.format} format]  {ok}/{len(rows)}")
        for good, name, info in rows: print(f"  {'ok  ' if good else 'LOOK'}  {name:26} {info}")
        print("  Answer these yourself:")
        print("    - Frame 1, sound off: can a stranger see what is strange or dangerous, with a kid beside it?")
        print(f'    - The last line is "{sents[-1]}" ' + ("Does it leave a question people will argue about?" if o.format == "growth"
              else "Did an earlier shot plant it, and is it still a surprise?"))
        print("    - What does the narrator lose if the rule is broken? Say it in one sentence.")
        print("    - Has this rule already been done to death this month? (search it, sort by upload date)")
    print("\nThis counts words. It can't tell you whether the idea is good, and it doesn't predict views.")


if __name__ == "__main__":
    main()
