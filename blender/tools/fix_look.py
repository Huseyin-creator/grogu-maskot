# grogu.blend görünüm düzeltmeleri: göz, pürüzsüz gölgeleme, renk tonları
import bpy
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    for p in o.data.polygons: p.use_smooth = True
    print(o.name, [m.name for m in o.data.materials if m])

def hsv(mat, h=0.5, s=1.0, v=1.0):
    nt = mat.node_tree; bsdf = nt.nodes.get("Principled BSDF")
    if not bsdf: return
    inp = bsdf.inputs["Base Color"]
    if not inp.links:
        c = inp.default_value; import colorsys
        hh, ss, vv = colorsys.rgb_to_hsv(c[0], c[1], c[2])
        r, g, b = colorsys.hsv_to_rgb((hh + h - 0.5) % 1, ss * s, vv * v)
        inp.default_value = (r, g, b, 1); return
    src = inp.links[0].from_socket
    if inp.links[0].from_node.type == 'HUE_SAT':
        n = inp.links[0].from_node
    else:
        n = nt.nodes.new("ShaderNodeHueSaturation")
        nt.links.new(src, n.inputs["Color"]); nt.links.new(n.outputs["Color"], inp)
    n.inputs["Hue"].default_value = h; n.inputs["Saturation"].default_value = s; n.inputs["Value"].default_value = v

for m in bpy.data.materials:
    if not m.use_nodes: continue
    b = m.node_tree.nodes.get("Principled BSDF")
    if not b: continue
    n = m.name.lower()
    if "cornea" in n:   # şeffaf parlak kornea
        b.inputs["Alpha"].default_value = 0.0 if False else 0.08
        b.inputs["Roughness"].default_value = 0.03
        m.blend_method = 'BLEND' if hasattr(m, "blend_method") else None
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
        b.inputs["Base Color"].default_value = (1, 1, 1, 1)
        for l in list(b.inputs["Base Color"].links): m.node_tree.links.remove(l)
    elif "sclera" in n or "pupil" in n:
        for l in list(b.inputs["Base Color"].links): m.node_tree.links.remove(l)
        b.inputs["Base Color"].default_value = (0.035, 0.022, 0.015, 1)
        b.inputs["Roughness"].default_value = 0.15
    elif "head" in n or "body" in n:
        hsv(m, 0.5, 0.55, 0.95); b.inputs["Roughness"].default_value = 0.45
    elif "cloth" in n:
        hsv(m, 0.5, 1.15, 0.55)
    elif "stitch" in n:
        hsv(m, 0.5, 1.0, 0.6)
bpy.ops.wm.save_mainfile()
