"""
world_{{film}}.py: props for "{{TITLE}}".
exec AFTER my_chars, world_my, world_whistle, world_gremlin, world_court, world_paw, world_snow, world_xmas, world_lucia (helpers only).
build_{{film}}_world()  (run_{{film}}.py calls it once, then caches the result in {{NN}}_{{film}}/{{Film}}Cast.blend; pass --rebuild after edits)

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

{{FILM}}_TEX = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/{{NN}}_{{film}}/tex/"
OFF = (0, 900, -50)


def tmat(fn, emit=0.0, alpha=False, rough=0.7, fallback="#f2eee4"):
    """image-texture material from {{NN}}_{{film}}/tex/<fn> (made by tex_{{film}}.py); a plain colour if the PNG is missing."""
    key = "{{FILM}}_" + fn + str(emit) + str(alpha)
    if key in bpy.data.materials: return bpy.data.materials[key]
    if not os.path.exists({{FILM}}_TEX + fn):
        print("missing texture", fn, "- run python {{NN}}_{{film}}/tex_{{film}}.py"); return mat(fallback, rough)
    m = bpy.data.materials.new(key); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load({{FILM}}_TEX + fn, check_existing=True); t.extension = 'CLIP'
    t.image.pack()                                  # keep the cast file self-contained
    L.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if emit:
        L.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    if alpha:
        L.new(t.outputs["Alpha"], b.inputs["Alpha"])
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    return m


def sign(C):
    """EXAMPLE prop: a lawn sign on a post (origin at the foot of the post). Replace / add your own props."""
    wood, post = mat("#b07a3c", 0.7), mat("#6b4a2a", 0.8)
    root = empty(C, "{{FILM}}_SIGN", OFF)
    ch(box(C, "{{FILM}}_SignPost", (0.08, 0.08, 1.2), (0, 0, 0.6), post, 0.01), root)
    ch(box(C, "{{FILM}}_SignBoard", (1.1, 0.06, 0.7), (0, 0, 1.25), wood, 0.02), root)
    # the printed face is on local +Y: scenes turn props with yaw_to2(prop, camera), which points +Y at the camera
    ch(plane(C, "{{FILM}}_SignFace", 1.0, 0.6, (0, 0.035, 1.25), tmat("sign.png", rough=0.4), rot=(90, 0, 180)), root)
    return root


def build_{{film}}_world():
    C = coll("{{FILM}}")
    sign(C)
    return C
