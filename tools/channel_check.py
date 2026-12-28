"""channel_check.py: how are the uploads doing against the channel's own normal?

    python tools/channel_check.py @YourHandle                       # or the UC... channel id
    python tools/channel_check.py @YourHandle --log results.csv     # also append today's numbers, to compare later

Reads YouTube's public feed for the channel: no key, no login, and it only holds the newest 15 uploads.
It shows each video against the channel's median (videos under 48 h old are left out of the median and not judged), the gaps
between uploads, and which video has earned a follow-up. Views alone can't say WHY a video stopped: for that open YouTube
Studio > Analytics > the Short, and read "Viewed vs swiped away" and "Average percentage viewed".
"""
import argparse, csv, datetime as dt, html, os, re, statistics, sys, urllib.error, urllib.parse, urllib.request

SETTLED_H = 48      # judge a video after this many hours
WIN = 2.0           # times the median that earns a follow-up...
WIN_FLOOR = 1000    # ...and at least this many views, so a channel with a tiny median does not chase noise
GAP_DAYS = 4        # a longer silence than this gets pointed out


def get(url):
    try:
        return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en"}), timeout=30).read().decode("utf8", "replace")
    except (urllib.error.URLError, TimeoutError) as e:
        sys.exit(f"could not read {url}: {e}")


def channel_id(who):
    m = re.search(r"UC[\w-]{22}", who)
    if m: return m[0]
    h = re.search(r"@[\w.\-]+", who)
    if not h: sys.exit("give a channel id (UC...) or a handle (@name)")
    page = get("https://www.youtube.com/" + urllib.parse.quote(h[0], safe="@"))
    m = re.search(r'"externalId":"(UC[\w-]{22})"', page) or re.search(r'/channel/(UC[\w-]{22})', page)
    return m[1] if m else sys.exit(f"no channel id found on the page for {h[0]}: pass the UC... id instead")


def videos(xml):
    out = []
    for e in re.findall(r"<entry>(.*?)</entry>", xml, re.S):
        g = lambda r: (re.search(r, e, re.S) or [None, ""])[1]
        out.append(dict(id=g(r"<yt:videoId>(.*?)<"), title=html.unescape(g(r"<title>(.*?)</title>")),
                        at=dt.datetime.fromisoformat(g(r"<published>(.*?)<")), views=int(g(r'views="(\d+)"') or 0),
                        likes=int(g(r'starRating count="(\d+)"') or 0)))
    return sorted(out, key=lambda v: v["at"])


def report(vs, now):
    for v in vs: v["h"] = (now - v["at"]).total_seconds() / 3600
    done = [v for v in vs if v["h"] >= SETTLED_H]
    med = statistics.median(v["views"] for v in done) if done else None
    lines = [f"{'uploaded':10} {'views':>9} {'x normal':>9} {'likes/1K':>9}  title"]
    for v in vs:
        x = "too new" if v["h"] < SETTLED_H else "-" if not med else f"{v['views'] / med:.1f}x"
        lines.append(f"{v['at']:%Y-%m-%d} {v['views']:>9,} {x:>9} {1000 * v['likes'] / v['views'] if v['views'] else 0:>9.0f}  {v['title'][:70]}")
    notes = []
    if med is None: notes.append("Nothing is 48 hours old yet, so there is no normal to compare with.")
    else:
        notes.append(f"Normal for this channel: {med:,.0f} views (median of {len(done)} settled videos).")
        wins = [v for v in done if v["views"] >= max(WIN * med, WIN_FLOOR)]
        for v in sorted(wins, key=lambda v: -v["views"]): notes.append(f'Follow this one up: "{v["title"][:70]}" ({v["views"] / med:.1f}x normal).')
        if not wins: notes.append(f"Nothing has reached {WIN:.0f}x normal and {WIN_FLOOR:,} views yet, so no idea has earned a Part 2: keep testing different rules.")
    for a, b in zip(vs, vs[1:]):
        d = (b["at"] - a["at"]).total_seconds() / 86400
        if d > GAP_DAYS: notes.append(f"{d:.0f}-day gap before \"{b['title'][:50]}\".")
    if vs and vs[-1]["h"] > GAP_DAYS * 24: notes.append(f"Last upload was {vs[-1]['h'] / 24:.0f} days ago.")
    return lines, notes


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("channel"); a.add_argument("--log", help="CSV to append today's numbers to")
    o = a.parse_args(); now = dt.datetime.now(dt.timezone.utc)
    xml = get("https://www.youtube.com/feeds/videos.xml?channel_id=" + channel_id(o.channel)); vs = videos(xml)
    if not vs: sys.exit("the feed has no videos")
    lines, notes = report(vs, now)
    print(html.unescape((re.search(r"<title>(.*?)</title>", xml) or [None, ""])[1])); print("\n".join(lines)); print(); print("\n".join(notes))
    if o.log:
        new = not os.path.exists(o.log)
        with open(o.log, "a", newline="", encoding="utf8") as f:
            w = csv.writer(f)
            if new: w.writerow(["checked", "video", "title", "hours_old", "views", "likes"])
            w.writerows([f"{now:%Y-%m-%dT%H:%MZ}", v["id"], v["title"], round(v["h"], 1), v["views"], v["likes"]] for v in vs)
        print(f"logged {len(vs)} rows to {o.log}")


if __name__ == "__main__":
    main()
