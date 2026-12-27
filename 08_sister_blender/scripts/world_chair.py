"""
world_chair.py: props for "In this town, we always set one EXTRA chair".
exec AFTER my_chars, world_my, world_whistle, world_gremlin, world_court, world_paw, world_snow, world_xmas, world_lucia (helpers only).
build_chair_world()  (run_chair.py calls it once, then caches the result in 17_chair/ChairCast.blend; pass --rebuild after edits)

Helpers you can use (see skills/blender-roblox-story-shorts/references/world-and-street.md):
  coll(name) / box(C, name, size, center, mat, bevel, rot) / cyl(C, name, r, h, center, mat, n, r2, rot) / plane(C, name, w, h, center, mat, rot)
  mat("#hex", rough, emit, metal)            world_my
  empty(C, name, loc, parent)                 world_whistle      ch(obj, parent) -> obj      world_gremlin
  xemit(name, col, strength)                  world_xmas         ico_mesh / mesh_obj / cat(C)  world_lucia
  pup(C, name, col=i, s=1.0)                  world_whistle (blocky dog)
Every prop = an empty root (origin at its foot) + child meshes, parked at OFF until the scenes place it.
Never name props PR_*, FX_*, CHALK_* or TIMER_* (clear_anim() hides those).
"""
import bpy, bmesh, math, os, random
from mathutils import Vector

CHAIR_TEX = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/17_chair/tex/"
OFF = (0, 900, -50)


def tmat(fn, emit=0.0, alpha=False, rough=0.7, fallback="#f2eee4"):
    """image-texture material from 17_chair/tex/<fn> (made by tex_chair.py); a plain colour if the PNG is missing."""
    key = "CHAIR_" + fn + str(emit) + str(alpha)
    if key in bpy.data.materials: return bpy.data.materials[key]
    if not os.path.exists(CHAIR_TEX + fn):
        print("missing texture", fn, "- run python 17_chair/tex_chair.py"); return mat(fallback, rough)
    m = bpy.data.materials.new(key); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(CHAIR_TEX + fn, check_existing=True); t.extension = 'CLIP'
    t.image.pack()                                  # keep the cast file self-contained
    L.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if emit:
        L.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    if alpha:
        L.new(t.outputs["Alpha"], b.inputs["Alpha"])
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    return m


ROOM = (900.0, 0.0, 0.0)      # the dining room, far from the street


def chair(C, name, m, s=1.0):
    root = empty(C, name, OFF)
    ch(box(C, name + "_Seat", (0.5 * s, 0.5 * s, 0.07), (0, 0, 0.45), m, 0.02), root)
    for x in (-0.2, 0.2):
        for y in (-0.2, 0.2):
            ch(box(C, name + "_Leg", (0.06, 0.06, 0.45), (x * s, y * s, 0.22), m, 0.01), root)
        ch(box(C, name + "_Post", (0.06, 0.06, 0.75), (x * s, 0.22 * s, 0.82), m, 0.01), root)
    for z in (0.75, 0.95, 1.13):
        ch(box(C, name + "_Slat", (0.42 * s, 0.04, 0.09), (0, 0.22 * s, z), m, 0.01), root)
    return root


def grumbelow(C, name="CHAIR_GRUMB"):
    """The monster: a round, mossy heap with one amber eye on a stalk, long trailing arms and a brass bell.
    Origin at the foot, faces -Y, ~2.1 m tall. Pivots: _EYE (turn / nod the stalk), _ARM_L / _ARM_R (at the shoulders)."""
    rnd = random.Random(17)
    moss = [mat("#1f5f57", 0.95), mat("#2c7a68", 0.95), mat("#17463f", 0.95), mat("#6f9440", 0.95)]
    skin, brass, blk = mat("#173a38", 0.8), mat("#d9a032", 0.25, 0.0, 1.0), mat("#0b0b0d", 0.15)
    root = empty(C, name, OFF)

    def blobs(n, c, r, size):
        pts = []
        for i in range(n):                                   # even spread over an ellipsoid, jittered
            z = 1 - 2 * (i + .5) / n; a = i * 2.39996; q = math.sqrt(1 - z * z)
            j = rnd.uniform(.94, 1.05)
            pts.append((c[0] + r[0] * q * math.cos(a) * j, c[1] + r[1] * q * math.sin(a) * j, c[2] + r[2] * z * j, rnd.uniform(.7, 1.3) * size))
        rnd.shuffle(pts); return pts
    body = blobs(420, (0, 0, .78), (.74, .62, .76), 1.0) + blobs(120, (0, 0, .2), (.86, .74, .2), 1.0)
    mesh_obj(C, name + "_Body", ico_mesh(name + "_Body", body, .105, moss, 2), (0, 0, 0), root)
    ch(cyl(C, name + "_Core", .62, 1.2, (0, 0, .75), skin, 24, .4), root)
    eye = empty(C, name + "_EYE", (0, -.05, 1.45), root)
    ch(cyl(C, name + "_Stalk", .13, .42, (0, 0, .16), skin, 16, .1), eye)
    ball = mesh_obj(C, name + "_Ball", ico_mesh(name + "_Ball", [(0, 0, 0, 1)], .31, [xemit("CHAIR_Amber", (1.0, .22, .01), .9)], 4), (0, 0, .52), eye)
    ch(cyl(C, name + "_Pupil", .12, .05, (0, -.29, .52), blk, 32, .1, (90, 0, 0)), eye)
    mesh_obj(C, name + "_Glint", ico_mesh(name + "_Glint", [(0, 0, 0, 1)], .035, [xemit("CHAIR_Glint", (1, 1, 1), 4)], 2), (.07, -.335, .6), eye)
    lid = [(.33 * math.cos(a) * .98, .33 * math.sin(a) * .98, .1, rnd.uniform(.8, 1.2)) for a in [k * .33 for k in range(19)]]
    lid += blobs(40, (0, .02, .14), (.27, .27, .17), 1.0)
    mesh_obj(C, name + "_Lid", ico_mesh(name + "_Lid", lid, .075, moss, 2), (0, 0, .6), eye)
    for sx, tag in ((-1, "_ARM_L"), (1, "_ARM_R")):
        arm = empty(C, name + tag, (sx * .66, -.12, 1.0), root)
        pts = [(sx * .30 * math.sin(k / 13 * 2.2), -.62 * (k / 13) ** 1.4, -.42 * math.sin(k / 13 * 1.9), 1.25 - .035 * k) for k in range(14)]
        mesh_obj(C, name + tag + "_M", ico_mesh(name + tag, pts, .115, moss, 2), (0, 0, 0), arm)
        x, y, z, _ = pts[-1]
        fing = [(x + dx, y - .1 - d, z - .03 * d, .8 - d * 1.5) for dx in (-.09, 0, .09) for d in (0, .06, .12)]
        mesh_obj(C, name + tag + "_H", ico_mesh(name + tag + "_H", fing, .06, [skin], 2), (0, 0, 0), arm)
        if sx == 1:
            b = empty(C, name + "_BELL", (x, y - .16, z - .06), arm)
            ch(cyl(C, name + "_BellCup", .13, .17, (0, 0, -.12), brass, 28, .055), b)
            ch(cyl(C, name + "_BellRim", .145, .025, (0, 0, -.2), brass, 28), b)
            mesh_obj(C, name + "_Clap", ico_mesh(name + "_Clap", [(0, 0, 0, 1)], .035, [blk], 2), (0, 0, -.225), b)
    return root


def dining_room(C):
    X, Y, Z = ROOM
    root = empty(C, "CHAIR_ROOM", OFF)
    wood, dark, wall, trim = mat("#7a4a28", .5), mat("#4a2b1a", .55), mat("#7d4f7a", .9), mat("#e8d8bd", .7)
    ch(box(C, "CHAIR_Floor", (9, 9, .1), (0, 0, -.05), dark, 0), root)
    ch(box(C, "CHAIR_Back", (9, .1, 4.4), (0, 3.2, 2.2), wall, 0), root)
    for x in (-3.6, 3.6): ch(box(C, "CHAIR_Side", (.1, 9, 4.4), (x, 0, 2.2), wall, 0), root)
    ch(box(C, "CHAIR_Ceil", (9, 9, .1), (0, 0, 4.0), mat("#3a2433", .9), 0), root)
    for z in (-1.6, 0, 1.6): ch(box(C, "CHAIR_Beam", (9, .22, .22), (0, z, 3.86), dark, .02), root)
    for i in range(-8, 9): ch(box(C, "CHAIR_Stripe", (.12, .02, 4.4), (i * .42, 3.14, 2.2), mat("#91608b", .9), 0), root)
    ch(box(C, "CHAIR_Rail", (9, .06, .12), (0, 3.12, 1.0), trim, .01), root)
    # chimney breast and dark fireplace: where it comes from
    ch(box(C, "CHAIR_Chimney", (1.9, .5, 4.4), (0, 2.95, 2.2), mat("#8b8078", .95), .03), root)
    ch(box(C, "CHAIR_Hearth", (1.15, .1, 1.05), (0, 2.68, .53), mat("#070608", 1), 0), root)
    ch(box(C, "CHAIR_Mantel", (2.2, .75, .12), (0, 2.85, 1.45), wood, .02), root)
    ch(cyl(C, "CHAIR_Clock", .26, .07, (0, 2.64, 2.15), trim, 32, None, (90, 0, 0)), root)
    ch(box(C, "CHAIR_Hour", (.035, .02, .16), (-.055, 2.59, 2.095), dark, 0), root)
    bpy.data.objects["CHAIR_Hour"].rotation_euler = (0, math.radians(60), 0)
    ch(box(C, "CHAIR_Min", (.025, .02, .2), (0, 2.59, 2.24), dark, 0), root)
    ch(box(C, "CHAIR_Table", (3.6, 1.15, .08), (0, 0, .62), wood, .03), root)
    ch(box(C, "CHAIR_Cloth", (1.0, 1.2, .02), (0, 0, .665), mat("#b8322f", .9), .005), root)
    for x in (-1.6, 1.6):
        for y in (-.42, .42): ch(box(C, "CHAIR_TLeg", (.1, .1, .6), (x, y, .3), wood, .02), root)
    for i, x in enumerate((-1.35, -.68, 0, .68, 1.35)):
        ch(cyl(C, "CHAIR_Plate", .19, .02, (x, .22, .68), trim, 32, .21), root)
        if i != 2: ch(cyl(C, "CHAIR_Soup", .14, .012, (x, .22, .694), mat("#d9702a", .3), 32), root)
    ico = mesh_obj(C, "CHAIR_Meatball", ico_mesh("CHAIR_Meatball", [(0, 0, 0, 1)], .08, [mat("#6b3218", .7)], 2), (0, .22, .75), root)
    ch(cyl(C, "CHAIR_Shade", .34, .24, (0, -.3, 3.25), mat("#e0b050", .8, .8), 32, .14), root)
    return root


def build_chair_world():
    C = coll("CHAIR")
    dining_room(C); grumbelow(C)
    chair(C, "CHAIR_EXTRA", mat("#d8b36a", .5), 1.5)
    if not bpy.data.objects.get("CHAIR_LAMP"):
        L = bpy.data.lights.new("CHAIR_LAMP", 'POINT'); L.color = (1, .72, .42); L.energy = 0; L.shadow_soft_size = .25
        C.objects.link(bpy.data.objects.new("CHAIR_LAMP", L))
    return C
