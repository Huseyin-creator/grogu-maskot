"""Build a render-ready .blend from a Maya ASCII file (generic, any .ma).

    blender -b --python build_scene.py -- --ma scene.ma --out scene.blend
        [--tex-root DIR ...] [--exclude REGEX ...] [--height 1.0]
        [--palette palette.json] [--stats stats.json]

* imports meshes with import_ma.py (same folder)
* drops objects whose name matches --exclude (e.g. backdrop planes)
* scales the model to --height metres, bottom-centre at the origin
* materials: base-colour texture when found under --tex-root, otherwise the
  material's own flat colour; --palette (JSON {"regex": "#RRGGBB"}) overrides
  the flat colour of untextured materials whose name matches
* three-point area lights, soft grey world, orthographic front camera on a
  pivot empty ("cam_pivot": rotate Z to orbit)
"""

import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
import mathutils  # noqa: E402
import numpy as np  # noqa: E402

import import_ma as im  # noqa: E402


def world_bbox(objs):
    pts = []
    for ob in objs:
        me = ob.data
        co = np.zeros(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        M = np.array(ob.matrix_world)
        pts.append(co @ M[:3, :3].T + M[:3, 3])
    p = np.vstack(pts)
    return p.min(0), p.max(0)


def hex_rgb(h):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]


def area_light(name, loc, target, energy, size, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.size = size
    ld.color = color
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    d = mathutils.Vector(target) - mathutils.Vector(loc)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--ma", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--tex-root", action="append", default=[])
    ap.add_argument("--exclude", action="append", default=[])
    ap.add_argument("--height", type=float, default=1.0)
    ap.add_argument("--palette")
    ap.add_argument("--stats")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = im.parse_ma(a.ma)
    meshes = im.collect_meshes(sc)
    coll, results = im.build_blender(sc, meshes, a.tex_root, collection_name="model")

    excluded = []
    for ob in list(coll.objects):
        if any(re.search(rx, ob.name) for rx in a.exclude):
            excluded.append(ob.name)
            bpy.data.objects.remove(ob, do_unlink=True)
    objs = list(coll.objects)
    if not objs:
        raise SystemExit("nothing left to build")

    # palette override for untextured materials
    if a.palette:
        pal = json.load(open(a.palette))
        for m in bpy.data.materials:
            if m.get("base_color_texture"):
                continue
            for rx, col in pal.items():
                if re.search(rx, m.name):
                    rgb = hex_rgb(col) + [1.0]
                    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
                    bsdf.inputs["Base Color"].default_value = rgb
                    m.diffuse_color = rgb
                    m["palette_override"] = col
                    break
    for m in bpy.data.materials:
        bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is not None:
            bsdf.inputs["Roughness"].default_value = 0.6

    # centre + scale under a root empty
    lo, hi = world_bbox(objs)
    s = a.height / max(1e-9, hi[2] - lo[2])
    root = bpy.data.objects.new("model_root", None)
    bpy.context.scene.collection.objects.link(root)
    for ob in objs:
        mw = ob.matrix_world.copy()
        ob.parent = root
        ob.matrix_world = mw
    root.scale = (s, s, s)
    root.location = (-s * (lo[0] + hi[0]) / 2, -s * (lo[1] + hi[1]) / 2, -s * lo[2])
    bpy.context.view_layer.update()
    lo, hi = world_bbox(objs)
    ctr = (lo + hi) / 2
    ext = hi - lo

    # lights + world
    R = max(ext) * 3
    area_light("key", (-R * 0.7, -R, ctr[2] + R * 0.8), ctr, 250 * R * R / 9, max(ext), (1.0, 0.96, 0.9))
    area_light("fill", (R, -R * 0.8, ctr[2] + R * 0.2), ctr, 90 * R * R / 9, max(ext) * 1.5, (0.9, 0.95, 1.0))
    area_light("rim", (R * 0.3, R, ctr[2] + R), ctr, 200 * R * R / 9, max(ext) * 0.8)
    w = bpy.data.worlds.new("soft")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.6, 0.62, 0.65, 1)
    bg.inputs["Strength"].default_value = 0.6
    bpy.context.scene.world = w

    # camera on a pivot
    piv = bpy.data.objects.new("cam_pivot", None)
    bpy.context.scene.collection.objects.link(piv)
    piv.location = tuple(ctr)
    cd = bpy.data.cameras.new("cam")
    cd.type = "ORTHO"
    cd.ortho_scale = float(max(ext[0], ext[2]) * 1.12)
    cd.clip_end = R * 10
    cam = bpy.data.objects.new("cam", cd)
    bpy.context.scene.collection.objects.link(cam)
    cam.parent = piv
    cam.location = (0, -R * 2, 0)
    cam.rotation_euler = (math.pi / 2, 0, 0)
    bpy.context.scene.camera = cam
    bpy.context.scene["model_bbox"] = [float(x) for x in list(lo) + list(hi)]

    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.out))
    if a.stats:
        json.dump({"objects": results, "excluded": excluded, "notes": sc.notes,
                   "bbox_m": [list(map(float, lo)), list(map(float, hi))]},
                  open(a.stats, "w"), indent=1)
    print("saved %s: %d objects (%d excluded), height %.3f m" % (a.out, len(objs), len(excluded), ext[2]))


if __name__ == "__main__":
    main()
