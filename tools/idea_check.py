"""idea_check.py: has this rule already been done to death? Run it BEFORE writing the script.

    python tools/idea_check.py "every family sets one extra chair at dinner"
    python tools/idea_check.py "it snows every Sunday" "nobody casts a shadow" --brief     # compare ideas
    python tools/idea_check.py "every family sets one extra chair at dinner" --match chair # count any title with this word

Searches YouTube once per idea (public results page, no key), keeps the titles that share the idea's main words, and
shows how many there are, how old they are and what they got. "In this town" is added to the search for you.

Read the count as "at least": it only sees the first page of results. An idea nobody has done isn't automatically good.
"""
import argparse, json, math, re, statistics, sys, time, urllib.error, urllib.parse, urllib.request

CROWDED, SOME = 8, 3      # this many similar titles on the first page
STOP = set("""in this town the a an and or of to at on is are was it its it's every everyone everybody nobody never always must you your
one my me i we our has have had not no can can't don't for from with that there when if do does sets set gets get makes make world
there's mine ours shorts short roblox story animation part but except who what why how all any so up out""".split())
UNIT = {"s": "second", "m": "minute", "min": "minute", "h": "hour", "d": "day", "w": "week", "mo": "month", "y": "year"}
AGE = {"second": 0, "minute": 0, "hour": 1 / 24, "day": 1, "week": 7, "month": 30, "year": 365}


def stems(text):
    return [w[:5] if len(w) > 5 else w.rstrip("s") for w in re.findall(r"[a-z0-9']+", text.lower().replace("\u2019", "'")) if w not in STOP and len(w) > 2]


def count(t):
    m = re.search(r"(\d[\d.,]*)\s*(thousand|million|billion|[KMB])?\b", t or "")
    return int(float(m[1].replace(",", "")) * {"t": 1e3, "k": 1e3, "m": 1e6, "b": 1e9}.get((m[2] or " ")[0].lower(), 1)) if m else 0


def age(t):
    """"5d ago" or "2 weeks ago" -> (days, "5 days")"""
    m = re.search(r"(\d+)\s*([a-z]+?)s? ago", t or "")
    u = m and (m[2] if m[2] in AGE else UNIT.get(m[2]))
    return (int(m[1]) * AGE[u], f"{m[1]} {u}{'' if m[1] == '1' else 's'}") if u else (None, "?")


def search(idea):
    q = re.sub(r"^\s*in this town,?\s*", "", idea, flags=re.I)
    url = "https://www.youtube.com/results?" + urllib.parse.urlencode({"search_query": "in this town " + q, "hl": "en", "gl": "US"})
    try:
        page = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en"}), timeout=30).read().decode("utf8", "replace")
    except (urllib.error.URLError, TimeoutError) as e:
        sys.exit(f"could not search YouTube: {e}")
    m = re.search(r"var ytInitialData = (\{.*?\});</script>", page, re.S)
    if not m: sys.exit("YouTube sent a page without results (it may be asking for a sign-in): search by hand, newest first")
    out, stack = {}, [json.loads(m[1])]
    while stack:
        o = stack.pop()
        if isinstance(o, list): stack.extend(o); continue
        if not isinstance(o, dict): continue
        # YouTube answers in one of two layouts, sometimes mixed
        k = re.match(r"(.*), ([^,]*(?:,\d{3})* views?.*)", (o.get("shortsLockupViewModel") or {}).get("accessibilityText") or "", re.S)
        if k:
            d, w = age(k[2]); out[k[1]] = dict(title=k[1], views=count(k[2]), days=d, age=w)
        v = o.get("videoRenderer")
        if v and v.get("title", {}).get("runs"):
            t = "".join(x["text"] for x in v["title"]["runs"]); d, w = age(v.get("publishedTimeText", {}).get("simpleText"))
            out[t] = dict(title=t, views=count(v.get("viewCountText", {}).get("simpleText")), days=d, age=w)
        stack.extend(o.values())
    if not out: sys.exit("YouTube's page had no videos this tool could read, which says nothing about the idea: search by hand, newest first")
    return list(out.values())


def similar(idea, found, match):
    want = set(stems(match or idea))
    if not want: sys.exit(f'"{idea}" has no main words to match: add --match with the one word that makes it different')
    need = 1 if match else math.ceil(len(want) * .6)
    return [v for v in found if len(want & set(stems(v["title"]))) >= need], want


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("ideas", nargs="+"); a.add_argument("--match", help="count titles with any of these words instead of the idea's own")
    a.add_argument("--brief", action="store_true", help="one line per idea")
    o = a.parse_args()
    for i, idea in enumerate(o.ideas):
        if i: time.sleep(2)
        same, want = similar(idea, search(idea), o.match); n = len(same)
        old = [v["views"] for v in same if v["days"] is None or v["days"] >= 1]
        med = f"median {statistics.median(old):,.0f} views" if old else "none over a day old"
        word = "CROWDED" if n >= CROWDED else "some" if n >= SOME else "open"
        print(f"{word:8} {n:3} similar, {med:26} {idea}")
        if o.brief: continue
        print(f"         matched on: {', '.join(sorted(want))}")
        for v in sorted(same, key=lambda v: -v["views"])[:12]: print(f"  {v['views']:>10,}  {v['age']:>10}  {v['title'][:90]}")
        if n >= CROWDED: print("  Many people have made this. Change the rule itself, not just the ending.")
        elif n >= SOME: print("  A few exist. Go ahead only if your catch and your picture are clearly different.")
        else: print("  Little or nothing like it on the first page. Now check it is a strong idea, not just an unused one.")


if __name__ == "__main__":
    main()
