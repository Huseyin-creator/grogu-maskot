# Grogu'ya basit iskelet kurar (kök, gövde, kafa, iki kulak, iki kol), ağırlıkları
# konuma göre yumuşak geçişle hesaplar ve her Claude durumu için bir animasyon
# render eder.  Kullanım:
#   blender -b grogu.blend --python tools/rig_animate.py -- --out render/anim [--only idle] [--size 360]
import bpy, math, sys, os, argparse
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='render/anim')
ap.add_argument('--only', default=''); ap.add_argument('--size', type=int, default=360)
ap.add_argument('--save-rig', action='store_true'); ap.add_argument('--test', action='store_true')
A, _ = ap.parse_known_args(argv)
OUT = os.path.abspath(A.out)

scn = bpy.context.scene
for o in bpy.data.objects:
    for m in list(o.modifiers):
        if m.type == 'SUBSURF': o.modifiers.remove(m)   # animasyonda hız için kapalı

# ---------- iskelet ----------
arm_data = bpy.data.armatures.new('grogu_rig'); rig = bpy.data.objects.new('grogu_rig', arm_data)
scn.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
def bone(name, h, t, parent=None):
    b = arm_data.edit_bones.new(name); b.head = Vector(h); b.tail = Vector(t); b.roll = 0
    if parent: b.parent = arm_data.edit_bones[parent]
    return b
bone('root', (0, 0, 0), (0, 0, 0.15))
bone('spine', (0, 0, 0.05), (0, 0, 0.6), 'root')
bone('head', (0, 0.02, 0.64), (0, 0.02, 0.95), 'spine')
bone('ear.P', (0.17, 0.03, 0.83), (0.49, 0.03, 0.86), 'head')
bone('ear.N', (-0.17, 0.03, 0.83), (-0.49, 0.03, 0.86), 'head')
bone('arm.P', (0.17, 0, 0.56), (0.44, -0.02, 0.2), 'spine')
bone('arm.N', (-0.17, 0, 0.56), (-0.44, -0.02, 0.2), 'spine')
bpy.ops.object.mode_set(mode='OBJECT')

def ss(e0, e1, x):  # smoothstep
    t = min(1, max(0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)

HEADISH = {'head', 'caruncle', 'eyes:scleraDarkBrown_geo', 'polySurface1', 'polySurface2', 'polySurface3', 'polySurface4'}
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    names = ['spine', 'head', 'ear.P', 'ear.N', 'arm.P', 'arm.N']
    vg = {n: o.vertex_groups.new(name=n) for n in names}
    mw = o.matrix_world
    for v in o.data.vertices:
        p = mw @ v.co; w = dict.fromkeys(names, 0.0)
        if o.name in HEADISH:
            h = 1.0
            ear = ss(0.17, 0.27, abs(p.x)) if o.name == 'head' else 0.0
            w['head'] = h * (1 - ear); w['ear.P' if p.x > 0 else 'ear.N'] = h * ear
            if o.name == 'head':   # boyun: kafanın altı gövdeye karışır
                k = ss(0.62, 0.70, p.z); w['spine'] = 1 - k
                for n in ('head', 'ear.P', 'ear.N'): w[n] *= k
        else:
            # kollar: yanlarda ve omuz altında; yaka (z>0.66) biraz kafayı izler
            arm = ss(0.20, 0.32, abs(p.x)) * (1 - ss(0.52, 0.62, p.z)) * ss(0.12, 0.22, p.z)
            w['arm.P' if p.x > 0 else 'arm.N'] = arm
            col = 0.35 * ss(0.64, 0.74, p.z) * (1 - ss(0.15, 0.25, abs(p.x)))
            w['head'] = col; w['spine'] = max(0.0, 1 - arm - col)
        for n, val in w.items():
            if val > 1e-4: vg[n].add([v.index], val, 'REPLACE')
    md = o.modifiers.new('rig', 'ARMATURE'); md.object = rig

PB = rig.pose.bones
for pb in PB: pb.rotation_mode = 'XYZ'

def world_rot(axis, deg):
    return Matrix.Rotation(math.radians(deg), 4, axis)

def pose(spec):
    """spec: bone -> dict(rx, ry, rz derece, dünya ekseni; dz, s yükseklik/ölçek)."""
    for pb in PB:
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    for name in ['root', 'spine', 'head', 'ear.P', 'ear.N', 'arm.P', 'arm.N']:
        d = spec.get(name)
        if not d: continue
        pb = PB[name]; cur = pb.matrix.copy(); piv = cur.to_translation()
        R = world_rot('Z', d.get('rz', 0)) @ world_rot('Y', d.get('ry', 0)) @ world_rot('X', d.get('rx', 0))
        S = Matrix.Diagonal((d.get('sx', 1), d.get('sx', 1), d.get('sz', 1), 1))
        M = Matrix.Translation(piv + Vector((0, 0, d.get('dz', 0)))) @ R @ S @ Matrix.Translation(-piv) @ cur
        pb.matrix = M
        bpy.context.view_layer.update()

# ---------- animasyonlar ----------
TAU = math.tau
def sn(t, f=1, ph=0): return math.sin(TAU * (f * t + ph))
def ear_pair(up, wob=0.0, asym=0.0):
    # up>0: kulaklar kalkar. +X kulak için 'yukarı' = -Y dönüşü
    return {'ear.P': {'ry': -(up + wob + asym)}, 'ear.N': {'ry': (up + wob - asym)}}

def idle(t):
    s = {'spine': {'sz': 1 + 0.012 * sn(t)}, 'head': {'ry': 2.5 * sn(t, 1, .2), 'rz': 4 * sn(t, 1, .1)}}
    twitch = 10 * math.exp(-((t - 0.62) / 0.04) ** 2)          # kulak seğirmesi
    s.update(ear_pair(2 * sn(t, 1, .4), twitch)); return s
def thinking(t):
    s = {'spine': {'sz': 1 + 0.008 * sn(t)}, 'head': {'ry': 9, 'rz': 10 * sn(t), 'rx': 4}}
    s.update(ear_pair(-6, 2 * sn(t, 2))); s['arm.N'] = {'ry': 35, 'rx': -25}   # el çeneye doğru
    return s
def tool(t):   # Kuvvet: kol öne-yukarı, titreme, yoğunlaşma
    tr = 1.2 * sn(t, 4)
    s = {'head': {'rx': 6 + tr * .5, 'rz': -4}, 'spine': {'sz': 1 + 0.01 * sn(t, 2)},
         'arm.P': {'ry': -55 + tr, 'rx': -35}}
    s.update(ear_pair(-10, tr)); return s
def success(t):
    b = abs(sn(t, 1)) * 0.045
    s = {'root': {'dz': b}, 'spine': {'sz': 1 - 0.03 * (1 - abs(sn(t, 1)))}, 'head': {'rz': 6 * sn(t, 1), 'rx': -6},
         'arm.P': {'ry': -25 - 10 * abs(sn(t))}, 'arm.N': {'ry': 25 + 10 * abs(sn(t))}}
    s.update(ear_pair(14, 6 * sn(t, 2))); return s
def failure(t):
    s = {'head': {'rx': 16 + 2 * sn(t), 'rz': 6 * sn(t, .5)}, 'spine': {'sz': 0.985 + 0.006 * sn(t)}}
    s.update(ear_pair(-22, 1.5 * sn(t))); return s
def question(t):
    b = max(0.0, sn(t, 1)) * 0.025
    s = {'root': {'dz': b}, 'head': {'ry': -14 + 3 * sn(t, 1), 'rx': -4}}
    s.update(ear_pair(8, 3 * sn(t, 2), 6)); return s

ANIMS = {'idle': (idle, 36), 'thinking': (thinking, 30), 'tool': (tool, 24),
         'success': (success, 18), 'failure': (failure, 30), 'question': (question, 24)}

# ---------- render ----------
r = scn.render; r.resolution_x = r.resolution_y = A.size; r.resolution_percentage = 100
r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
try: scn.eevee.taa_render_samples = 24
except Exception: pass
cam = scn.camera
if cam and cam.data.type == 'ORTHO': cam.data.ortho_scale = max(cam.data.ortho_scale, 1.25)

if A.save_rig:
    pose({}); bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath.replace('.blend', '-rig.blend'), copy=True)

for name, (fn, n) in ANIMS.items():
    if A.only and name not in A.only.split(','): continue
    d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True)
    frames = [n // 4] if A.test else range(n)
    for i in frames:
        pose(fn(i / n)); r.filepath = os.path.join(d, f'{i:03d}.png')
        bpy.ops.render.render(write_still=True)
    print('BITTI', name, n)
