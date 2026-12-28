"""new_film.py: scaffold a new film from templates/.

    python tools/new_film.py 17 robot "In this town, every robot is BANNED... except mine"

Creates
  17_robot/script.txt, 17_robot/publish.md, 17_robot/tex_robot.py, 17_robot/audio/, 17_robot/post/robot_post.py, 17_robot/post/final_robot.sh
  08_sister_blender/scripts/world_robot.py, scenes_robot.py, run_robot.py
Never overwrites an existing file. Then: write the script, make the voice, and run
  blender -b --python 08_sister_blender/scripts/run_robot.py -- qa1
"""
import os, re, sys

ROOT = os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
T = os.path.join(ROOT, "templates")


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    nn, film, title = sys.argv[1], sys.argv[2].lower(), sys.argv[3]
    if not re.fullmatch(r"\d{2}", nn): sys.exit("NN must be two digits, e.g. 17")
    if not re.fullmatch(r"[a-z][a-z0-9]*", film): sys.exit("name must be lower-case letters/digits, e.g. robot")
    if any(c in title for c in ':?*"<>|/\\'): sys.exit('the title becomes a file name: avoid : ? * " < > | / \\')
    rest = re.sub(r"^in this town,?\s*", "", title, flags=re.I)
    sub = {"{{NN}}": nn, "{{film}}": film, "{{Film}}": film.capitalize(), "{{FILM}}": film.upper(), "{{TITLE}}": title, "{{TITLE_REST}}": rest}
    S = os.path.join(ROOT, "08_sister_blender", "scripts")
    FD = os.path.join(ROOT, f"{nn}_{film}")
    plan = [("script.txt", os.path.join(FD, "script.txt")),
            ("publish.md", os.path.join(FD, "publish.md")),
            ("tex_film.py", os.path.join(FD, f"tex_{film}.py")),
            ("post_film.py", os.path.join(FD, "post", f"{film}_post.py")),
            ("final_film.sh", os.path.join(FD, "post", f"final_{film}.sh")),
            ("world_film.py", os.path.join(S, f"world_{film}.py")),
            ("scenes_film.py", os.path.join(S, f"scenes_{film}.py")),
            ("run_film.py", os.path.join(S, f"run_{film}.py"))]
    clash = [d for _, d in plan if os.path.exists(d)]
    if clash: sys.exit("already exists (not overwriting):\n  " + "\n  ".join(clash))
    for d in (os.path.join(FD, "audio"), os.path.join(FD, "post"), os.path.join(FD, "tex"), os.path.join(FD, "frames")):
        os.makedirs(d, exist_ok=True)
    for src, dst in plan:
        s = open(os.path.join(T, src), encoding="utf8").read()
        for k, v in sub.items(): s = s.replace(k, v)
        open(dst, "w", encoding="utf8", newline="\n").write(s)
        print("wrote", os.path.relpath(dst, ROOT))
    print(f"""
next:
  1. python tools/idea_check.py "{rest}"        (CROWDED? change the rule before going on)
     fill in "Before building" in {nn}_{film}/publish.md, write script.txt (first words "In this town,"), then
     python tools/story_check.py {nn}_{film}/script.txt        (add --format growth for the 62-85 s test format)
  2. voice -> {nn}_{film}/audio/narration.mp3 + narration_words.json   (see the skill, step 2)
  3. python {nn}_{film}/tex_{film}.py
  4. blender -b --python 08_sister_blender/scripts/run_{film}.py -- qa1 "" --rebuild
  5. python 08_sister_blender/scripts/sheet_my.py {nn}_{film}/frames/qa1""")


if __name__ == "__main__":
    main()
