# World and street reference (world_<film>.py)

## The shared street (world_my.py), in metres
Measured on the Lucia film. Remeasure with a bounding-box dump if a set changes. The dump script is in gotchas.md.

| Object | x | y | z | Notes |
|---|---|---|---|---|
| H_Main (Max's yellow house) | -5.1 .. 1.1 | -12.8 .. -7.1 | 0.3 .. 6.7 | porch H_Porch x -5..1, y -15..-12.3, top z 0.95; posts at x -4.85 and 0.85, y -14.85; step at x -3..-1, y -15.5..-15 |
| H_Next_E (red/pink house, e.g. Lucia's) | 7.4 .. 13.6 | -12.1 .. -6.4 | 0.3 .. 6.7 | **gable faces the street**: ridge runs along Y at x ≈ 10.6; apex z 6.42 at y -11.55, 6.66 at the ridge top. Door/doorstep at about (10.5, -12.65) |
| H_Next_EE / H_Next_W | 19.9..26.1 / -17.1..-10.9 | -12.1 .. -6.4 | | neighbours |
| ST_Tree_7.0 | 5.7 .. 8.3 | -22.8 .. -20.2 | to 4.8 | cameras inside render solid green |
| ST_Tree_16.5 | 15.4 .. 17.6 | -21.1 .. -18.9 | to 4.2 | |
| ST_Tree_-8.6 | -9.8 .. -7.4 | -20.7 .. -18.3 | to 4.4 | |
| ST_Mailbox | 1.1 .. 1.4 | -26.6 .. -26.1 | 1.2 .. 1.5 | |
| ST_Lamp | x -12 and 14 | y -27.8 | to 2.9 | |
| ST_Car | 7.4 .. 8.6 | -31.6 .. -29.6 | | parked in the road |
| bushes | (-12,-14), (-6.3,-12.6), (2.3,-12.6), (5.5,-12.8), (8,-14.5) | | to 0.9 | |

Ground: front lawns y -27..-6 at z 0.29, sidewalk y -28.6..-27 at z 0.14 (centre line SWY = -27.8), road y -36.4..-28.6.

The other films' sets live far away in the same .blend: the junk shop at x -160, the bedroom at (300, 100), insert sets at x 600-700, the gremlin square at x -200, the snow-globe giant room below z -80. Put new interior sets at least 100 m from the street (and off the street's x -70..70 ground) and hide them when they're not in use.

### Bounding-box dump (run headless on the cast .blend)
```python
import bpy, mathutils
for o in bpy.data.objects:
    if o.type != 'MESH' or o.hide_render: continue
    bb = [o.matrix_world @ mathutils.Vector(c) for c in o.bound_box]
    xs, ys, zs = [v.x for v in bb], [v.y for v in bb], [v.z for v in bb]
    if max(xs) < -12 or min(xs) > 20 or max(ys) < -31 or min(ys) > -8 or max(zs) < 0.6: continue
    print("OBJ", o.name, [round(min(xs),1), round(max(xs),1)], [round(min(ys),1), round(max(ys),1)], [round(min(zs),1), round(max(zs),1)])
```
Pipe the output through `grep OBJ | grep -v -E "RIG_|DG[0-9]|LSH|HEART|NOTE|FW_"`.

Roof heights at a point: `roof_z(x, y)` in scenes_lucia does a downward `scene.ray_cast` from z 30.

## Writing build_<film>_world()
Pattern (see world_lucia.py, world_xmas.py):
```python
OFF = (0, 900, -50)
def build_<film>_world():
    C = bpy.data.collections.get("<FILM>") or bpy.data.collections.new("<FILM>")
    if C.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(C)
    # props: an empty root + child meshes, each root parked at OFF
```
- Materials: `mat("#hex", roughness)` (world_my). For textures, an image-texture material with BLENDED alpha (`lmat(fn, emit, alpha)` in world_lucia). Emissive FX via `xemit`/`emission_mat`.
- Mesh helpers in world_lucia: `ico_mesh(name, pts[(x,y,z,s)], r, mats, subdiv)` for blobby clusters (roses, fur, bushes) and `mesh_obj`.
- Animals: `pup(C, name, col=i)` builds a blocky dog with `_FLegL/_FLegR/_BLegL/_BLegR/_HEAD/_TAIL` children. `cat()` in world_lucia builds an orange tabby with head and tail children for meows.
- Ladders, trampolines, statues, sheets and plaques are boxes and cylinders with origins at the foot, so `place()` at ground z works.
- Don't name props `PR_*`, `FX_*`, `CHALK_*` or `TIMER_*`.
- When iterating to hide things (`hide_snow()` etc.), use `list(c.all_objects)`.
