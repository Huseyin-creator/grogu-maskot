import bpy
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    a = o.data.attributes.get("sharp_edge")
    if a: o.data.attributes.remove(a)
    a = o.data.attributes.get("sharp_face")
    if a: o.data.attributes.remove(a)
    for p in o.data.polygons: p.use_smooth = True
    if o.name == "cloth" and not any(m.type == 'SUBSURF' for m in o.modifiers):
        o.modifiers.new("yumusat", 'SUBSURF').levels = 1; o.modifiers["yumusat"].render_levels = 1
for m in bpy.data.materials:
    nt = m.node_tree
    if not nt: continue
    b = nt.nodes.get("Principled BSDF"); n = m.name.lower()
    hs = [x for x in nt.nodes if x.type == 'HUE_SAT']
    if "cloth" in n and hs:
        hs[0].inputs["Saturation"].default_value = 0.7; hs[0].inputs["Value"].default_value = 0.5
    if ("sclera" in n or "pupil" in n) and b:
        b.inputs["Base Color"].default_value = (0.012, 0.008, 0.006, 1)
bpy.ops.wm.save_mainfile()
