import bpy
from mathutils import Vector
for o in bpy.data.objects:
    if o.type!='MESH': 
        print(o.type, o.name, tuple(round(v,3) for v in o.location)); continue
    cs=[o.matrix_world @ Vector(c) for c in o.bound_box]
    mn=[min(c[i] for c in cs) for i in range(3)]; mx=[max(c[i] for c in cs) for i in range(3)]
    print(o.name, len(o.data.vertices), 'min',[round(v,3) for v in mn],'max',[round(v,3) for v in mx], 'parent', o.parent.name if o.parent else None, [m.type for m in o.modifiers])
s=bpy.context.scene; print('engine', s.render.engine, s.render.resolution_x, s.render.resolution_y, 'cam', s.camera.name if s.camera else None)
