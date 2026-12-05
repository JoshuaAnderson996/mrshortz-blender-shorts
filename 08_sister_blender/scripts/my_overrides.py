"""
my_overrides.py: exec AFTER sister-pipeline scripts (anim_core, autocam2, scenes, scenes2) when running them on MY cast
(my_chars.py) and MY sets (world_my.py). Changes only what differs from the reference build:
  * F(t): the scenes are written in seconds of the reference Roger VO (48.33 s). F() now warps those times onto the
    Archie narration (03_audio/narration_words.json) through 36 anchors = the shot cuts, so every shot lands on its line.
  * pigeon_setup / pigeon_nla: my kit pigeon (PIGEONB_ROOT + mesh_0) with a keyed peck/bob instead of an NLA clip.
  * post_fix: prop sizes + hand placement for my rig (bones: Y along the limb, Z forward), no Roblox-asset tweaks.
"""
import bpy, math, json, os
from mathutils import Vector

# reference cut time -> my narration time (seconds)
WARP = [(0.0, 0.0), (1.80, 2.20), (2.75, 2.84), (5.20, 5.45), (6.55, 6.30), (7.40, 7.17), (8.25, 7.95), (9.70, 9.35),
        (10.80, 10.57), (12.15, 11.71), (14.25, 14.22), (15.15, 15.08), (17.05, 17.00), (18.45, 18.45), (20.47, 20.05),
        (21.95, 21.12), (23.70, 22.58), (25.20, 24.05), (26.29, 25.25), (28.80, 27.75), (29.85, 29.15), (30.55, 29.75),
        (31.15, 30.45), (32.25, 31.40), (33.95, 32.95), (35.45, 35.00), (36.65, 36.00), (37.95, 37.20), (38.85, 38.10),
        (40.34, 39.78), (41.65, 40.95), (42.65, 41.65), (43.40, 42.52), (44.35, 43.68), (45.59, 44.83), (47.20, 46.03),
        (48.33, 47.20)]


def warp(t):
    for (a0, b0), (a1, b1) in zip(WARP, WARP[1:]):
        if t <= a1:
            return b0 + (t - a0) * (b1 - b0) / (a1 - a0) if a1 > a0 else b0
    a0, b0 = WARP[-1]; return b0 + (t - a0)


def F(t):
    return int(round(warp(t) * FPS)) + 1


def pigeon_setup():
    root = bpy.data.objects["PIGEONB_ROOT"]; root.animation_data_clear()
    m = bpy.data.objects["mesh_0"]; m.animation_data_clear()
    return root, m


def pigeon_nla(m, clips):
    """peck + bob on the pigeon mesh for each (name, t0, t1) span."""
    for _, t0, t1 in clips:
        f, i = F(t0), 0
        while f < F(t1):
            m.rotation_euler = (math.radians(18 if i % 2 else -4), 0, math.radians(180)); m.keyframe_insert("rotation_euler", frame=f)
            m.location = (0, 0, 0.03 if i % 2 else 0.0); m.keyframe_insert("location", frame=f)
            f += 5; i += 1


# held props: (bone-space offset in studs, rotation deg, scale multiplier). Hand bones point down the arm (Y), Z = palm/forward.
HELD = {"PR_Ball": ((0, 0.6, -0.25), (0, 0, 0), 0.95), "PR_Ball_S": ((0, 0.55, 0.6), (0, 0, 0), 1.3),
        "PR_Ball_K": ((0, 0.55, 0.6), (0, 0, 0), 1.3), "PR_Backpack_B": ((0, 0.95, 0.15), (0, 0, 0), 1.3),
        "PR_Backpack_N": ((0, 0.35, 0.62), (0, 0, 180), 1.05), "PR_Money_R": ((0, 0.85, 0.2), (180, 0, 0), 1.4),
        "PR_Money_S": ((0, 0.85, 0.2), (180, 0, 0), 1.4), "PR_Chips_S": ((0, 0.3, 0.75), (90, 0, 0), 1.7)}


# my legs are 2 studs hip->foot (thigh 1, shin 1): the reference kneel (hip -1.4) sinks the knees into the floor
_pose_ref = pose
def pose(arm, f, P, hip=(0, 0, 0)):
    if hip[2] <= -1.3: hip = (hip[0], hip[1], -0.08)   # BEG kneel: rig sits 0.16 m low, thick knees -> knees land on the floor
    return _pose_ref(arm, f, P, hip)


def post_fix():
    for o in bpy.data.objects:
        if o.name.startswith("TIMER_"):
            o.animation_data_clear(); o.hide_render = True; o.hide_viewport = True
    for n, (off, rot, k) in HELD.items():
        o = bpy.data.objects.get(n)
        if not o or not o.parent: continue
        o.location = off; o.rotation_euler = [math.radians(v) for v in rot]; o.scale = (k, k, k)
    c = bpy.data.objects.get("PR_Money_C")
    if c: c.scale = (0.55, 0.55, 0.55); c.location = (205.3, 100.3, 0.95); c.rotation_euler = (0, 0, math.radians(-90))
    tr = bpy.data.objects.get("P_Trash_ROOT")
    if tr: tr.scale = (1, 1, 1)
