# Masaüstü Grogu için 3D kare seti: iskelet rig_animate.py'den gelir, burada daha geniş
# bir hareket kütüphanesi + basit aksesuarlar (taş, kâse, kurabiye) var. Çıktı:
#   ~/Desktop/maskot/grogu/overlay-frames-3d/<durum>/<NN>.png + manifest.json (72 durum)
#   blender -b grogu.blend --python tools/overlay3d.py -- [--only a,b] [--test]
import bpy, math, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'rig_animate.py')).read().split('# ---------- animasyonlar ----------')[0])
import argparse
ap2 = argparse.ArgumentParser(); ap2.add_argument('--only', default=''); ap2.add_argument('--test', action='store_true')
B, _ = ap2.parse_known_args(argv)
OUT = os.path.expanduser('~/Desktop/maskot/grogu/overlay-frames-3d')
W, H = 480, 440            # 240x220 tuvalin 2 katı (retina)

TAU = math.tau
def sn(t, f=1, ph=0): return math.sin(TAU * (f * t + ph))
def bump(t, c, w): return math.exp(-((t - c) / w) ** 2)
def ears(up, wob=0.0, asym=0.0): return {'ear.P': {'ry': -(up + wob + asym)}, 'ear.N': {'ry': (up + wob - asym)}}
def merge(*ds):
    out = {}
    for d in ds:
        for k, v in d.items(): out.setdefault(k, {}).update(v)
    return out
def breath(t, a=0.012): return {'spine': {'sz': 1 + a * sn(t)}}

# ---- aksesuarlar ----
def mat(name, rgb, rough=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    return m
def prop(name, kind, scale, m):
    if kind == 'sphere': bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12)
    else: bpy.ops.mesh.primitive_cylinder_add(vertices=32)
    o = bpy.context.active_object; o.name = name; o.scale = scale; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    o.hide_render = True; return o
STONE = prop('tas', 'sphere', (0.075, 0.065, 0.055), mat('tas', (0.32, 0.31, 0.29), 0.8))
BOWL = prop('kase', 'sphere', (0.12, 0.12, 0.06), mat('kase', (0.45, 0.30, 0.18), 0.5))
SOUP = prop('corba', 'cylinder', (0.095, 0.095, 0.004), mat('corba', (0.55, 0.42, 0.12), 0.3))
COOKIE = prop('kurabiye', 'cylinder', (0.05, 0.05, 0.022), mat('kurabiye', (0.45, 0.70, 0.90), 0.5))
PROPS = [STONE, BOWL, SOUP, COOKIE]
def place(o, x, y, z, s=1.0, rx=0):
    o.hide_render = False; o.location = (x, y, z); o.rotation_euler = (math.radians(rx), 0, 0)
    o.scale = tuple(v * s for v in o['base']) if 'base' in o else o.scale
for o in PROPS: o['base'] = tuple(o.scale)

# ---- hareketler: her biri (t) -> (poz, aksesuar kurulumu) ----
def a_idle(t):
    tw = 10 * bump(t, .62, .04)
    return merge(breath(t), {'head': {'ry': 2.5 * sn(t, 1, .2), 'rz': 4 * sn(t, 1, .1)}}, ears(2 * sn(t, 1, .4), tw))
def a_walk(t):
    return merge({'root': {'rz': -55, 'dz': 0.02 * abs(sn(t, 1))}, 'spine': {'ry': 5 * sn(t)},
                  'head': {'ry': -3 * sn(t)}, 'arm.P': {'rx': 12 * sn(t)}, 'arm.N': {'rx': -12 * sn(t)}}, ears(3, 3 * sn(t, 2)))
def a_think(t):
    return merge(breath(t, .008), {'head': {'ry': 9, 'rz': 10 * sn(t), 'rx': 4}, 'arm.N': {'ry': 35, 'rx': -25}}, ears(-6, 2 * sn(t, 2)))
def a_force(t, stone=False):
    tr = 1.2 * sn(t, 4)
    if stone: place(STONE, 0.05, -0.45, 0.12 + 0.25 * (0.5 - 0.5 * math.cos(TAU * t)) + 0.01 * tr)
    return merge(breath(t, .01), {'head': {'rx': 6 + tr * .5, 'rz': -4}, 'arm.P': {'ry': -55 + tr, 'rx': -35}}, ears(-10, tr))
def a_success(t):
    b = abs(sn(t)); return merge({'root': {'dz': .045 * b}, 'spine': {'sz': 1 - .03 * (1 - b)}, 'head': {'rz': 6 * sn(t), 'rx': -6},
        'arm.P': {'ry': -25 - 10 * b}, 'arm.N': {'ry': 25 + 10 * b}}, ears(14, 6 * sn(t, 2)))
def a_fail(t):
    return merge({'head': {'rx': 16 + 2 * sn(t), 'rz': 6 * sn(t, .5)}, 'spine': {'sz': .985 + .006 * sn(t)}}, ears(-22, 1.5 * sn(t)))
def a_error(t):
    return merge(a_fail(t), {'head': {'rz': 14 * sn(t, 2)}})
def a_question(t):
    return merge({'root': {'dz': max(0., sn(t)) * .025}, 'head': {'ry': -14 + 3 * sn(t), 'rx': -4}}, ears(8, 3 * sn(t, 2), 6))
def a_permission(t):
    return merge(a_question(t), {'arm.P': {'ry': -70 + 8 * sn(t, 2), 'rx': -10}})
def a_sub(t):
    return merge(breath(t), {'head': {'rz': 22 * sn(t)}, 'arm.P': {'ry': -30 - 10 * sn(t, 2)}, 'arm.N': {'ry': 30 - 10 * sn(t, 2, .5)}}, ears(6, 4 * sn(t, 2)))
def a_greet(t):
    return merge(breath(t), {'head': {'ry': -6, 'rx': -4}, 'arm.P': {'ry': -95 + 14 * sn(t, 2), 'rx': -10}}, ears(10, 4 * sn(t, 2)))
def a_sleep(t):
    return merge({'head': {'rx': 22, 'ry': 8}, 'spine': {'sz': .98 + .02 * sn(t)}}, ears(-18, 1 * sn(t)))
def a_read(t):
    return merge(breath(t, .006), {'head': {'rx': 14, 'rz': 8 * sn(t, 1)}, 'arm.P': {'rx': -40, 'ry': -10}, 'arm.N': {'rx': -40, 'ry': 10}}, ears(-4))
def a_type(t):
    j = sn(t, 4)
    return merge(breath(t, .006), {'head': {'rx': 10}, 'arm.P': {'rx': -45 + 6 * j, 'ry': -8}, 'arm.N': {'rx': -45 - 6 * j, 'ry': 8}}, ears(-2, 2 * j))
def a_search(t):
    return merge(breath(t), {'head': {'rz': 32 * sn(t), 'rx': -3}}, ears(10, 2 * sn(t, 2)))
def a_test(t):
    return merge(breath(t), {'head': {'ry': 12 * sn(t), 'rx': 4}}, ears(4, 0, 8 * sn(t)))
def a_nod(t, amp=12):
    return merge(breath(t), {'head': {'rx': amp * max(0., sn(t, 2))}}, ears(4, 3 * sn(t, 2)))
def a_compact(t):
    k = 0.5 - 0.5 * math.cos(TAU * t)
    return merge({'spine': {'sz': 1 - .12 * k, 'sx': 1 + .06 * k}, 'head': {'rx': 6 * k}}, ears(-14 * k))
def a_full(t):
    k = 0.5 - 0.5 * math.cos(TAU * t)
    return merge({'spine': {'sz': 1 + .05 * k, 'sx': 1 + .08 * k}, 'head': {'rz': 5 * sn(t, 3) * k}}, ears(12 * k, 3 * sn(t, 4)))
def a_server(t):
    return merge({'root': {'dz': .015 * abs(sn(t, 2))}, 'head': {'rx': 6 * abs(sn(t, 2))}}, ears(5, 5 * sn(t, 2)))
def a_dance(t):
    return merge({'root': {'dz': .03 * abs(sn(t, 2))}, 'spine': {'ry': 10 * sn(t)}, 'head': {'ry': -8 * sn(t)},
                  'arm.P': {'ry': -40 - 30 * max(0., sn(t)), 'rx': -10}, 'arm.N': {'ry': 40 + 30 * max(0., -sn(t)), 'rx': -10}}, ears(8, 8 * sn(t, 2)))
def a_dizzy(t):
    return merge({'head': {'rz': 18 * sn(t, 2), 'ry': 12 * sn(t, 2, .25)}, 'spine': {'ry': 4 * sn(t)}}, ears(0, 10 * sn(t, 3), 6 * sn(t)))
def a_robot(t):
    q = round(sn(t, 1) * 3) / 3
    return merge({'head': {'rz': 25 * q}, 'arm.P': {'ry': -45 * max(0, q), 'rx': -20}, 'arm.N': {'ry': 45 * max(0, -q), 'rx': -20}}, ears(0))
def a_spin(t):
    return merge({'root': {'rz': 360 * t}}, breath(t), ears(4, 2 * sn(t, 3)))
def a_jump(t):
    j = max(0., sn(t)) ; return merge({'root': {'dz': .16 * j}, 'arm.P': {'ry': -60 * j}, 'arm.N': {'ry': 60 * j}}, ears(18 * j - 4))
def a_soup(t):
    lift = bump(t, .5, .16)
    place(BOWL, 0, -0.36, 0.60 + 0.12 * lift, 1, -30 * lift); place(SOUP, 0, -0.36 - .01 * lift, 0.645 + 0.12 * lift, 1, -30 * lift)
    return merge(breath(t), {'head': {'rx': -10 * lift + 4}, 'arm.P': {'rx': -55 - 20 * lift, 'ry': 15}, 'arm.N': {'rx': -55 - 20 * lift, 'ry': -15}},
                 ears(4 + 10 * bump(t, .82, .06)))
def a_cookie(t):
    k = [1, .75, .5, .25, 0][min(4, int(t * 5))]
    near = 0.5 - 0.5 * math.cos(TAU * t * 5)
    if k > 0: place(COOKIE, -0.04, -0.30, 0.62 + .06 * near, 1.0, 80); COOKIE.scale = (0.05 * (0.4 + .6 * k), 0.05 * (0.4 + .6 * k), 0.022)
    return merge(breath(t), {'head': {'rx': -4 * near}, 'arm.N': {'rx': -70 - 15 * near, 'ry': -25}}, ears(4, 6 * sn(t, 5)))

# ---- durum -> (hareket, kare sayısı, kare süresi ms, döngü) ----
LIB = {
 'idle': (a_idle, 36, 110), 'walking': (a_walk, 12, 70), 'thinking': (a_think, 30, 100), 'tool': (a_force, 24, 90),
 'success': (a_success, 18, 80), 'fail': (a_fail, 30, 100), 'error': (a_error, 24, 90), 'question': (a_question, 24, 100),
 'permission': (a_permission, 24, 90), 'sub': (a_sub, 30, 90), 'greet': (a_greet, 24, 90), 'sleep': (a_sleep, 30, 140),
 'read': (a_read, 30, 100), 'type': (a_type, 16, 80), 'search': (a_search, 30, 90), 'test': (a_test, 24, 100),
 'nod': (a_nod, 24, 90), 'compact': (a_compact, 24, 100), 'full': (a_full, 24, 100), 'server': (a_server, 24, 90),
 'dance': (a_dance, 32, 85), 'dizzy': (a_dizzy, 32, 90), 'robot': (a_robot, 24, 120), 'spin': (a_spin, 40, 90),
 'jump': (a_jump, 20, 70), 'force': (lambda t: a_force(t, True), 40, 100), 'soup': (a_soup, 40, 110), 'cookie': (a_cookie, 40, 110),
}
ONCE = {'success', 'force', 'soup', 'cookie'}
STATES = {
 'idle': 'idle', 'walking': 'walking', 'thinking': 'thinking', 'tool_running': 'tool', 'tool_success': 'success',
 'tool_failure': 'fail', 'question': 'question', 'permission': 'permission', 'subagent_running': 'sub', 'done': 'cookie',
 'auth_success': 'success', 'asleep': 'sleep', 'using-tool': 'tool', 'directing-helpers': 'sub', 'greeting': 'greet',
 'reading': 'read', 'writing': 'type', 'running-commands': 'tool', 'searching-web': 'search', 'searching-code': 'search',
 'testing': 'test', 'committing': 'nod', 'waiting-for-you': 'question', 'error': 'error', 'compacting': 'compact',
 'context-nearly-full': 'full', 'plan-progress': 'nod', 'server-running': 'server', 'typing': 'type',
 'gag-hallucinate': 'dizzy', 'gag-tokens': 'dance', 'gag-context': 'full', 'gag-prompt': 'question', 'gag-robot': 'robot',
 'gag-nap': 'sleep', 'gag-coffee': 'soup', 'gag-dance': 'dance', 'gag-buffering': 'spin', 'gag-deploy': 'jump',
 'gag-force': 'force', 'gag-soup': 'soup', 'gag-cookie': 'cookie',
}
old = json.load(open(os.path.expanduser('~/Desktop/maskot/grogu/overlay-frames/manifest.json')))['states']
for s in old:                                   # aksesuarlı ve -fluid sürümler temel harekete bağlanır
    if s not in STATES:
        base = s.replace('-fluid', '')
        for acc in ('-wizard-hat', '-sunglasses', '-crown', '-nightcap', '-propeller-cap'): base = base.replace(acc, '')
        STATES[s] = STATES.get(base, 'idle')

# ---- kamera / render ----
r = scn.render; r.resolution_x, r.resolution_y = W, H; r.resolution_percentage = 100
r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
cam = scn.camera; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1.30
piv = bpy.data.objects.get('cam_pivot')
if piv: piv.location.z = 0.5 * 1.30 * H / W - 0.06
try: scn.eevee.taa_render_samples = 24
except Exception: pass

os.makedirs(OUT, exist_ok=True)
done = {}
for key, (fn, n, ms) in LIB.items():
    if B.only and key not in B.only.split(','): continue
    d = os.path.join(OUT, '_lib', key); os.makedirs(d, exist_ok=True)
    for i in ([n // 3] if B.test else range(n)):
        for o in PROPS: o.hide_render = True
        COOKIE.scale = COOKIE['base']
        pose(fn(i / n)); r.filepath = os.path.join(d, f'{i:02d}.png')
        bpy.ops.render.render(write_still=True)
    done[key] = (n, ms); print('BITTI', key, n, flush=True)

if not B.test and not B.only:
    states = {}
    for s, key in STATES.items():
        n, ms = LIB[key][1], LIB[key][2]
        states[s] = {'frames': [f'../_lib/{key}/{i:02d}.png' for i in range(n)], 'durationsMs': [ms] * n,
                     'loop': not (key in ONCE and s not in ('tool_running',))}
    json.dump({'canvas': {'width': 240, 'height': 220}, 'facing': 'left', 'smooth': True, 'states': states},
              open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1)
    print('MANIFEST', len(states))
