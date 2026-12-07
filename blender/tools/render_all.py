"""Render previews, an overlay test frame and a 16x16 terminal pack from a
.blend made by build_scene.py (generic, works for any model).

    blender -b scene.blend --python render_all.py -- --outdir DIR
        [--size 800] [--overlay-ref frame.png] [--pack-ref pack.json]
        [--pack-name NAME] [--colors 12] [--gif-ref anim.gif --gif-frame 0]

Outputs in DIR:
  onizleme-on.png / onizleme-yan.png / onizleme-34.png   EEVEE, transparent
  overlay-test.png          fitted into the alpha box of --overlay-ref
  pack-3d-test.json         same schema as --pack-ref, one idle frame for all states
  terminal-karsilastirma.png  --pack-ref idle vs new 16x16, x12 nearest
  karsilastirma.png         --gif-ref frame vs front render
  render-times.json
"""

import json
import math
import os
import subprocess
import sys
import tempfile
import time

import bpy
import numpy as np

VIEWS = [("on", 0.0), ("yan", 90.0), ("34", 35.0)]


def args():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--size", type=int, default=800)
    ap.add_argument("--overlay-ref")
    ap.add_argument("--pack-ref")
    ap.add_argument("--pack-name", default="model-3d-test")
    ap.add_argument("--pack-out", default="pack-3d-test.json")
    ap.add_argument("--colors", type=int, default=12)
    ap.add_argument("--gif-ref")
    ap.add_argument("--gif-frame", type=int, default=0)
    ap.add_argument("--samples", type=int, default=32)
    return ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])


# ---------------------------------------------------------------- image io
def load_rgba(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(h, w, 4)[::-1].copy()          # top row first


def save_rgba(arr, path):
    h, w = arr.shape[:2]
    img = bpy.data.images.new("tmp_save", w, h, alpha=True)
    img.alpha_mode = "STRAIGHT"
    img.pixels.foreach_set(np.ascontiguousarray(arr[::-1], np.float32).ravel())
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def area_resize(arr, w, h):
    """Area-average resize of straight-alpha RGBA (premultiplied internally)."""
    H, W = arr.shape[:2]
    pm = arr.copy()
    pm[..., :3] *= pm[..., 3:4]

    def axis_weights(n_in, n_out):
        m = np.zeros((n_out, n_in))
        scale = n_in / n_out
        for o in range(n_out):
            a, b = o * scale, (o + 1) * scale
            for i in range(int(math.floor(a)), min(n_in, int(math.ceil(b)))):
                m[o, i] = min(b, i + 1) - max(a, i)
        return m / m.sum(1, keepdims=True)
    Wy, Wx = axis_weights(H, h), axis_weights(W, w)
    out = np.einsum("oi,ijc->ojc", Wy, pm)
    out = np.einsum("pj,ojc->opc", Wx, out)
    a = out[..., 3:4]
    out[..., :3] = np.where(a > 1e-6, out[..., :3] / np.maximum(a, 1e-6), 0)
    return out.astype(np.float32)


def alpha_bbox(arr, thr=0.02):
    ys, xs = np.nonzero(arr[..., 3] > thr)
    return xs.min(), xs.max() + 1, ys.min(), ys.max() + 1


def nearest_up(arr, k):
    return np.repeat(np.repeat(arr, k, 0), k, 1)


def over(bg_rgb, arr):
    a = arr[..., 3:4]
    out = np.empty_like(arr)
    out[..., :3] = arr[..., :3] * a + np.array(bg_rgb, np.float32) * (1 - a)
    out[..., 3] = 1
    return out


# ---------------------------------------------------------------- render
def set_engine(sc, kind):
    if kind == "eevee":
        for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
            try:
                sc.render.engine = e
                break
            except TypeError:
                continue
    else:
        sc.render.engine = "BLENDER_WORKBENCH"


def render(path, w, h):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    return time.time() - t


def frame_camera(aspect):
    """Fit ortho scale to the model's projected extent for the current view."""
    sc = bpy.context.scene
    cam = sc.camera
    bpy.context.view_layer.update()
    inv = np.array(cam.matrix_world.inverted())
    pts = []
    for ob in bpy.data.objects:
        if ob.type != "MESH" or ob.hide_render:
            continue
        for c in ob.bound_box:
            p = np.array(ob.matrix_world) @ np.array(list(c) + [1.0])
            pts.append((inv @ p)[:3])
    p = np.array(pts)
    lo, hi = p.min(0), p.max(0)
    wx, wy = hi[0] - lo[0], hi[1] - lo[1]
    cam.data.ortho_scale = float(max(wx, wy * aspect) * 1.08) if aspect >= 1 else float(max(wx / aspect, wy) * 1.08)
    cam.data.shift_x = float((lo[0] + hi[0]) / 2 / cam.data.ortho_scale)
    cam.data.shift_y = float((lo[1] + hi[1]) / 2 / cam.data.ortho_scale)


def set_view(deg):
    piv = bpy.data.objects["cam_pivot"]
    piv.rotation_euler = (0, 0, math.radians(deg))


# ---------------------------------------------------------------- palette
def kmeans_palette(rgb, k, iters=30, seed=0):
    rng = np.random.default_rng(seed)
    k = min(k, len(np.unique(rgb.round(3), axis=0)))
    cent = rgb[rng.choice(len(rgb), k, replace=False)]
    for _ in range(iters):
        d = ((rgb[:, None, :] - cent[None]) ** 2).sum(-1)
        lab = d.argmin(1)
        new = np.array([rgb[lab == i].mean(0) if np.any(lab == i) else cent[i] for i in range(k)])
        if np.allclose(new, cent):
            break
        cent = new
    d = ((rgb[:, None, :] - cent[None]) ** 2).sum(-1)
    return cent, d.argmin(1)


def to_hex(c):
    c = np.clip(np.round(np.asarray(c) * 255), 0, 255).astype(int)
    return "#%02X%02X%02X" % tuple(c)


def grid_to_rgba(grid, palette):
    h, w = len(grid), len(grid[0])
    out = np.zeros((h, w, 4), np.float32)
    for y in range(h):
        for x in range(w):
            col = palette[grid[y][x]]
            if col and col != "transparent":
                out[y, x, :3] = [int(col[i:i + 2], 16) / 255 for i in (1, 3, 5)]
                out[y, x, 3] = 1
    return out


def main():
    a = args()
    os.makedirs(a.outdir, exist_ok=True)
    sc = bpy.context.scene
    times = {}

    # 1) EEVEE previews
    set_engine(sc, "eevee")
    try:
        sc.eevee.taa_render_samples = a.samples
    except AttributeError:
        pass
    sc.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    for tag, deg in VIEWS:
        set_view(deg)
        frame_camera(1.0)
        p = os.path.join(a.outdir, "onizleme-%s.png" % tag)
        times[os.path.basename(p)] = round(render(p, a.size, a.size), 2)

    # 2) overlay test: render big, fit into the reference frame's alpha box
    set_view(0)
    if a.overlay_ref:
        ref = load_rgba(a.overlay_ref)
        H, W = ref.shape[:2]
        x0, x1, y0, y1 = alpha_bbox(ref)
        frame_camera(1.0)
        tmp = os.path.join(tempfile.gettempdir(), "_overlay_big.png")
        times["overlay-test.png"] = round(render(tmp, 1024, 1024), 2)
        big = load_rgba(tmp)
        os.remove(tmp)
        bx0, bx1, by0, by1 = alpha_bbox(big)
        crop = big[by0:by1, bx0:bx1]
        s = min((x1 - x0) / crop.shape[1], (y1 - y0) / crop.shape[0])
        nw, nh = max(1, round(crop.shape[1] * s)), max(1, round(crop.shape[0] * s))
        small = area_resize(crop, nw, nh)
        canvas = np.zeros((H, W, 4), np.float32)
        cx = (x0 + x1) // 2
        ox, oy = cx - nw // 2, y1 - nh                     # bottom-aligned, centred
        canvas[oy:oy + nh, ox:ox + nw] = small
        save_rgba(canvas, os.path.join(a.outdir, "overlay-test.png"))

    # 3) 16x16 terminal frame: flat workbench render -> area downscale -> k-means
    if a.pack_ref:
        refp = json.load(open(a.pack_ref))
        sw, sh = refp["sprite"]["width"], refp["sprite"]["height"]
        set_engine(sc, "workbench")
        sh_ = sc.display.shading
        sh_.light = "FLAT"
        sh_.color_type = "TEXTURE"
        sh_.show_cavity = False
        sh_.show_object_outline = False
        sc.view_settings.view_transform = "Standard"
        frame_camera(sw / sh)
        tmp = os.path.join(tempfile.gettempdir(), "_term_big.png")
        times["terminal-16"] = round(render(tmp, sw * 16, sh * 16), 2)
        big = load_rgba(tmp)
        os.remove(tmp)
        save_rgba(big, os.path.join(a.outdir, "terminal-flat-%dpx.png" % (sw * 16)))
        small = area_resize(big, sw, sh)
        mask = small[..., 3] >= 0.5
        rgb = small[..., :3][mask].astype(np.float64)
        cent, lab = kmeans_palette(rgb, a.colors)
        palette = [None] + [to_hex(c) for c in cent]
        grid = np.zeros((sh, sw), int)
        grid[mask] = lab + 1
        grid = grid.tolist()
        pack = {
            "name": a.pack_name, "specVersion": refp.get("specVersion", 2),
            "displayName": a.pack_name, "author": refp.get("author", "private"),
            "description": "3D-derived test frame (flat render, area downscale, k-means %d colours); "
                           "one idle frame reused for every state" % len(cent),
            "sprite": dict(refp["sprite"], palette=palette),
            "states": {k: ["idle_1"] for k in refp["states"]},
            "sprites": {"idle_1": grid},
            "fallbacks": {k: "idle_1" for k in refp["fallbacks"]},
            "timing": refp.get("timing", {}),
            "meta": {"license": "private", "tags": ["pixel", "3d-derived", "test"], "variant": "3d"},
        }
        with open(os.path.join(a.outdir, a.pack_out), "w") as fh:
            json.dump(pack, fh, indent=1)
        # side-by-side: reference idle vs new, x12 nearest on a dark terminal bg
        first_idle = refp["states"].get("idle", [refp["fallbacks"]["unknown"]])[0]
        ref_img = grid_to_rgba(refp["sprites"][first_idle], refp["sprite"]["palette"])
        new_img = grid_to_rgba(grid, palette)
        k, gap = 12, 24
        bg = (0.12, 0.12, 0.13)
        L, Rr = over(bg, nearest_up(ref_img, k)), over(bg, nearest_up(new_img, k))
        sheet = np.ones((L.shape[0] + 2 * gap, L.shape[1] + Rr.shape[1] + 3 * gap, 4), np.float32)
        sheet[..., :3] = bg
        sheet[gap:gap + L.shape[0], gap:gap + L.shape[1]] = L
        sheet[gap:gap + Rr.shape[0], 2 * gap + L.shape[1]:2 * gap + L.shape[1] + Rr.shape[1]] = Rr
        save_rgba(sheet, os.path.join(a.outdir, "terminal-karsilastirma.png"))

    # 4) reference GIF frame vs front render
    if a.gif_ref:
        tmp = os.path.join(tempfile.gettempdir(), "_gif_frame.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.gif_ref, "-vf",
                        "select=eq(n\\,%d)" % a.gif_frame, "-frames:v", "1", tmp], check=True)
        g = load_rgba(tmp)
        os.remove(tmp)
        f = load_rgba(os.path.join(a.outdir, "onizleme-on.png"))
        hgt = g.shape[0]
        f = area_resize(f, round(f.shape[1] * hgt / f.shape[0]), hgt)
        f = over((g[..., :3].reshape(-1, 3).mean(0)), f)
        sheet = np.ones((hgt, g.shape[1] + f.shape[1], 4), np.float32)
        sheet[:, :g.shape[1]] = g
        sheet[:, g.shape[1]:] = f
        save_rgba(sheet, os.path.join(a.outdir, "karsilastirma.png"))

    with open(os.path.join(a.outdir, "render-times.json"), "w") as fh:
        json.dump(times, fh, indent=1)
    print("render times (s):", times)


if __name__ == "__main__":
    main()
