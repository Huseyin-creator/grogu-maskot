# Spider-Man (Tom Holland, Far From Home kostumu) Blender denemesi.
# Govde: Blender'in CC0 "Human Base Meshes" paketindeki stilize erkek govdesi:
#   https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip
# Kostum: dinlenme pozundaki koordinatlardan numpy ile hesaplanip kose rengi (color attribute) olarak yazilir,
# boylece kemikler govdeyi bukunce desen kaymaz.
#
#   Blender -b --disable-autoexec <bundle.blend> -P model.py -- <cikti_klasoru> [poz1,poz2,...]
#
# Cikti: <klasor>/<poz>.png (240x220 izgaranin 6 kati, seffaf arka plan)
import bpy, math, sys, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion

ARG = sys.argv[sys.argv.index('--') + 1:]
OUT = ARG[0]
POZLAR = ARG[1].split(',') if len(ARG) > 1 else None
os.makedirs(OUT, exist_ok=True)
GOVDE = 'GEO-body_male_stylized'

# ---------------------------------------------------------------- sahneyi temizle
sc = bpy.context.scene
for o in list(bpy.data.objects):
    if o.name != GOVDE:
        bpy.data.objects.remove(o, do_unlink=True)
o = bpy.data.objects[GOVDE]
for c in list(o.users_collection):
    c.objects.unlink(o)
sc.collection.objects.link(o)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
o.data.materials.clear()
o.parent = None

me = o.data
n = len(me.vertices)
co = np.zeros(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
M = np.array(o.matrix_world); P = co @ M[:3, :3].T + M[:3, 3]
o.matrix_world = Matrix.Identity(4)
P[:, 0] += 0.2695                       # govdeyi x=0'a ortala (yuz -y yonune bakiyor)

# ---------------------------------------------------------------- maske: kafayi yumusat ve buyut
ed = np.zeros(len(me.edges) * 2, np.int64); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
def ramp(v, a, b):
    return np.clip((v - a) / (b - a), 0, 1)
wk = ramp(P[:, 2], 1.455, 1.50)          # kafa agirligi
deg = np.bincount(ed.ravel(), minlength=n).astype(float)
for i in range(240):                      # Taubin yumusatma: burun, kulak, agiz silinir, hacim korunur (maske)
    s_ = np.zeros_like(P)
    np.add.at(s_, ed[:, 0], P[ed[:, 1]]); np.add.at(s_, ed[:, 1], P[ed[:, 0]])
    avg = s_ / np.maximum(deg, 1)[:, None]
    P += (avg - P) * ((0.6 if i % 2 == 0 else -0.62) * wk)[:, None]
# maske bicimi: kafayi yumurtaya yaklastir (kulak, burun, agiz kalkar; cene biraz daralir)
HC0 = np.array([0.0, -0.035, 1.635]); RAD = np.array([0.105, 0.135, 0.165])
dd = P - HC0; dz = dd[:, 2] / RAD[2]
rx = RAD[0] * np.where(dz < 0, 1 - 0.22 * np.clip(-dz, 0, 1), 1); ry = RAD[1] * np.where(dz < 0, 1 - 0.08 * np.clip(-dz, 0, 1), 1)
q = np.sqrt((dd[:, 0] / rx) ** 2 + (dd[:, 1] / ry) ** 2 + (dd[:, 2] / RAD[2]) ** 2) + 1e-9
yumurta = HC0 + dd / q[:, None]
we = ramp(P[:, 2], 1.49, 1.55) * 0.9
P = P + (yumurta - P) * we[:, None]
KAFA_OLCEK = float(os.environ.get('KAFA_OLCEK', '1.38'))   # 1.24 gercekci, 1.55 buyuk kafali
wb = ramp(P[:, 2], 1.43, 1.52)
c = np.array([0.0, -0.01, 1.45])
P = c + (P - c) * (1 + (KAFA_OLCEK - 1) * wb)[:, None] * np.array([1.04, 1, 0.88])[None, :] ** wb[:, None]
# omuz ve gogus biraz genis, bel ince (atletik)
wg = ramp(P[:, 2], 1.0, 1.25) * (1 - ramp(P[:, 2], 1.42, 1.5))
P[:, 0] *= 1 + 0.13 * wg
P[:, 1] *= 1 + np.where(P[:, 1] < 0, 0.14, 0.06) * wg   # gogus kaslari one
me.vertices.foreach_set('co', P.ravel())
me.update()

def uygula_yumusatma(ob):
    sd = ob.modifiers.new('yogun', 'SUBSURF'); sd.levels = 2
    with bpy.context.temp_override(object=ob, active_object=ob):
        bpy.ops.object.modifier_move_to_index(modifier='yogun', index=0)
        bpy.ops.object.modifier_apply(modifier='yogun')

# ---------------------------------------------------------------- iskelet (rig)
KAFA_UST = float(P[:, 2].max())
J = {  # eklem noktalari (x sol tarafi icin pozitif)
    'hips': ((0, 0.0, 0.90), (0, 0.0, 1.05)),
    'spine': ((0, 0.0, 1.05), (0, 0.0, 1.22)),
    'chest': ((0, 0.0, 1.22), (0, 0.0, 1.42)),
    'neck': ((0, 0.0, 1.42), (0, 0.0, 1.50)),
    'head': ((0, 0.0, 1.50), (0, 0.0, KAFA_UST)),
}
JS = {
    'shoulder': ((0.04, 0.0, 1.40), (0.17, 0.01, 1.40), 'chest'),
    'upper_arm': ((0.17, 0.01, 1.40), (0.345, 0.03, 1.08), 'shoulder'),
    'forearm': ((0.345, 0.03, 1.08), (0.40, 0.0, 0.86), 'upper_arm'),
    'hand': ((0.40, 0.0, 0.86), (0.41, -0.01, 0.70), 'forearm'),
    'thigh': ((0.09, 0.0, 0.90), (0.09, -0.005, 0.47), 'hips'),
    'shin': ((0.09, -0.005, 0.47), (0.10, 0.01, 0.08), 'thigh'),
    'foot': ((0.10, 0.01, 0.08), (0.115, -0.14, 0.02), 'shin'),
}
PARENT = {'spine': 'hips', 'chest': 'spine', 'neck': 'chest', 'head': 'neck'}
SEG = {}
for k, (a, b) in J.items():
    SEG[k] = (np.array(a, float), np.array(b, float))
for k, (a, b, p) in JS.items():
    for s, sg in (('L', 1), ('R', -1)):
        SEG[f'{k}.{s}'] = (np.array(a, float) * [sg, 1, 1], np.array(b, float) * [sg, 1, 1])
        PARENT[f'{k}.{s}'] = f'{p}.{s}' if p in JS else p

def seg_dist(P, a, b):
    ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1), t

# kaslar: uzuvlari eksenleri etrafinda kalinlastir (yumusak gecisli)
FAK = {'upper_arm': 1.28, 'forearm': 1.16, 'shoulder': 1.30, 'thigh': 1.14, 'shin': 1.10}
dl = []
for k, (a, b) in SEG.items():
    ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); pr = a + t[:, None] * ab
    dl.append((FAK.get(k.split('.')[0], 1.0), np.linalg.norm(P - pr, axis=1), pr))
dmin = np.min([d for _, d, _ in dl], axis=0)
disp = np.zeros_like(P); ws = np.zeros(len(P))
for f, d, pr in dl:
    w = np.exp(-(d - dmin) / 0.012); disp += w[:, None] * (f - 1) * (P - pr); ws += w
P = P + disp / ws[:, None]
me.vertices.foreach_set('co', P.ravel()); me.update()

# ---------------------------------------------------------------- iskeleti kur ve bagla
arm = bpy.data.armatures.new('iskelet'); ao = bpy.data.objects.new('iskelet', arm)
sc.collection.objects.link(ao)
bpy.context.view_layer.objects.active = ao
bpy.ops.object.mode_set(mode='EDIT')
for k, (a, b) in SEG.items():
    eb = arm.edit_bones.new(k); eb.head = Vector(a); eb.tail = Vector(b)
for k, p in PARENT.items():
    arm.edit_bones[k].parent = arm.edit_bones[p]
    if k.startswith(('upper_arm', 'forearm', 'hand', 'thigh', 'shin', 'foot', 'neck', 'head', 'spine', 'chest')):
        arm.edit_bones[k].use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.select_all(action='DESELECT')
o.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active = ao
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
say = {}
for v in me.vertices:
    for g in v.groups:
        if g.weight > 0.05: say[g.group] = say.get(g.group, 0) + 1
bos = [vg.name for vg in o.vertex_groups if say.get(vg.index, 0) == 0]
print('BOS_GRUP', bos)
for m in o.modifiers:
    if m.type == 'ARMATURE':
        m.use_deform_preserve_volume = False   # acikken omuzlar sisiyordu
# yogun ag: once agirliklar kaba agda hesaplanir, sonra yumusatma uygulanir (agirliklar da yumusar)
uygula_yumusatma(o)
me = o.data; me.shade_smooth()
n = len(me.vertices)
P = np.zeros(n * 3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
print('KOSE', n)


# ---------------------------------------------------------------- kostum (dinlenme pozunda)
def lin(h):
    h = h.lstrip('#'); v = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
KIR, SIYAH, AG, BEYAZ, GUMUS, KOYU = lin('#B0121E' if os.environ.get('GERCEK') == '1' else '#C81A26'), lin('#121216' if os.environ.get('GERCEK') == '1' else '#2A2A33'), lin('#0C080C'), lin('#FFFFFF'), lin('#C8CED8'), lin('#0A0A0E')

names = list(SEG)
D = np.stack([seg_dist(P, *SEG[k])[0] for k in names], 1)
part = np.array(names)[D.argmin(1)]
base = np.array([p.split('.')[0] for p in part])
x, y, z = P[:, 0], P[:, 1], P[:, 2]
ax = np.abs(x)
hm = base == 'head'
CENE, TEPE = float(z[hm & (z < 1.55)].min()) if (hm & (z < 1.55)).any() else 1.5, float(z[hm].max())
YUZ_Y = float(y[hm].min())
HC = np.array([0.0, float(y[hm].mean()), (CENE + TEPE) / 2])
print('KAFA', round(CENE, 3), round(TEPE, 3), round(YUZ_Y, 3), HC.round(3))
col = np.tile(SIYAH, (n, 1))
isik = np.zeros(n)
LW = 0.017                                  # ag cizgisi kalinligi (m); son izgarada ~1.1 piksel
GERCEK = os.environ.get('GERCEK') == '1'    # 1: Cycles ile gercekci kumas (ince kabarik ag, file doku)
AD = 0.55 if GERCEK else 1.0                # ag araligi carpani
if GERCEK:
    LW = 0.0075

kirmizi = np.isin(base, ['head', 'neck', 'hand', 'foot', 'shoulder'])
govde = np.isin(base, ['chest', 'spine', 'shoulder']) | ((base == 'hips') & (P[:, 2] > 0.935))
# gogus (fotograf): omuzlar ve gogus kirmizi, koltuk altindan bele inen siyah yan paneller
yari = np.interp(z, [0.92, 1.05, 1.20, 1.30, 1.40], [0.10, 0.115, 0.15, 0.20, 0.30])
kirmizi |= govde & (ax < yari)
# omuz kasi (deltoid) kirmizi: ust kolun ilk ucte biri
for k in ('upper_arm.L', 'upper_arm.R'):
    m = part == k; _, t = seg_dist(P[m], *SEG[k]); idx = np.where(m)[0]; kirmizi[idx[t < 0.33]] = True
# on kolun dis yuzunde eldivene inen kirmizi serit
for sg, k in ((1, 'forearm.L'), (-1, 'forearm.R')):
    m = part == k; a_, b_ = SEG[k]; _, t = seg_dist(P[m], a_, b_); idx = np.where(m)[0]
    pr = a_ + t[:, None] * (b_ - a_); dis = (P[m] - pr); dis /= np.linalg.norm(dis, axis=1)[:, None] + 1e-9
    kirmizi[idx[(t > 0.45) & (dis[:, 0] * sg > 0.55)]] = True
kirmizi |= (base == 'shin') & (z < 0.43)       # dizden asagi bot
kirmizi |= ~np.isin(base, ['upper_arm', 'forearm', 'hand']) & (z > 0.90) & (z < 0.94) & (ax < 0.22)   # bel bandi
col[kirmizi] = KIR

def cizgi(v, adim, lw):          # v: uzunluk birimi; adim araliklarla ince cizgi
    return np.abs(v - np.round(v / adim) * adim) < lw / 2

ag = np.zeros(n, bool)
# maske agi: yuzun ortasindan isinsal cizgiler + halkalar
d = P - HC; r = np.linalg.norm(d, axis=1) + 1e-9
th = np.arccos(np.clip(-d[:, 1] / r, -1, 1)); ph = np.arctan2(d[:, 2], d[:, 0])
mh = np.isin(base, ['head', 'neck'])
ag |= mh & (cizgi(th * r, 0.07 * AD, LW) | (cizgi(ph * round(10 / AD) / (2 * np.pi), 1, LW * round(10 / AD) / (2 * np.pi) / np.maximum(r * np.sin(th), 1e-3))))
# gogus agi: orumcekten disari isinsal + halkalar
gc = np.array([0.0, 0.0, 1.27])
dx, dz = x - gc[0], z - gc[2]; r2 = np.hypot(dx, dz) + 1e-9; p2 = np.arctan2(dz, dx)
mg = kirmizi & govde
ag |= mg & (cizgi(r2, 0.07 * AD, LW) | cizgi(p2 * round(12 / AD) / (2 * np.pi), 1, LW * round(12 / AD) / (2 * np.pi) / r2))
# eldiven ve bot: uzuv boyunca cizgiler + halkalar
for k in names:
    b = k.split('.')[0]
    if b not in ('hand', 'shin', 'foot'):
        continue
    m = (part == k) & kirmizi
    a, bb = SEG[k]; dd, t = seg_dist(P[m], a, bb)
    L = np.linalg.norm(bb - a); ax_ = (bb - a) / L
    q = P[m] - a; q -= np.outer(q @ ax_, ax_)
    u = np.cross(ax_, [0, -1, 0]) if abs(ax_[1]) < 0.9 else np.array([1.0, 0, 0]); u /= np.linalg.norm(u); v = np.cross(ax_, u)
    ang = np.arctan2(q @ v, q @ u); rr = np.linalg.norm(q, axis=1) + 1e-9
    ag[np.where(m)[0]] |= cizgi(t * L, 0.065 * AD, LW * 0.8) | cizgi(ang * round(6 / AD) / (2 * np.pi), 1, LW * 0.8 * round(6 / AD) / (2 * np.pi) / rr)
col[ag & kirmizi] = lin('#8A1220') if GERCEK else lin('#6E0C16')     # fotograftaki gibi koyu kirmizi kabarik ag
agmask = (ag & kirmizi).astype(float)

# gozler: kalin siyah cerceveli buyuk beyaz damla
on = (y < HC[1] + 0.01) & (base == 'head')
HW = 2 * float(ax[hm & (z > CENE + 0.1)].max()); print('HW', round(HW, 3))
zg = CENE + 0.50 * (TEPE - CENE)
for sg in (1, -1):
    # badem goz: ic ucu burna dogru sivri ve asagida, dis ucu yuvarlak ve yukari kalkik
    ex, ez = (x - sg * 0.25 * HW) * sg, z - zg
    a = math.radians(24)
    u, v = ex * math.cos(a) + ez * math.sin(a), -ex * math.sin(a) + ez * math.cos(a)
    A = 0.19 * HW; Bv = 0.15 * HW * np.clip(0.66 + 0.40 * (u / A), 0.35, 1.15)
    e = np.abs(u / A) ** 2.4 + np.abs(v / Bv) ** 2.0
    ic = on & (e < 1.0)
    cer = on & (e < 2.7) & ~ic
    col[cer] = KOYU; col[ic] = BEYAZ; isik[ic] = 1.0
# gogus orumcegi: gumus kenarli, uzun bacakli
oc = np.array([0.0, 1.235]); OS = 0.72
front = (y < 0) & govde
qx, qz = x / OS, (z - oc[1]) / OS
govde_o = (qx / 0.018) ** 2 + (qz / 0.040) ** 2 < 1
kafa_o = (qx / 0.013) ** 2 + ((qz - 0.050) / 0.014) ** 2 < 1
bacak = np.zeros(n, bool); bacak_k = np.zeros(n, bool)
for (sx, sz, ex2, ez2, ex3, ez3) in ((0.012, 0.025, 0.05, 0.065, 0.06, 0.12), (0.014, 0.008, 0.07, 0.03, 0.10, 0.06),
                                     (0.014, -0.008, 0.07, -0.03, 0.10, -0.07), (0.012, -0.025, 0.05, -0.07, 0.055, -0.13)):
    for sg in (1, -1):
        for (a1, a2) in (((sx * sg, sz), (ex2 * sg, ez2)), ((ex2 * sg, ez2), (ex3 * sg, ez3))):
            A = np.array([a1[0], a1[1]]); B = np.array([a2[0], a2[1]])
            Q = np.stack([qx, qz], 1); AB = B - A
            t = np.clip(((Q - A) @ AB) / (AB @ AB), 0, 1); dd = np.linalg.norm(Q - (A + t[:, None] * AB), axis=1)
            bacak |= dd < 0.0085
oru = front & (govde_o | kafa_o | bacak)
kenar = front & ~oru & (((qx / 0.023) ** 2 + (qz / 0.045) ** 2 < 1) | ((qx / 0.018) ** 2 + ((qz - 0.05) / 0.019) ** 2 < 1))
col[kenar] = GUMUS; col[oru] = KOYU
metal = kenar.astype(float)
goz_bolge = np.isclose(col, KOYU).all(1) | (isik > 0)
siyahmask = (~kirmizi & ~goz_bolge & ~kenar & ~oru).astype(float)
for ad_, v_ in (('agmask', agmask), ('metal', metal), ('siyahmask', siyahmask)):
    me.attributes.new(ad_, 'FLOAT', 'POINT').data.foreach_set('value', v_.astype(np.float32))
me.attributes.new('dinlenme', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', P.astype(np.float32).ravel())

ca = me.color_attributes.new('renk', 'FLOAT_COLOR', 'POINT')
ca.data.foreach_set('color', np.c_[col, np.ones(n)].astype(np.float32).ravel())
ia = me.attributes.new('isik', 'FLOAT', 'POINT'); ia.data.foreach_set('value', isik.astype(np.float32))

# toon gölgeleme: isik birkac net tona bolunur, piksele cevirince leke kalmaz
mat = bpy.data.materials.new('kostum'); mat.use_nodes = True
nt = mat.node_tree; N = nt.nodes; L = nt.links
for x_ in list(N):
    if x_.type != 'OUTPUT_MATERIAL': N.remove(x_)
out = [x_ for x_ in N if x_.type == 'OUTPUT_MATERIAL'][0]
an = N.new('ShaderNodeAttribute'); an.attribute_name = 'renk'
ai = N.new('ShaderNodeAttribute'); ai.attribute_name = 'isik'
dif = N.new('ShaderNodeBsdfDiffuse'); dif.inputs['Color'].default_value = (1, 1, 1, 1)
s2r = N.new('ShaderNodeShaderToRGB'); L.new(dif.outputs[0], s2r.inputs[0])
bw = N.new('ShaderNodeRGBToBW'); L.new(s2r.outputs['Color'], bw.inputs[0])
mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 0.22; L.new(bw.outputs[0], mu.inputs[0])
cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'; L.new(mu.outputs[0], cr.inputs[0])
el = cr.color_ramp.elements
el[0].position = 0.0; el[0].color = (0.42, 0.42, 0.46, 1)
el[1].position = 0.17; el[1].color = (0.68, 0.68, 0.7, 1)
e3 = el.new(0.38); e3.color = (0.92, 0.92, 0.92, 1)
e4 = el.new(0.75); e4.color = (1.12, 1.1, 1.08, 1)
mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
L.new(an.outputs['Color'], mx.inputs['A']); L.new(cr.outputs['Color'], mx.inputs['B'])
# kenar parlamasi: siyah kumas okunsun
lw_ = N.new('ShaderNodeLayerWeight'); lw_.inputs['Blend'].default_value = 0.25
rim = N.new('ShaderNodeMath'); rim.operation = 'GREATER_THAN'; rim.inputs[1].default_value = 0.72; L.new(lw_.outputs['Facing'], rim.inputs[0])
rm = N.new('ShaderNodeMix'); rm.data_type = 'RGBA'; rm.blend_type = 'ADD'
L.new(rim.outputs[0], rm.inputs['Factor']); L.new(mx.outputs['Result'], rm.inputs['A']); rm.inputs['B'].default_value = (0.05, 0.05, 0.07, 1)
g = N.new('ShaderNodeMix'); g.data_type = 'RGBA'          # goz beyazi isiktan bagimsiz
L.new(ai.outputs['Fac'], g.inputs['Factor']); L.new(rm.outputs['Result'], g.inputs['A']); L.new(an.outputs['Color'], g.inputs['B'])
em = N.new('ShaderNodeEmission'); L.new(g.outputs['Result'], em.inputs['Color'])
L.new(em.outputs[0], out.inputs['Surface'])
if GERCEK:   # fiziksel kumas: kirmizi hafif parlak, siyah file dokulu, ag cizgileri kabarik
    for x_ in list(N):
        if x_.type != 'OUTPUT_MATERIAL': N.remove(x_)
    def at(ad_):
        a_ = N.new('ShaderNodeAttribute'); a_.attribute_name = ad_; return a_
    bsd = N.new('ShaderNodeBsdfPrincipled'); L.new(bsd.outputs[0], out.inputs['Surface'])
    L.new(at('renk').outputs['Color'], bsd.inputs['Base Color'])
    am = at('metal'); L.new(am.outputs['Fac'], bsd.inputs['Metallic'])
    sm = at('siyahmask'); ri = at('isik')
    rough = N.new('ShaderNodeMapRange'); L.new(sm.outputs['Fac'], rough.inputs['Value'])
    rough.inputs['To Min'].default_value = 0.52; rough.inputs['To Max'].default_value = 0.68
    L.new(rough.outputs['Result'], bsd.inputs['Roughness'])
    bsd.inputs['Coat Weight'].default_value = 0.0
    bsd.inputs['Specular IOR Level'].default_value = 0.35
    bsd.inputs['Sheen Weight'].default_value = 0.08
    bsd.inputs['Emission Color'].default_value = (1, 1, 1, 1)
    em_ = N.new('ShaderNodeMath'); em_.operation = 'MULTIPLY'; em_.inputs[1].default_value = 0.35
    L.new(ri.outputs['Fac'], em_.inputs[0]); L.new(em_.outputs[0], bsd.inputs['Emission Strength'])
    # file doku: dinlenme koordinatinda kucuk hucreler (kemik bukunce kaymaz)
    dv = at('dinlenme'); vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'F1'; vo.inputs['Scale'].default_value = 380
    L.new(dv.outputs['Vector'], vo.inputs['Vector'])
    fm = N.new('ShaderNodeMath'); fm.operation = 'MULTIPLY'; L.new(vo.outputs['Distance'], fm.inputs[0]); L.new(sm.outputs['Fac'], fm.inputs[1])
    ha = N.new('ShaderNodeMath'); ha.operation = 'ADD'; L.new(fm.outputs[0], ha.inputs[0]); L.new(at('agmask').outputs['Fac'], ha.inputs[1])
    bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.4; bu.inputs['Distance'].default_value = 0.0025
    L.new(ha.outputs[0], bu.inputs['Height']); L.new(bu.outputs['Normal'], bsd.inputs['Normal'])
me.materials.append(mat)

# ---------------------------------------------------------------- poz araci
def pb(k):
    return ao.pose.bones[k]
def sifirla():
    for b in ao.pose.bones:
        b.matrix_basis = Matrix.Identity(4)
    ao.matrix_world = Matrix.Identity(4)
    bpy.context.view_layer.update()
def yonelt(k, d):
    """Kemigi dunya yonune d cevir (kemigin uzunluk ekseni)."""
    b = pb(k); Mb = b.matrix.copy()
    cur = Mb.col[1].to_3d().normalized()
    hedef = (ao.matrix_world.to_3x3().inverted() @ Vector(d)).normalized()
    q = cur.rotation_difference(hedef)
    R = q.to_matrix().to_4x4(); head = Mb.translation.copy()
    Mn = R @ Mb; Mn.translation = head
    b.matrix = Mn
    bpy.context.view_layer.update()
SIRA = ['hips', 'spine', 'chest', 'neck', 'head'] + [f'{k}.{s}' for s in 'LR' for k in JS]

def poz(yonler, kok=None):
    sifirla()
    if kok:
        ao.matrix_world = kok; bpy.context.view_layer.update()
    for k in SIRA:
        if k in yonler:
            yonelt(k, yonler[k])

def ayna(d):  # sol taraf yonunu saga aynala
    return (-d[0], d[1], d[2])

def kollar(ust_l, alt_l, ust_r, alt_r, el_l=None, el_r=None):
    r = {'upper_arm.L': ust_l, 'forearm.L': alt_l, 'upper_arm.R': ust_r, 'forearm.R': alt_r}
    r['hand.L'] = el_l or alt_l; r['hand.R'] = el_r or alt_r
    return r

def bacaklar(ust_l, alt_l, ust_r, alt_r, ayak_l=(0.05, -1, -0.3), ayak_r=(-0.05, -1, -0.3)):
    return {'thigh.L': ust_l, 'shin.L': alt_l, 'thigh.R': ust_r, 'shin.R': alt_r, 'foot.L': ayak_l, 'foot.R': ayak_r}

POZ = {
    # ayakta, 3/4 bakis, eller hafif yanlarda
    'durus': (dict(**kollar((0.42, 0.05, -1), (0.25, -0.2, -1), (-0.42, 0.05, -1), (-0.25, -0.2, -1)),
                   **bacaklar((0.08, 0, -1), (0.03, 0.03, -1), (-0.08, 0, -1), (-0.03, 0.03, -1)),
                   head=(0, -0.08, 1)), None, 28),
    # ag atisi: sag kol ileri-yana uzanmis, sol el belde
    'atis': (dict(**kollar((0.55, 0.15, -0.8), (-0.35, -0.6, -0.2), (-1, -0.45, 0.12), (-1, -0.5, 0.15), el_r=(-1, -0.55, 0.3)),
                  **bacaklar((0.28, -0.05, -1), (0.12, 0.08, -1), (-0.12, -0.1, -1), (-0.05, 0.05, -1)),
                  spine=(-0.08, 0, 1), chest=(-0.1, 0.02, 1), head=(-0.25, -0.1, 1)), None, 28),
    # sallanma: sol kol yukarida ipi tutuyor, dizler kirik
    'sallan': (dict(**kollar((0.25, 0.05, 1), (0.1, 0, 1), (-0.6, -0.5, -0.3), (-0.2, -0.9, 0.3)),
                    **bacaklar((0.45, -0.7, -0.45), (0.2, 0.5, -1), (-0.25, -0.45, -0.85), (-0.15, 0.8, -0.6)),
                    **{'shoulder.L': (0.75, 0, 0.6)},
                    spine=(0.05, -0.1, 1), chest=(0.08, -0.05, 1), head=(0, -0.35, 1)), None, 28),
    # bas asagi ipte sarkma: bacaklar yukari, kollar asagi sarkiyor
    'sarkma': (dict(**kollar((-0.6, -0.2, -0.8), (-0.2, -0.3, -1), (0.6, -0.2, -0.8), (0.25, -0.35, -1)),  # ters donunce .L dunyada -x
                    **bacaklar((0.03, 0.05, 1), (0.0, 0.15, 1), (-0.03, -0.1, 1), (-0.02, 0.25, 0.95), (0.05, -1, 0.2), (-0.05, -1, 0.2)),
                    spine=(0, 0, -1), chest=(0, 0, -1), neck=(0, -0.1, -1), head=(0, -0.2, -1)), 'ters', 15),
    # klasik comelme: dizler acik, bir el yerde
    'comel': (dict(**kollar((0.35, -0.6, -0.7), (0.1, -0.3, -1), (-0.6, -0.3, -0.75), (-0.2, -0.7, -0.6)),
                   **bacaklar((0.75, -0.6, -0.2), (0.05, 0.25, -1), (-0.7, -0.6, -0.25), (-0.05, 0.25, -1)),
                   spine=(0, -0.6, 0.8), chest=(0, -0.7, 0.7), head=(0, -0.3, 1)), 'comel', 22),
}

# ---------------------------------------------------------------- isik ve kamera
eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
sc.render.engine = 'CYCLES' if GERCEK else 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in eng else ('BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in eng else eng[0])
sc.view_settings.view_transform = 'Standard'
sc.render.film_transparent = True
wo = bpy.data.worlds.new('dunya'); sc.world = wo; wo.use_nodes = True
wo.node_tree.nodes['Background'].inputs['Color'].default_value = (0.3, 0.32, 0.38, 1)
wo.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.35
def gunes(ad, rx, rz, e, renk=(1, 1, 1)):
    l = bpy.data.lights.new(ad, 'SUN'); l.energy = e; l.color = renk; l.angle = math.radians(8)
    ob = bpy.data.objects.new(ad, l); sc.collection.objects.link(ob)
    ob.rotation_euler = (math.radians(rx), 0, math.radians(rz)); return ob
def alan(ad, yer, hedef, w, boy, renk=(1, 1, 1)):
    l = bpy.data.lights.new(ad, 'AREA'); l.energy = w; l.size = boy; l.color = renk
    ob = bpy.data.objects.new(ad, l); sc.collection.objects.link(ob); ob.location = yer
    ob.rotation_euler = (Vector(hedef) - Vector(yer)).to_track_quat('-Z', 'Y').to_euler(); return ob
if GERCEK:   # stüdyo: yumusak ana isik, dolgu, soguk kenar isigi
    alan('ana', (-2.2, -3.2, 3.0), (0, 0, 1.1), 420, 2.6)
    alan('dolgu', (2.8, -2.4, 1.4), (0, 0, 1.0), 110, 3.0, (1.0, 0.92, 0.88))
    alan('arka', (1.2, 3.0, 2.6), (0, 0, 1.3), 600, 1.5, (0.75, 0.85, 1.0))
    alan('arka2', (-1.8, 2.6, 1.8), (0, 0, 1.0), 260, 1.5, (0.8, 0.88, 1.0))
    wo.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.12
    cy = sc.cycles; cy.samples = int(os.environ.get('ORNEK', '48')); cy.use_denoising = True
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
        for dv_ in pr.devices: dv_.use = True
        cy.device = 'GPU'
    except Exception as ex_:
        print('GPU yok', ex_)
else:
    gunes('ana', 52, -35, 3.6)
    gunes('arka', -60, 160, 3.0, (0.75, 0.85, 1.0))     # kenar isigi: siyah kollar okunsun
    gunes('dolgu', 75, 60, 0.8, (1.0, 0.85, 0.8))

GX, GY, SS = 240, 220, 6                 # izgara ve ust ornekleme
PX_M = 126 / (KAFA_UST + 0.01)           # izgara pikseli / metre: ayakta boy 126 piksel
cam = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = GX / PX_M
sc.render.resolution_x, sc.render.resolution_y = GX * SS, GY * SS
z_merkez = (198 - GY / 2) / PX_M         # ayak tabani 198. satirda
sc.eevee.taa_render_samples = 32

def kamera(aci):
    a = math.radians(aci); R = 6
    cam.location = (R * math.sin(a), -R * math.cos(a), z_merkez)
    cam.rotation_euler = (math.radians(90), 0, a)

for ad, (yon, kok, aci) in POZ.items():
    if POZLAR and ad not in POZLAR:
        continue
    km = None
    if kok == 'ters':      # bas asagi: ayaklar yukarida, bas tabana yakin
        km = Matrix.Translation((0, 0, KAFA_UST + 0.02)) @ Matrix.Rotation(math.pi, 4, 'Y')
    if kok == 'comel':
        km = Matrix.Translation((0, 0, -0.38))
    poz(yon, km)
    kamera(aci)
    sc.render.filepath = os.path.join(OUT, ad + '.png')
    bpy.ops.render.render(write_still=True)
    print('POZ', ad)
print('BITTI')
