"""Tum karakterlerin karelerini, yardimcilarini ve ekran efektlerini uretir.

    python3 karakterler/uret.py                 # hepsi -> karakterler/kareler/<id>/
    python3 karakterler/uret.py spiderman       # tek karakter
"""
import json
import math
import random
import shutil
import sys
from multiprocessing import Pool
from pathlib import Path
from PIL import Image, ImageDraw
from pikselkit import *
from kadro import *

KOK = Path(__file__).resolve().parent
sin = lambda q: math.sin(q * 2 * math.pi)
cos = lambda q: math.cos(q * 2 * math.pi)
AG, AGG = '#F4F8FF', '#A9BBDC'
TURUNCU = ['#8A2E08', '#D8600C', '#FF9A20', '#FFD060', '#FFF6C8']
FONT = {'?': ['.###.', '#...#', '...#.', '..#..', '.....', '..#..'], '!': ['##', '##', '##', '##', '..', '##'],
        'Z': ['####', '..#.', '.#..', '####'], 'B': ['###.', '#..#', '###.', '#..#', '###.'], 'A': ['.##.', '#..#', '####', '#..#', '#..#'],
        'M': ['#...#', '##.##', '#.#.#', '#...#', '#...#'], 'K': ['.#.#.', '#####', '#####', '.###.', '..#..']}


def yazi(t, x, y, ch, renk, boy=1.0, kontur=None):
    if kontur:
        for i, j in ((-.5, 0), (.5, 0), (0, -.5), (0, .5), (.5, .5), (-.5, -.5), (.5, -.5), (-.5, .5)):
            t.desen(x + i, y + j, FONT[ch], kontur, boy)
    t.desen(x, y, FONT[ch], renk, boy)


def ip(t, a, b, sarkma=0.0):
    t.cizgi((a[0] + 0.5, a[1]), (b[0] + 0.5, b[1]), AGG, sarkma)
    t.cizgi(a, b, AG, sarkma)


def birlestir(arka, f):
    arka.ustune(f)
    return arka


def alev(t, a, dx, dy, p, rampa=('#2B7FD8', '#7FE0FF', '#FFFFFF')):
    boy = 6 + 2.4 * sin(p * 3)
    for r, w, l in ((2.2, rampa[0], 1), (1.5, rampa[1], 0.75), (0.8, rampa[2], 0.5)):
        kapsul(t, a, (a[0] + dx * boy * l, a[1] + dy * boy * l), r, 0.3, w)


def mandala(t, m, r, p):
    for q, k in ((r, 0.45), (r * 0.72, 0.3)):
        cember(t, m, q, TURUNCU[2], k)
    for kay in (0, 0.125):
        c = [(m[0] + r * 0.98 * cos(i / 4 + p / 4 + kay), m[1] + r * 0.98 * sin(i / 4 + p / 4 + kay)) for i in range(4)]
        for i in range(4):
            t.cizgi(c[i], c[(i + 1) % 4], TURUNCU[3 if kay else 2])
    cember(t, m, r * 0.28, TURUNCU[4], 0.35)
    for i in range(7):
        a = i / 7 - p
        t.koy(m[0] + (r + 1.6) * cos(a), m[1] + (r + 1.6) * sin(a), TURUNCU[3])


def portal(t, m, rx, ry, p, rnd, ic='#1A1030'):
    if ic:
        t.parca(alan(t, Eksen(*m), ry + 1, lambda u, v: ic if (u / rx) ** 2 + (v / ry) ** 2 < 0.9 else None))
    for i in range(int(rx * 16)):
        a = rnd.random()
        k = 1 + abs(rnd.gauss(0, 0.075))
        t.koy(m[0] + rx * k * cos(a), m[1] + ry * k * sin(a), TURUNCU[4 if k < 1.03 else 3 if k < 1.08 else 2 if k < 1.15 else 1])
    for i in range(9):
        a = i / 9 + p
        x, y = m[0] + rx * 1.05 * cos(a), m[1] + ry * 1.05 * sin(a)
        t.cizgi((x, y), (x - 2.4 * sin(a) * 1.0, y + 2.4 * cos(a)), TURUNCU[3])


# ---- Durumlar: her biri (kare sayisi, ms, dongu, fonksiyon(k, p, i)) ----

def bekle(k, p, i):
    n = 0.5 - 0.5 * cos(p)
    return figur(k, goz='kapali' if i == 13 else 'acik', kafa_dy=0.7 * n, sol_el=(-13.5 - 0.4 * n, 1 + 0.5 * n), sag_el=(13.5 + 0.4 * n, 1 + 0.5 * n), faz=p, ruzgar=1.2 * sin(p))[0]


def adim(q, boy=8.0, kalk=5.0):
    q %= 1
    if q < 0.5:
        return boy - 4 * boy * q, 17.4
    z = (q - 0.5) * 2
    return -boy + 2 * boy * z, 17.4 - kalk * math.sin(math.pi * z)


def yuru(k, p, i):
    a, b = adim(p), adim(p + 0.5)
    return figur(k, y=78 - 1.1 * abs(sin(p)), aci=4, bakis=(2.4, 0), kafa_aci=-2, sol_ayak=(a[0] - 1.5, a[1]), sag_ayak=(b[0] + 1.5, b[1]), sol_diz=-1, sag_diz=-1,
                 ayak_yon=(1, 1), sol_el=(-10 - 5 * cos(p), -1 - 1.5 * abs(cos(p))), sag_el=(11 + 5 * cos(p), -1 - 1.5 * abs(cos(p))), ruzgar=-6 + sin(p), kalk=2, faz=p)[0]


def dusun(k, p, i):
    n = sin(p)
    if k.id == 'spiderman':
        x = 59.5 + 1.6 * n
        t = Tuval()
        ip(t, (59.5, 0), (x, 26))
        return birlestir(t, figur(k, x=x, y=46, aci=180 - 3 * n, goz='kapali' if i == 9 else 'kisik', bakis=(1.4 * sin(p + 0.2), 1), sol_ayak=(-1.3, 19.5), sag_ayak=(1.3, 19.5), ayak_yon=(1, -1),
                                 sag_el=(5, -14.5), on=('sag',), sol_el=(4, -6), sol_dirsek=-1, kafa_aci=5)[0])
    if k.id == 'strange':
        y = 80 + 2 * n
        t = Tuval()
        for j in range(10):
            a = j / 10 + p / 2
            arka = sin(a) < 0
            if arka:
                daire(t, (59.5 + 27 * cos(a), y - 6 + 7 * sin(a)), 0.9, TURUNCU[2])
        f = figur(k, y=y, goz='kapali', sol_ayak=(6, 5), sag_ayak=(-6, 6), sol_el=(-13, 1), sag_el=(13, 1), sol_tur='acik', sag_tur='acik', ruzgar=2 * n, kalk=6, pelerin_gen=17, faz=p)[0]
        for j in range(10):
            a = j / 10 + p / 2
            if sin(a) >= 0:
                daire(f, (59.5 + 27 * cos(a), y - 6 + 7 * sin(a)), 1.2, TURUNCU[3])
        return birlestir(t, f)
    f, _ = figur(k, goz='kapali' if i == 9 else 'kisik', bakis=(1.6 * sin(p), -1.6), kafa_aci=4, kafa_dy=0.4 * n, sag_el=(4.6, -15.4 + 0.5 * n), on=('sag',), sol_el=(4, -4), sol_dirsek=-1, faz=p, ruzgar=n, agiz=0.2)
    if k.id == 'ironman':  # hologram
        for y in range(38, 62):
            if (y + i) % 3:
                f.cizgi((86, y), (109, y), '#2B9FD855')
        for a, b in (((86, 38), (109, 38)), ((109, 38), (109, 62)), ((109, 62), (86, 62)), ((86, 62), (86, 38))):
            f.cizgi(a, b, '#8FEFFF')
        for j in range(5):
            f.cizgi((89 + j * 4, 59), (89 + j * 4, 57 - 8 * abs(sin(p + j * 0.13))), '#C8FAFF', kalin=3)
        cember(f, (103, 45), 3, '#C8FAFF', 0.3)
        f.cizgi((103, 45), (103 + 3 * cos(p), 45 + 3 * sin(p)), '#FFFFFF')
    else:
        for j in range(3):
            acik = p * 4 % 4 > j + 0.5
            daire(f, (84 + j * 5.5, 40 - j * 4.5), 1.3 + 0.5 * j, '#FFFFFF' if acik else '#C8D2E0', k.kontur)
    return f


def guc(k, p, i, uzun=False):
    rnd = random.Random(i * 7 + 1)
    n = sin(p)
    if k.id == 'spiderman':
        sag = p < 0.5
        q = (p * 2) % 1
        uz = min(1, q * 2.4)
        kw = dict(goz='kisik', bakis=(2.4 if sag else -2.4, 0), aci=-4 if sag else 4, faz=p)
        ileri, geri = (25, -14), (-12, -2)
        if sag:
            f, el = figur(k, x=56, sag_el=ileri, sag_tur='thwip', sol_el=geri, on=('sag',), **kw)
            h = el['sag']
            yon = 1
        else:
            f, el = figur(k, x=63, sol_el=(-25, -14), sol_tur='thwip', sag_el=(12, -2), on=('sol',), **kw)
            h = el['sol']
            yon = -1
        if q < 0.85:
            a = (h[0] + 4 * yon, h[1])
            b = (a[0] + yon * uz * 40, a[1] - 6 * uz)
            ip(f, a, b, 1.5 * (1 - uz))
            if uz < 1:
                for z in (-3, 0, 3):
                    f.cizgi(b, (b[0] + 3 * yon, b[1] + z), AG)
        return f
    if k.id == 'ironman':
        f, el = figur(k, x=50, goz='kisik', bakis=(2.4, 0), aci=-3, sag_el=(26, -13), sag_tur='acik', on=('sag',), sol_el=(-12, -3), sol_ayak=(-8, 17), sag_ayak=(6, 17))
        m = (el['sag'][0] + 4.5, el['sag'][1])
        if p < 0.45:
            r = 1 + 4 * p / 0.45
            daire(f, m, r, '#2BA8E8'); daire(f, m, r * 0.7, '#9DF1FF'); daire(f, m, r * 0.4, '#FFFFFF')
            for j in range(5):
                a = rnd.random()
                f.cizgi((m[0] + 9 * cos(a), m[1] + 9 * sin(a)), (m[0] + 6 * cos(a), m[1] + 6 * sin(a)), '#9DF1FF')
        elif p < 0.8:
            kal = 3.4 + 0.8 * (i % 2)
            for r, c in ((kal, '#2BA8E8'), (kal * 0.7, '#9DF1FF'), (kal * 0.38, '#FFFFFF')):
                kapsul(f, m, (125, m[1]), r, r, c)
            daire(f, m, kal + 1.4, '#9DF1FF'); daire(f, m, kal, '#FFFFFF')
        return f
    if k.id == 'doom':
        f, el = figur(k, goz='kisik', sol_el=(-19, -16 - n), sag_el=(19, -16 + n), sol_tur='acik', sag_tur='acik', on=('sol', 'sag'), sol_dirsek=-1, sag_dirsek=1, ruzgar=3 * n, kalk=4, pelerin_gen=17, faz=p)
        for ad in ('sol', 'sag'):
            h = el[ad]
            r = 3.4 + 0.7 * (i % 2)
            m = (h[0] + h[2] * 5, h[1] + h[3] * 5)
            daire(f, m, r, '#1F9A44'); daire(f, m, r * 0.68, '#6CF08A'); daire(f, m, r * 0.35, '#F4FFF0')
            for j in range(3):
                a = rnd.random()
                simsek(f, m, (m[0] + 13 * cos(a), m[1] - abs(11 * sin(a))), '#2FBF58', '#E8FFE8', rnd, 5, 2)
        return f
    if k.id == 'strange':
        f, el = figur(k, goz='kisik', aci=2 * n, sol_el=(-20, -13 + 2 * n), sag_el=(20, -13 - 2 * n), sol_tur='acik', sag_tur='acik', on=('sol', 'sag'), ruzgar=4 * n, kalk=3, pelerin_gen=16, faz=p)
        for ad, y in (('sol', 1), ('sag', -1)):
            h = el[ad]
            mandala(f, (h[0] + h[2] * 6, h[1] + h[3] * 6), 11, p * y)
        return f
    if k.id == 'deadpool':
        q = p
        a = -150 + 200 * (0.5 - 0.5 * cos(min(1, q * 1.5) / 2 * 1)) if q < 0.66 else 50 - 200 * (q - 0.66) / 0.34
        ra = math.radians(a)
        t = Tuval()
        f, el = figur(k, goz='kisik', bakis=(2, 0), aci=4 * math.sin(ra), sag_el=(12 + 9 * math.cos(ra), -9 + 9 * math.sin(ra)), on=('sag',), sol_el=(-17, -8), kilic=True, sol_ayak=(-8, 17), sag_ayak=(7, 17.4))
        for s, h, rr in ((1, el['sag'], ra), (-1, el['sol'], math.radians(-120 + 10 * n))):
            u = (math.cos(rr), math.sin(rr))
            nok = lambda d, z=0: (h[0] + u[0] * d - u[1] * z, h[1] + u[1] * d + u[0] * z)
            kapsul(f, nok(-4), nok(2), 1.0, 1.0, K_KAHVE, k.kontur)
            poli(f, Eksen(0, 0), [nok(3, -1.1), nok(24, -1.1), nok(27, 1.1), nok(3, 1.1)], '#D8E2EE', k.kontur)
            f.cizgi(nok(4, 0.6), nok(25, 0.6), '#FFFFFF')
            kapsul(f, nok(2.6, -2.2), nok(2.6, 2.2), 0.7, 0.7, K_ALTIN, k.kontur)
        if 0.1 < q < 0.6:
            for j in range(26):
                z = ra - j * 0.045
                for d in (22, 24, 26):
                    f.px.setdefault((int((el['sag'][0] + d * math.cos(z)) * 2), int((el['sag'][1] + d * math.sin(z)) * 2)), '#FFFFFF' if j < 12 else '#FFFFFF88')
        return f
    if k.id == 'loki':
        f, el = figur(k, goz='kisik', sol_el=(-18, -12), sag_el=(18, -12), sol_tur='acik', sag_tur='acik', on=('sol', 'sag'), sol_dirsek=-1, sag_dirsek=1, ruzgar=3 * n, faz=p, kalk=2, pelerin_gen=15)
        for j in range(26):
            a = j / 26 + p
            r = 26 + 3 * sin(j * 0.37 + p)
            daire(f, (59.5 + r * cos(a), 62 + r * 0.42 * sin(a)), 0.5 + 0.7 * (0.5 + 0.5 * sin(j * 0.21 + p)), ['#1F9A5C', '#46D88A', '#C8FFDC'][j % 3])
        for ad in ('sol', 'sag'):
            h = el[ad]
            m = (h[0] + h[2] * 5, h[1] + h[3] * 5 - 1)
            daire(f, m, 3 + 0.5 * n, '#1F9A5C'); daire(f, m, 2, '#6CF0A8'); daire(f, m, 1, '#F0FFF4')
        return f
    t = Tuval()  # venom
    for j, (bx, by) in enumerate(((-34, -22), (-38, -2), (34, -26), (39, -6))):
        a = (59.5 + (-6 if bx < 0 else 6), 68)
        o = (59.5 + bx * 0.6, 68 + by * 0.4 - 12 + 5 * sin(p + j * 0.27))
        b = (59.5 + bx + 4 * sin(p + j * 0.3), 68 + by + 5 * cos(p + j * 0.21))
        kapsul(t, a, o, 2.6, 2.0, K_SIYAH, k.kontur); kapsul(t, o, b, 2.0, 0.7, K_SIYAH, k.kontur); kapsul(t, a, o, 2.6, 2.0, K_SIYAH)
    t.siluet(k.kontur)
    return birlestir(t, figur(k, goz='kisik', agiz=0.75 + 0.25 * n, y=79, sol_el=(-19, -4 + n), sag_el=(19, -4 - n), sol_tur='acik', sag_tur='acik', sol_ayak=(-9, 16.4), sag_ayak=(9, 16.4), faz=p)[0])


def hata(k, p, i):
    d = 0.8 * (1 if i % 2 else -1)
    if k.id == 'venom':
        return figur(k, x=59.5 + d, goz='genis', agiz=1, kafa_aci=6 * sin(p), sol_el=(-20, -16), sag_el=(20, -16), sol_tur='acik', sag_tur='acik', sol_dirsek=-1, sag_dirsek=1, faz=p * 2, sol_ayak=(-8, 17), sag_ayak=(8, 17))[0]
    kopuk = max(0, sin(p / 2 * 1.0)) if k.id == 'deadpool' else 0
    f, el = figur(k, x=59.5 + d * 0.5, goz='uzgun' if kopuk < 0.3 else 'genis', kafa_dy=1.4 - 9 * kopuk, kafa_aci=-5 + 14 * kopuk * sin(p * 2), sol_el=(-15.5, -29 - 5 * kopuk), sag_el=(15.5, -29 - 5 * kopuk), sol_dirsek=-1, sag_dirsek=1,
                  on=('sol', 'sag'), sol_ayak=(-6, 17.2), sag_ayak=(6, 17.2), faz=p)
    renk, ic = ('#FFD23A', '#FFF6B0') if k.id == 'spiderman' else ('#E8404A', '#FFB0A8')
    if k.id == 'loki':
        yazi(f, 92, 34, '!', renk, 1.6, k.kontur)
        return f
    for j, a in enumerate((-66, -33, 0, 33, 66)):
        c, s = math.sin(math.radians(a)), -math.cos(math.radians(a))
        r0 = 20.5 + (i + j) % 3 * 1.4 + 8 * kopuk
        q = [(59.5 + c * (r0 + z * 2.6) - s * (1 if z % 2 else -1) * 0.8, 51 + s * (r0 + z * 2.6) + c * (1 if z % 2 else -1) * 0.8) for z in range(4)]
        for u, v in zip(q, q[1:]):
            f.cizgi(u, v, renk, kalin=2); f.cizgi(u, v, ic)
    return f


def elsalla(k, p, isaret=None, comel=0.0):
    w = 3.4 * sin(p * 2)
    f, _ = figur(k, y=78 + 7 * comel, goz='genis' if isaret else 'mutlu', kafa_aci=3 * sin(p), sag_el=(23 + w * 0.6, -21.5 - w * 0.5), sag_tur='acik', sag_dirsek=1, on=('sag',), sol_el=(-13.5, 1) if not comel else (-5, 7),
                 sol_ayak=(-5.5 - 6 * comel, 17.4 - 7 * comel), sag_ayak=(5.5 + 6 * comel, 17.4 - 7 * comel), faz=p, agiz=0.5, ruzgar=sin(p), kalk=6 * comel)
    if isaret:
        yazi(f, 24 if isaret == '?' else 28, 34 + 1.6 * sin(p), isaret, '#FFD23A', 2.0, k.kontur)
    return f


def yonet(k, p, i):
    a, b = sin(p), sin(p + 0.25)
    return figur(k, goz='kisik' if p < 0.5 else 'acik', bakis=(2 * a, -1), sol_el=(-18 - 2 * b, -17 - 7 * a), sag_el=(18 + 2 * b, -17 + 7 * a), sol_tur='acik', sag_tur='acik', sol_dirsek=-1, sag_dirsek=1, faz=p, ruzgar=2 * a, agiz=0.4)[0]


def ziplat(k, h, q, goz='mutlu', yumruk=True, **kw):
    """h: yerden yukseklik; q: 0..1 comelme."""
    h *= 0.6 if k.id == 'loki' else 1
    return figur(k, y=78 - h + 4 * q, goz=goz, sol_el=(-20, -17) if h > 2 else (-13, 0), sag_el=(20.5, -25) if h > 2 else (13, 0), sol_dirsek=-1 if h > 2 else 1, sag_dirsek=1 if h > 2 else -1,
                 sol_ayak=(-6, 17.4 - 4 * q - (4 if h > 4 else 0)), sag_ayak=(6, 17.4 - 4 * q - (1 if h > 4 else 0)), kalk=h * 0.5, **kw)[0]


def bitti(k, p, i):
    rnd = random.Random(5)
    q = p * 14
    h = 17 * max(0, math.sin(math.pi * (q - 2) / 5)) if 2 <= q <= 7 else 7 * max(0, math.sin(math.pi * (q - 8) / 3)) if 8 <= q <= 11 else 0
    c = 1 if q in (1, 7, 8) or abs(q - 1) < 0.6 or abs(q - 7.5) < 0.6 else 0
    f = ziplat(k, h, c, faz=p, agiz=0.8)
    if q >= 2:
        for j in range(34):
            a, v = rnd.uniform(-1, 1), rnd.uniform(0.6, 1.3)
            z = (q - 2) / 11
            x, y = 59.5 + a * 62 * min(1, z * 1.7), 58 - v * 60 * z + 92 * z * z
            f.desen(x, y, ['##', '##'] if (i + j) % 2 else ['###'], rnd.choice(['#FF5A5A', '#FFD23A', '#5AC8FF', '#7BE07B', '#C88CFF']), 0.5 if j % 3 else 1)
    return f


def basari(k, p, i):
    return ziplat(k, 9 * max(0, sin(p / 2)), 1 if i in (0, 7) else 0, faz=p, agiz=0.8)


def uyu(k, p, i):
    n = sin(p)
    if k.id == 'spiderman':
        t = Tuval()
        ip(t, (6, 44), (20, 76)); ip(t, (113, 44), (99, 76))
        f = figur(k, x=72, y=80 + 0.7 * n, aci=-80, goz='kapali', kafa_aci=64, kafa_dx=2, sol_el=(-4, -9), sag_el=(6, -7), sol_ayak=(-3, 17), sag_ayak=(4, 16))[0]
        t.ustune(f)
        for j in range(6):
            t.cizgi((20, 76), (99, 76), AG if j % 2 == 0 else AGG, 9 + j * 2.2 + 0.7 * n)
        for j in range(19):
            a = 24 + j * 4
            q = (a - 20) / 79
            s = 4 * q * (1 - q)
            t.cizgi((a, 76 + (9 + 0.7 * n) * s), (a + (2.5 if j % 2 else -2.5), 76 + (20 + 0.7 * n) * s), AG)
        f = t
    elif k.id == 'strange':
        f = figur(k, y=80 + 1.8 * n, goz='kapali', kafa_aci=12, kafa_dy=1.5, sol_ayak=(6, 5), sag_ayak=(-6, 6), sol_el=(3, -4), sag_el=(-3, -3), sol_dirsek=1, sag_dirsek=-1, kalk=6, pelerin_gen=17, ruzgar=n, faz=p)[0]
    else:
        f = figur(k, y=92, goz='kapali', kafa_aci=11 + n, kafa_dy=2 + 0.6 * n, sol_ayak=(-11, 3.4), sag_ayak=(11, 3.4), sol_el=(-10, 0), sag_el=(10, 0), kalk=13, pelerin_gen=17, faz=p)[0]
    for j in range(3):
        q = (p + j / 3) % 1
        yazi(f, 80 + 12 * q + 2 * sin(q), 46 - 28 * q, 'Z', '#7F98D0' if q < 0.75 else '#7F98D077', 0.5 + q * 0.9)
    return f


def bak(yon):
    dx, dy = {'r': (1, 0), 'ur': (.8, -.8), 'u': (0, -1), 'ul': (-.8, -.8), 'l': (-1, 0), 'dl': (-.8, .8), 'd': (0, 1), 'dr': (.8, .8)}[yon]
    return lambda k, p, i: figur(k, bakis=(2.8 * dx, 2.0 * dy), kafa_dx=0.8 * dx, kafa_dy=0.6 * dy, kafa_aci=3 * dx)[0]


def tutul(k, p, i):
    n = sin(p)
    return figur(k, goz='genis', aci=4 * n, sol_el=(-17, -20 + 3 * n), sag_el=(17, -20 - 3 * n), sol_dirsek=-1, sag_dirsek=1, sol_tur='acik', sag_tur='acik', sol_ayak=(-6 + 3 * n, 15), sag_ayak=(6 + 3 * n, 16.4), faz=p, ruzgar=-3 * n, kalk=4, agiz=0.9)[0]


def havada(k, p, i, yerinde=False):
    n = sin(p)
    if k.id == 'spiderman':
        f, el = figur(k, x=52, y=80 + 0.6 * n, aci=24, kafa_aci=-14, bakis=(2.4, 0), goz='genis', sag_el=(17, -31), sag_dirsek=1, on=('sag',), sol_el=(-18, -9), sol_tur='thwip', sol_ayak=(-6, 14 + n), sag_ayak=(9, 9), sag_diz=-1)
        return f
    if k.id == 'ironman':
        t = Tuval()
        aci = 6 * n if yerinde else 38
        y = 74 + 1.5 * n if yerinde else 74
        f, el = figur(k, x=59.5 if yerinde else 50, y=y, aci=aci, kafa_aci=-aci * 0.6, bakis=(0, 0) if yerinde else (2.4, 0), goz='kisik', sol_el=(-13, 3), sag_el=(13, 3), sol_tur='acik', sag_tur='acik', sol_ayak=(-3.4, 17.4), sag_ayak=(3.4, 17.4))
        g = Eksen(59.5 if yerinde else 50, y, aci)
        for u, v in ((-4.4, 19.4), (4.4, 19.4)):
            alev(t, g.dunya(u, v), -g.s, g.c, p + u)
        for h in el.values():
            alev(t, (h[0] + h[2] * 3, h[1] + h[3] * 3), h[2], h[3], p + 0.3)
        return birlestir(t, f)
    if k.id == 'venom':
        return figur(k, x=56, y=78, aci=20, kafa_aci=-12, goz='kisik', agiz=1, bakis=(2.4, 0), sag_el=(23, -22), sol_el=(-4, -24), sol_dirsek=-1, sag_dirsek=1, sag_tur='acik', sol_tur='acik', on=('sag',), sol_ayak=(-9, 13), sag_ayak=(7, 9), faz=p)[0]
    if k.id == 'deadpool':
        return figur(k, y=68, goz='mutlu' if yerinde else 'genis', sol_el=(-3, 6), sag_el=(3, 6), on=(), sol_ayak=(-6, 7), sag_ayak=(6, 7), kafa_dy=3)[0]
    aci = 0 if yerinde else 9
    f = figur(k, y=75 + 1.4 * n, aci=aci, kafa_aci=-aci * 0.5, goz='kisik', bakis=(0, 0) if yerinde else (2.2, 0), sol_el=(-17, -3), sag_el=(17, -5), sol_tur='acik', sag_tur='acik', sol_ayak=(-3, 17), sag_ayak=(4, 14), ruzgar=-4 if yerinde else -13, kalk=2 if yerinde else 7, pelerin_gen=15, faz=p)[0]
    if k.id == 'doom':
        for j in range(12):
            a = j / 12 + p
            f.px.setdefault((int((59.5 + 16 * cos(a)) * 2), int((99 + 2.5 * sin(a)) * 2)), '#6CF08A')
            f.px.setdefault((int((59.5 + 16 * cos(a)) * 2) + 1, int((99 + 2.5 * sin(a)) * 2)), '#2FBF58')
    return f


def tirman(k, p, i):
    n = sin(p)
    return figur(k, y=80, aci=3 * n, goz='kisik', bakis=(0, -2.4), sol_el=(-20, -22 - 5 * n), sag_el=(20, -22 + 5 * n), sol_dirsek=-1, sag_dirsek=1, on=('sol', 'sag'), sol_tur='acik', sag_tur='acik',
                 sol_ayak=(-11, 10 + 4 * n), sag_ayak=(11, 10 - 4 * n), faz=p, agiz=0.6)[0]


def dans(k, p, i):
    n, m = sin(p), sin(p * 2)
    return figur(k, x=59.5 + 3 * n, y=78 + 1.5 * abs(m), aci=6 * n, kafa_aci=-9 * n, goz='mutlu', sol_el=(-16, -14 - 12 * n), sag_el=(16, -14 + 12 * n), sol_dirsek=-1, sag_dirsek=1,
                 sol_ayak=(-6 - 2 * n, 17.4 - 1.5 * abs(m) - 4 * max(0, n)), sag_ayak=(6 - 2 * n, 17.4 - 1.5 * abs(m) - 4 * max(0, -n)), faz=p, ruzgar=-5 * n, kalk=2, agiz=0.8)[0]


def oykü(k, p, i):
    """Karaktere ozel uzun hikaye."""
    rnd = random.Random(i + 3)
    if k.id in ('ironman', 'doom'):
        h = 24 * math.sin(math.pi * p) ** 0.6
        f = havada(k, (p * 5) % 1, i, True)
        t = Tuval()
        t.px = {(x, y - round(h * 2) + (6 if k.id == 'ironman' else 4)): c for (x, y), c in f.px.items()}
        if k.id == 'doom' and 0.3 < p < 0.75:
            for s in (-1, 1):
                simsek(t, (59.5 + 17 * s, 48), (59.5 + rnd.uniform(35, 55) * s, 98), '#2FBF58', '#E8FFE8', rnd, 9, 4)
        return t
    if k.id == 'spiderman':
        if p < 0.15 or p > 0.88:
            return ziplat(k, 0, 1 if 0.05 < p < 0.15 or 0.88 < p < 0.94 else 0, goz='acik')
        q = (p - 0.15) / 0.73
        y = 46 + 6 * sin(q * 1.5)
        x = 59.5 + 9 * sin(q * 2)
        t = Tuval()
        ip(t, (59.5, 0), (x, y - 20))
        return birlestir(t, figur(k, x=x, y=y, aci=180 - 14 * sin(q * 2), goz='mutlu' if q > 0.5 else 'genis', sol_ayak=(-1.3, 19.5), sag_ayak=(1.3, 19.5), ayak_yon=(1, -1), sol_el=(-19, -16), sag_el=(19, -20 - 3 * sin(q * 6)), sag_tur='acik', sol_tur='thwip')[0])
    if k.id == 'strange':
        q = min(1, p / 0.2) if p < 0.2 else min(1, (1 - p) / 0.15) if p > 0.85 else 1
        t = Tuval()
        portal(t, (59.5, 62), 27 * q + 0.1, 36 * q + 0.1, p * 6, rnd)
        ic = p < 0.35 or p > 0.7
        if not (0.4 < p < 0.6):
            f = figur(k, goz='kisik', sag_el=(17, -20), sol_el=(-12, -2), sag_dirsek=1, sag_tur='acik', ruzgar=3 * sin(p * 3), faz=p * 3 % 1, kalk=2)[0]
            kes = 1 if 0.2 < p < 0.8 and ic is False else 0
            for (x, y), c in f.px.items():
                a = (x / 2 - 59.5) / 25
                if not kes or abs(p - 0.5) * 6.6 > 0.6 + (y / 2 - 26) / 180:
                    t.px[(x, y)] = c
        return t
    if k.id == 'deadpool':
        f, el = figur(k, goz='mutlu', kafa_aci=6 * sin(p * 3), sol_el=(-4, -12), sag_el=(4, -12), on=('sol', 'sag'), sol_dirsek=1, sag_dirsek=-1, y=78 + abs(sin(p * 3)))
        for j in range(5):
            q = (p * 2 + j / 5) % 1
            yazi(f, 57 + 34 * math.sin(j * 2.3) * q, 62 - 54 * q, 'K', '#FF4A6A' if j % 2 else '#FF8AA0', 0.5 + 0.7 * (1 - abs(q - 0.4)), '#5E0B2A')
        return f
    if k.id == 'loki':  # kilik degistirme
        sira = [k, KADRO['spiderman'], KADRO['ironman'], KADRO['venom'], k]
        z = p * 4.999
        a, q = sira[int(z)], z % 1
        f = figur(a, goz='mutlu' if 0 < int(z) < 4 else 'kisik', sol_el=(-15, -16), sag_el=(15, -16), sol_dirsek=-1, sag_dirsek=1, sol_tur='acik', sag_tur='acik', faz=q)[0]
        sis = max(0, 1 - q / 0.25) if int(z) else 0
        sis = max(sis, max(0, (q - 0.75) / 0.25) if int(z) < 4 else 0)
        for (x, y) in list(f.px):
            if rnd.random() < sis * 0.9:
                f.px[(x, y)] = rnd.choice(['#1F9A5C', '#46D88A', '#C8FFDC'])
        for j in range(30):
            f.koy(59.5 + rnd.uniform(-26, 26), rnd.uniform(24, 98), '#46D88A' if j % 2 else '#C8FFDC')
        return f
    q = max(0, math.sin(math.pi * p)) ** 0.7  # venom: eriyip toparlanma
    f = figur(k, goz='genis', agiz=0.9, sol_el=(-17, -8), sag_el=(17, -8), sol_tur='acik', sag_tur='acik', faz=p * 3 % 1)[0]
    t = Tuval()
    d = 1 - 0.86 * q
    for y in range(int(20 * 2), 99 * 2):
        kay = 196 - (196 - y) / d
        gen = 1 + 0.9 * q * ((y / 2 - 60) / 38 if y > 120 else 0)
        for x in range(240):
            c = f.px.get((round(119 + (x - 119) / max(0.4, gen) + q * 3 * math.sin(y * 0.35 + p * 40)), round(kay)))
            if c:
                t.px[(x, y)] = c
    return t


DURUMLAR = {
    'idle': (16, 170, True, bekle), 'walking': (12, 42, True, yuru), 'thinking': (16, 150, True, dusun), 'tool_running': (16, 80, True, guc),
    'tool_success': (8, 75, False, basari), 'tool_failure': (12, 85, True, hata), 'question': (12, 95, True, lambda k, p, i: elsalla(k, p, '?')),
    'permission': (12, 95, True, lambda k, p, i: elsalla(k, p, '!', 1.0)), 'subagent_running': (14, 95, True, yonet), 'done': (15, 85, False, bitti),
    'auth_success': (14, 90, False, lambda k, p, i: elsalla(k, p)), 'asleep': (16, 190, True, uyu),
    'react-ears': (10, 70, False, lambda k, p, i: figur(k, kafa_aci=11 * sin(p), kafa_dy=-0.8 * abs(sin(p)), goz='genis' if p < 0.6 else 'mutlu', faz=p)[0]),
    'react-happy': (12, 70, False, lambda k, p, i: ziplat(k, 8 * abs(sin(p)), 1 if i in (0, 6) else 0, faz=p, agiz=0.8)),
    'react-held': (8, 110, True, tutul), 'jump': (8, 60, True, havada), 'gag-dans': (24, 75, True, lambda k, p, i: dans(k, p * 2 % 1, i)),
    'gag-oyku': (48, 85, False, oykü), 'gag-guc': (32, 80, False, lambda k, p, i: guc(k, p * 2 % 1, i % 16)),
}
DURUMLAR.update({f'look-{y}': (1, 1000, True, bak(y)) for y in ('r', 'ur', 'u', 'ul', 'l', 'dl', 'd', 'dr')})


# ---- Alt ajan yardimcilari: yarim cozunurlukte, ayni kanvas ----

def orumcek(p, renk):
    t = Tuval(1)
    x, y = 60, 60
    for s in (-1, 1):
        for i, (dx, dy) in enumerate(((13, -11), (17, -3), (17, 7), (12, 14))):
            k = 1.6 * sin(p + (0.5 if i % 2 else 0))
            diz = (x + dx * 0.72 * s, y + dy - 5 + k)
            kapsul(t, (x + 4 * s, y + i * 2 - 3), diz, 1.0, 0.9, '#241433')
            kapsul(t, diz, (x + dx * s, y + dy + 1 + k), 0.9, 0.5, '#241433')
    daire(t, (x, y - 7), 7.6, renk, '#1A0E22')
    daire(t, (x, y + 4), 6.6, renk, '#1A0E22')
    for s in (-1, 1):
        t.cizgi((x, y - 13), (x + 5 * s, y - 5), '#6E0E2A')
        kapsul(t, (x + 3.2 * s, y + 4), (x + 3.6 * s, y + 5.4), 2.0, 1.7, BEYAZ, '#120C18')
    t.siluet('#1A0E22')
    return t


def damla(p, j):
    t = Tuval(1)
    y = 88 - 5 * abs(sin(p))
    b = 1 + 0.12 * sin(p * 2)
    t.parca(alan(t, Eksen(60, y), 24, lambda u, v: ton(K_SIYAH, -0.5 * u / 15 - 0.8 * v / 13) if (u / (15 / b)) ** 2 + (v / (13 * b)) ** 2 < 1 and y + v < 99 else None), '#05040C')
    for s in (-1, 1):
        poli(t, Eksen(60, y - 1), [(2 * s, 1), (5 * s, -5), (11 * s, -8), (10 * s, -1), (6 * s, 2)], BEYAZ)
    for i in range(6):
        t.cizgi((53 + i * 2.6, y + 5), (54 + i * 2.6, y + 7), '#FFF8E8')
    t.siluet('#05040C')
    return t


def boyali(k, **renk):
    k = type(k)() if not isinstance(k, Deadpool) else k
    for a, b in renk.items():
        setattr(k, a, b)
    return k


def yardimcilar(k):
    PEMBE = ['#6E1450', '#A8246E', '#E0508E', '#F884B0', '#FFC0D8']
    MIG = ['#4A3A10', '#7A6420', '#B89A34', '#DEC45C', '#FFF0A0']
    if k.id == 'spiderman':
        return [lambda p, r=r: orumcek(p, r) for r in (K_AL, K_MAVI, K_SIYAH)]
    if k.id == 'venom':
        return [lambda p, j=j: damla(p + j / 3, j) for j in range(3)]
    if k.id == 'ironman':
        z = DemirAdam()
        z.yuz = K_METAL
        z.ust_kol = z.alt_kol = z.baldir = z.kaval = z.el = z.ayak = z.omuzluk = K_METAL
        liste = [(Vizyon(), 'uc'), (z, 'uc'), (DemirAdam(), 'uc')]
    elif k.id == 'doom':
        liste = [(Doom(), 'uc')] * 3
    elif k.id == 'strange':
        liste = [(Strange(), 'portal')] * 3
    elif k.id == 'deadpool':
        liste = [(Deadpool(PEMBE), 'dans'), (Deadpool(K_GRI, K_SIYAH), 'dans'), (Deadpool(MIG, K_MAVI), 'dans')]
    else:
        liste = [(Loki(), 'hayal')] * 3

    def yap(a, tur, p):
        if tur == 'uc':
            t = Tuval(1)
            f, el = figur(a, y=76 + 2 * sin(p), goz='kisik', sol_el=(-15, 0), sag_el=(15, -2), sol_ayak=(-3.6, 17), sag_ayak=(3.6, 16), ruzgar=2 * sin(p), kalk=2, faz=p, s=1)
            if isinstance(a, DemirAdam):
                for u in (-4, 4):
                    alev(t, (59.5 + u, 95 + 2 * sin(p)), 0, 1, p + u)
            if isinstance(a, Doom):
                cizgi_l(f, Eksen(59.5, 48 + 2 * sin(p)), (0, -17), (0, -23), '#5E677E'); daire(f, (59.5, 25 + 2 * sin(p)), 1.6, '#4BE36A')
            return birlestir(t, f)
        if tur == 'portal':
            t = Tuval(1)
            portal(t, (59.5, 62), 27, 38, p, random.Random(int(p * 100)))
            return birlestir(t, figur(a, goz='acik', sag_el=(15, -20), sag_dirsek=1, sag_tur='acik', faz=p, s=1)[0])
        f = figur(a, x=59.5 + 2 * sin(p), aci=4 * sin(p), goz='mutlu', sol_el=(-15, -12 - 8 * sin(p)), sag_el=(15, -12 + 8 * sin(p)), sol_dirsek=-1, sag_dirsek=1, faz=p, s=1)[0]
        if tur == 'hayal':
            for (x, y), c in f.px.items():
                r, g, b, _ = rgba(c)
                f.px[(x, y)] = '#%02X%02X%02X%02X' % (int(r * .55), min(255, int(g * .7 + 70)), int(b * .7 + 30), 0x90 if (y + int(p * 12)) % 4 == 0 else 0xD8)
        return f
    return [lambda p, a=a, tur=tur: yap(a, tur, p) for a, tur in liste]


# ---- Ekran efektleri ----

def efekt(k, i, n):
    q = min(1, (i + 1) / 6)
    t, m, rnd = Tuval(), (60, 55), random.Random(11)
    if k.id == 'spiderman':
        kol = 14
        uc = [(j / kol + rnd.uniform(-.018, .018), rnd.uniform(40, 54)) for j in range(kol)]
        nok = lambda j, r: (m[0] + min(r, uc[j % kol][1] * q) * cos(uc[j % kol][0]), m[1] + min(r, uc[j % kol][1] * q) * sin(uc[j % kol][0]) * 0.96)
        for j in range(kol):
            ip(t, m, nok(j, 99))
            for h in range(1, 8):
                r = h * h * 0.55 + h * 3
                if r < 46 * q:
                    a, b = nok(j, r), nok(j + 1, r)
                    o = ((a[0] + b[0]) / 2 * 0.9 + m[0] * 0.1, (a[1] + b[1]) / 2 * 0.9 + m[1] * 0.1)
                    ip(t, a, o); ip(t, o, b)
        daire(t, m, 2.4 * q, AG)
    elif k.id == 'ironman':
        for j in range(18):
            a, r = j / 18 + rnd.uniform(-.02, .02), rnd.uniform(24, 50) * q
            simsek(t, m, (m[0] + r * cos(a), m[1] + r * sin(a)), '#2BA8E8', '#E8FDFF', rnd, 5, 2.4)
        for r, c in ((30, '#2BA8E8'), (22, '#9DF1FF')):
            cember(t, m, r * q, c, 0.7)
        for r, c in ((13, '#2BA8E8'), (10, '#9DF1FF'), (6, '#FFFFFF')):
            daire(t, m, r * (1 if q < 1 else 0.7 + 0.1 * (i % 2)), c)
    elif k.id == 'doom':
        r = 44 * q
        cember(t, m, r, '#2FBF58', 0.8); cember(t, m, r * 0.86, '#6CF08A', 0.4); cember(t, m, r * 0.4, '#6CF08A', 0.5)
        for j in range(2):
            c = [(m[0] + r * 0.86 * cos(z / 3 + j / 6 + i / 60), m[1] + r * 0.86 * sin(z / 3 + j / 6 + i / 60)) for z in range(3)]
            for z in range(3):
                t.cizgi(c[z], c[(z + 1) % 3], '#2FBF58', kalin=2)
        z = random.Random(i)
        for j in range(5):
            a = z.random()
            simsek(t, m, (m[0] + r * 1.1 * cos(a), m[1] + r * 1.1 * sin(a)), '#1F9A44', '#F0FFF0', z, 8, 4)
    elif k.id == 'strange':
        portal(t, m, 42 * q, 44 * q, i / 12, random.Random(i), '#120A2ACC')
        if q == 1:
            mandala(t, m, 26, i / 12)
    elif k.id == 'deadpool':
        for r, c in ((52, '#5E0B2A'), (49, '#EA4038'), (40, '#FFD23A'), (33, '#FFF6B0')):
            p = [(m[0] + r * q * (1 if j % 2 else 0.66) * cos(j / 24), m[1] + r * q * (0.86 if j % 2 else 0.58) * sin(j / 24)) for j in range(24)]
            poli(t, Eksen(0, 0), p, c)
        if q > 0.6:
            for ch, x in (('B', 27), ('A', 41), ('M', 55), ('!', 74)):
                yazi(t, x + (3 if ch == '!' else 0), 47, ch, '#CF2430', 2.8, '#2E0614')
    elif k.id == 'loki':
        z = random.Random(i // 2)
        for j in range(240):
            a, r = rnd.random(), abs(rnd.gauss(0.62, 0.2)) * 50 * q
            a += i / 40 * (1 if j % 2 else 0.6)
            daire(t, (m[0] + r * cos(a), m[1] + r * sin(a)), rnd.uniform(0.2, 1.3), z.choice(['#1F9A5C', '#46D88A', '#C8FFDC']))
        f = Tuval()
        KADRO['loki'].kafa(f, Eksen(60, 62), 'kisik', (0, 0), {})
        for (x, y), c in f.px.items():
            r, g, b, _ = rgba(c)
            if q > 0.5:
                t.px[(x, y)] = '#%02X%02X%02XC8' % (int(r * .5), min(255, int(g * .7 + 70)), int(b * .6 + 30))
    else:
        kol = 22
        uc = [rnd.uniform(24, 50) if j % 2 else rnd.uniform(17, 24) for j in range(kol)]
        p = [(m[0] + uc[j] * q * cos(j / kol), m[1] + uc[j] * q * sin(j / kol) * 0.8) for j in range(kol)]
        poli(t, Eksen(0, 0), p, K_SIYAH, '#05040C')
        for j in range(1, kol, 2):
            daire(t, p[j], 3 * q, K_SIYAH, '#05040C')
        poli(t, Eksen(0, 0), p, K_SIYAH)
        for j in range(7):
            x = m[0] - 24 + j * 8
            boy = rnd.uniform(8, 22) * min(1, i / (n - 1) * 1.3)
            kapsul(t, (x, m[1] + 10), (x, m[1] + 14 + boy), 1.6, 2.2, K_SIYAH, '#05040C'); kapsul(t, (x, m[1] + 8), (x, m[1] + 13 + boy), 1.6, 1.6, K_SIYAH)
        for s in (-1, 1):
            poli(t, Eksen(*m), [(3 * s, 1), (8 * s, -8), (19 * s, -13), (17 * s, -3), (11 * s, 3)], BEYAZ)
        t.siluet('#05040C')
    return t


BILGI = {
    'spiderman': dict(hareket='sallanma', yardimci='sarkan', iz='#F4F8FF', el=[0.68, 0.72], tirmanir=True, sembol='🕷', oykuAdi='Baş aşağı selam', gucAdi='Ağ atma', etiketYardimci='Örümcek',
        replik=dict(done=['Mahallenin dostu görevde!', 'İş tamam!', 'Ağ gibi ördüm!'], question=['Bir sorum var!'], permission=['İznin lazım!'], tool_failure=['Örümcek hissim uyarmıştı…', 'Tüh, ağ koptu!'],
                    auth_success=['Selam komşu!'], subagent_running=['Örümcekler iş başında!'], thinking=['Baş aşağı daha iyi düşünürüm'], tiklama=['Hey!', 'Thwip!', 'Selam komşu!'], tutma=['Hop! Ağım nerede?', 'Vuhuu!'], efekt=['Thwip!'])),
    'ironman': dict(hareket='ucus', yardimci='ucan', iz='#9DF1FF', el=[0.8, 0.55], tirmanir=False, sembol='🦾', oykuAdi='Yerinde uçuş', gucAdi='Repulsor', etiketYardimci='Vision ve zırhlar',
        replik=dict(done=['J.A.R.V.I.S.: Görev tamam efendim', 'Kusursuz. Her zamanki gibi.'], question=['J.A.R.V.I.S.: Bir soru var efendim'], permission=['J.A.R.V.I.S.: Onayınız gerekiyor'], tool_failure=['J.A.R.V.I.S.: Sistem hatası efendim', 'Bunu bilerek yaptım.'],
                    auth_success=['J.A.R.V.I.S.: Hoş geldiniz efendim'], subagent_running=['Vision, zırhlar: göreve!'], thinking=['J.A.R.V.I.S.: Analiz ediliyor…'], tiklama=['Zırha dokunma!', 'Dahi. Milyarder.', 'J.A.R.V.I.S.: Dinliyorum efendim'], tutma=['İticiler devrede!', 'Hey, boya yeni!'], efekt=['Repulsor!'])),
    'doom': dict(hareket='suzulme', yardimci='ucan', iz='#6CF08A', el=[0.75, 0.5], tirmanir=False, sembol='👑', oykuAdi='Fırtına çağırma', gucAdi='Yeşil büyü', etiketYardimci="Doombot'lar",
        replik=dict(done=['Doom başardı. Elbette.', 'Bundan şüphen mi vardı?'], question=['Doom sana soruyor!'], permission=["Doom izin istemez… ama ver."], tool_failure=['RICHARDS!', "Bu bir Doombot'un hatası!"],
                    auth_success=["Doom'un huzurundasın"], subagent_running=["Doombot'lar, ileri!"], thinking=['Doom düşünüyor. Sus.'], tiklama=["Doom'a dokunulmaz!", 'Diz çök!'], tutma=['BU NE CÜRET!', 'İndir Doom\'u!'], efekt=['Gücümü gör!'])),
    'strange': dict(hareket='portal', yardimci='ucan', iz='#FFB040', el=[0.75, 0.5], tirmanir=False, sembol='🌀', oykuAdi='Portaldan geçiş', gucAdi='Büyü kalkanı', etiketYardimci='Portal kopyaları',
        replik=dict(done=['14 milyon ihtimalden biri: başardık'], question=['Bir sorum var. Zaman kısıtlı.'], permission=['Bu kapıyı açmam için izin ver'], tool_failure=['Zamanı geri saralım…'], auth_success=["Sanctum'a hoş geldin"],
                    subagent_running=['Kopyalarım hallediyor'], thinking=['Olasılıklara bakıyorum…'], tiklama=['Doktor Strange. Doktor.', 'Pelerine dikkat!'], tutma=['Pelerin, yardım et!'], efekt=['Portal açılıyor!'])),
    'deadpool': dict(hareket='takla', yardimci='yerde', iz='#EA4038', el=[0.75, 0.5], tirmanir=False, sembol='⚔️', oykuAdi='Kalpler', gucAdi='Katana', etiketYardimci='Varyantlar',
        replik=dict(done=['Bitti! Alkış? Yok mu?', 'Maksimum efor!'], question=['Pışt, ekranın önündeki! Soru var!'], permission=['İzin ver, yoksa şarkı söylerim'], tool_failure=['Kafam koptu, sorun yok, uzar', 'Senarist hatası!'],
                    auth_success=['Özledin mi beni?'], subagent_running=['Varyantlar, toplanın!'], thinking=['Düşünüyor gibi yapıyorum'], tiklama=['Gıdıklanıyorum!', 'Bir daha, bir daha!', 'Bu imleç biraz sivri'], tutma=['Kahraman inişi geliyor!', 'Uçuyorum anne!'], efekt=['BAM!'])),
    'loki': dict(hareket='isinlanma', yardimci='yerde', iz='#46D88A', el=[0.75, 0.5], tirmanir=False, sembol='🐍', oykuAdi='Kılık değiştirme', gucAdi='İllüzyon', etiketYardimci='İllüzyon kopyaları',
        replik=dict(done=['Şanlı bir amaç, tamamlandı', 'Hepsi planımdı'], question=['Sana bir teklifim var…'], permission=['İznini istiyorum. Şimdilik.'], tool_failure=['Bu da planın parçasıydı!'], auth_success=['Asgard selam verir'],
                    subagent_running=['Hangisi gerçek benim?'], thinking=['Bir oyun kuruyorum…'], tiklama=['O benim kopyamdı!', 'Küstah ölümlü!'], tutma=['Ben bir tanrıyım!'], efekt=['İllüzyon!'])),
    'venom': dict(hareket='sicrama', yardimci='yerde', iz='#22253F', el=[0.75, 0.5], tirmanir=True, sembol='🖤', oykuAdi='Eriyip toparlanma', gucAdi='Dokunaçlar', etiketYardimci='Simbiyot damlaları',
        replik=dict(done=['BİZ başardık!', 'Şimdi çikolata!'], question=['BİZ bir şey soracağız'], permission=['İzin ver. BİZ açız.'], tool_failure=['GRRAAAH!', 'Bu hatayı yiyelim!'], auth_success=['BİZ Venom\'uz'],
                    subagent_running=['Parçalarımız çalışıyor'], thinking=['Eddie, sus. Düşünüyoruz.'], tiklama=['Çikolata var mı?', 'BİZİ gıdıklama!'], tutma=['BIRAK BİZİ!'], efekt=['BİZ geldik!'])),
}


def kaydet(im, yol):
    """2x buyutur; renk sayisi az oldugu icin paletli PNG kayipsizdir (yari saydam varsa RGBA)."""
    im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    im.save(yol, optimize=False, compress_level=9)


def modul(kid):
    """Karaktere ozel sahne dosyasi (s_<id>.py) varsa: durumlar, efektler, sozler."""
    try:
        return __import__('s_' + kid)
    except ModuleNotFoundError as h:
        if h.name != 's_' + kid:
            raise
        return None


def uret(kid):
    k = KADRO[kid]
    m = modul(k.id)
    ozel = m.durumlar(k) if m else {}
    hedef, gecici = KOK / 'kareler' / kid, KOK / 'kareler' / (kid + '.yeni')
    if gecici.exists():
        shutil.rmtree(gecici)
    durum = {}

    def yaz(ad, n, ms, dongu, cizim):
        d = gecici / ad
        d.mkdir(parents=True)
        dosya = []
        for i in range(n):
            t = cizim(i)
            kaydet(t.resim(3 - t.s), d / f'{i:02d}.png')
            dosya.append(f'{i:02d}.png')
        durum[ad] = dict(frames=dosya, durationsMs=[ms] * n, loop=dongu)
    tum = dict(DURUMLAR)
    tum.update(ozel)
    for ad, (n, ms, dongu, f) in tum.items():
        if f is None:
            continue
        yaz(ad, n, ms, dongu, lambda i: f(k, i / n if dongu or n < 2 else i / (n - 1), i))
    if BILGI[k.id]['tirmanir'] and 'tirman' not in ozel:
        yaz('tirman', 8, 80, True, lambda i: tirman(k, i / 8, i))
    y = m.yardimcilar(k) if m and hasattr(m, 'yardimcilar') else yardimcilar(k)
    for j, f in enumerate(y):
        yaz(f'yardimci-{j + 1}', 10, 110, True, lambda i: f(i / 10))
    if 'efekt' not in ozel:
        yaz('efekt', 12, 70, kid in ('strange', 'doom', 'loki'), lambda i: efekt(k, i, 12))
    if kid in ('strange', 'doom', 'loki'):  # buyume bir kez, sonra donen kisim
        durum['efekt']['loop'] = False
    b = dict(BILGI[k.id], id=kid, ad=k.ad, yardimciSayisi=len(y), basUstu=round((H - k.bas_ustu + 1) / H, 3))
    if m:
        b.update(m.bilgi(k, durum))
    if getattr(k, 'kayit', kid) != k.id or k.id == 'spiderman':
        b.update(kostumu=k.id, kostumAdi=k.kostum_adi)
    (gecici / 'manifest.json').write_text(json.dumps(dict(canvas=dict(width=W * 2, height=H * 2), smooth=True, facing='right', karakter=b, states=durum), ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    if hedef.exists():
        shutil.rmtree(hedef)
    gecici.rename(hedef)
    return kid, sum(len(d['frames']) for d in durum.values())


def sayfa(kid, yol):
    kok = KOK / 'kareler' / kid
    m = json.loads((kok / 'manifest.json').read_text())['states']
    adlar = [a for a in m if not a.startswith('look-') or a in ('look-ur', 'look-l')]
    s = Image.new('RGBA', (7 * 240, -(-len(adlar) // 7) * 236), (226, 231, 232, 255))
    kal = ImageDraw.Draw(s)
    for i, a in enumerate(adlar):
        f = m[a]['frames']
        secim = {'walking': 2, 'tool_running': 9, 'done': 5, 'efekt': 11, 'gag-oyku': 22, 'gag-guc': 6}.get(a, len(f) // 3)
        im = Image.open(kok / a / f[secim]).convert('RGBA').resize((240, 220), Image.NEAREST)
        x, y = i % 7 * 240, i // 7 * 236
        if (i % 7 + i // 7) % 2:
            kal.rectangle((x, y, x + 239, y + 235), fill=(208, 216, 224, 255))
        s.alpha_composite(im, (x, y))
        kal.text((x + 5, y + 221), a, fill=(30, 34, 40, 255))
    s.save(yol)


if __name__ == '__main__':
    secilen = sys.argv[1:] or list(KADRO)
    (KOK / 'onizleme').mkdir(exist_ok=True)
    with Pool() as havuz:
        for kid, n in havuz.imap_unordered(uret, secilen):
            sayfa(kid, KOK / 'onizleme' / f'{kid}.png')
            print(f'{kid}: {n} kare')
