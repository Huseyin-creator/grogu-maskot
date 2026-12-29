"""Iron Man: ozel sahneler, ekran efektleri ve sozler (uret.py okur)."""
from uret import *
from efektkit import kivilcim, hayalet, kaydir, BUZ
from efektkit import ustune as ust

ALEV = ('#2B7FD8', '#7FE0FF', '#FFFFFF')
ATES = ['#7A1E08', '#D8400C', '#FF8A20', '#FFD060', '#FFF6C8']
HOLO = '#8FEFFF'


def poz(k, **kw):
    return figur(k, **kw)


def itici(t, k, g, p, el=None):
    """Ayak ve el iticileri."""
    for u, v in ((-4.0, 21.6), (4.0, 21.6)):
        alev(t, g.dunya(u, v), -g.s, g.c, p + u, ALEV)
    for h in (el or {}).values():
        alev(t, (h[0] + h[2] * 2.4, h[1] + h[3] * 2.4), h[2], h[3], p + 0.3, ALEV)


def ucus(k, p, i, aci=0, x=59.5, y=72, **kw):
    t = Tuval()
    g0 = Eksen(x, y, aci)
    L = sum(k.bacak) / 17.6
    g = Eksen(*g0.dunya(0, -(L - 1) * 16.9), aci)
    kw.setdefault('goz', 'kisik')
    f, el = poz(k, x=x, y=y, aci=aci, sol_el=kw.pop('sol_el', (-13, 4)), sag_el=kw.pop('sag_el', (13, 4)), sol_tur='acik', sag_tur='acik',
                sol_ayak=(-3.4, 17.4), sag_ayak=(3.4, 17.4), **kw)
    itici(t, k, g, p, el if kw.get('el_itici', True) else None)
    return ust(t, f), el


def holo_panel(f, x0, y0, w, h, i, p):
    for y in range(int(y0), int(y0 + h)):
        if (y + i) % 3:
            f.cizgi((x0, y), (x0 + w, y), '#2B9FD844')
    for a, b in (((x0, y0), (x0 + w, y0)), ((x0 + w, y0), (x0 + w, y0 + h)), ((x0 + w, y0 + h), (x0, y0 + h)), ((x0, y0 + h), (x0, y0))):
        f.cizgi(a, b, HOLO)


def dusun(k, p, i):
    """Hologram ekranlari: grafik, donen zirh semasi."""
    n = sin(p)
    f, el = poz(k, goz='kisik', bakis=(2, -1.2), kafa_aci=4, sag_el=(16, -18 + n), sag_tur='acik', on=('sag',), sol_el=(4, -6), sol_dirsek=-1, avuc=False)
    holo_panel(f, 82, 30, 30, 22, i, p)
    for j in range(6):
        f.cizgi((85 + j * 4.4, 49), (85 + j * 4.4, 47 - 12 * abs(sin(p + j * 0.13))), '#C8FAFF', kalin=3)
    holo_panel(f, 6, 26, 22, 28, i, p)
    cx = 17
    for j in range(5):  # donen zirh semasi
        a = p + j / 5
        f.koy(cx + 6 * cos(a), 40 + 2 * sin(a) + (j - 2) * 2.4, '#C8FAFF')
    cember(f, (cx, 34), 3, HOLO, 0.3)
    f.cizgi((cx, 37), (cx, 48), HOLO)
    f.cizgi((cx - 4, 41), (cx + 4, 41), HOLO)
    return f


def guc(k, p, i):
    """Repulsor dolar ve atilir."""
    rnd = random.Random(i)
    f, el = poz(k, x=50, goz='kisik', bakis=(2.4, 0), aci=-3, sag_el=(26, -13), sag_tur='acik', on=('sag',), sol_el=(16, -11), sol_tur='acik', sol_ayak=(-8, 17), sag_ayak=(6, 17))
    m = (el['sag'][0] + 3.5, el['sag'][1])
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


def atis(k, q, i=0):
    """Avucu one uzatir, sol eliyle bilegini tutar; repulsor q=0.55'te atesler."""
    z = min(1, q / 0.5)
    f, el = poz(k, x=52, goz='kisik', bakis=(2.4, 0), aci=-2 * z, sag_el=(10 + 16 * z, -10 - 3 * z), sag_tur='acik', on=('sag', 'sol'), sol_el=(8 + 12 * z, -9 - 2 * z),
                sol_dirsek=1, sol_ayak=(-8, 17), sag_ayak=(6, 17))
    h = el['sag']
    m = (h[0] + h[2] * 3, h[1] + h[3] * 3)
    if q < 0.6:
        r = 1 + 3.4 * z
        daire(f, m, r, '#2BA8E8'); daire(f, m, r * 0.7, '#9DF1FF'); daire(f, m, r * 0.4, '#FFFFFF')
    elif q < 0.8:
        daire(f, m, 5, '#FFFFFF')
    return f, el


def hata(k, p, i):
    """Zirhtan kivilcim ve duman; kaskin onunde kirmizi uyari."""
    rnd = random.Random(i)
    d = 0.6 * (1 if i % 2 else -1)
    f, el = poz(k, x=59.5 + d, goz='uzgun' if i % 4 else 'kapali', kafa_aci=-4, aci=3, sol_el=(-12, -16), sag_el=(14, 2), on=('sol',), sol_dirsek=-1, sol_ayak=(-7, 17), sag_ayak=(7, 17))
    for j in range(3):
        q = (p + j / 3) % 1
        daire(f, (66 + 5 * j + 3 * q, 52 - 22 * q), 2 + 3 * q, '#6E6E78' if q < 0.6 else '#9A9AA4AA')
    if i % 2:
        kivilcim(f, (52, 60), 9, rnd, 8, ATES)
    # HUD uyari ucgeni
    x, y = 90, 26 + sin(p)
    poli(f, Eksen(0, 0), [(x, y), (x + 9, y + 15), (x - 9, y + 15)], '#FF3040' if i % 4 < 2 else '#B81E2A')
    poli(f, Eksen(0, 0), [(x, y + 3), (x + 6.4, y + 13.4), (x - 6.4, y + 13.4)], '#2A060C')
    yazi(f, x - 1, y + 5, '!', '#FF5060', 1.0)
    return f


def bitti(k, p, i):
    """Havalanir, selam verir; arkasinda minik fuzeler havai fisek gibi patlar."""
    rnd = random.Random(i)
    h = 16 * math.sin(math.pi * min(1, p * 1.4)) ** 0.6
    t, el = ucus(k, p * 4 % 1, i, y=78 - h, goz='mutlu', sag_el=(10, -24), sol_el=(-13, 4), el_itici=False)
    if p > 0.25:
        for j in range(5):
            r = random.Random(j)
            m = (20 + j * 20 + r.uniform(-5, 5), 18 + r.uniform(0, 16))
            z = (p - 0.25 - j * 0.08)
            if 0 < z < 0.5:
                kivilcim(t, m, 4 + 20 * z, random.Random(j * 3 + i), 14, ['#5A1A08', '#E8404A', '#FFD23A', '#5AC8FF', '#FFFFFF'])
    return t


def uyu(k, p, i):
    """Oturur, zirh guc tasarrufunda: gozler soner, reaktor yavasca nabiz atar."""
    n = sin(p)
    f = poz(k, y=92, goz='kapali', kafa_aci=11 + n, kafa_dy=2 + 0.6 * n, sol_ayak=(-11, 3.4), sag_ayak=(11, 3.4), sol_el=(-10, 0), sag_el=(10, 0), avuc=False)[0]
    for j in range(3):
        q = (p + j / 3) % 1
        yazi(f, 80 + 12 * q + 2 * sin(q), 50 - 26 * q, 'Z', '#7FD8FF' if q < 0.75 else '#7FD8FF77', 0.5 + q * 0.9)
    return f


def soru(k, p, i, ch):
    """Avucundan holografik soru/unlem yansitir."""
    n = sin(p)
    f, el = poz(k, goz='genis' if ch == '!' else 'acik', bakis=(1.4, -1.4), sag_el=(18, -14), sag_tur='acik', on=('sag',), sol_el=(-13.5, 1))
    h = el['sag']
    for j in range(5):
        f.cizgi((h[0], h[1] - 2), (h[0] - 8 + j * 4, h[1] - 18), '#8FEFFF55')
    holo_panel(f, h[0] - 9, h[1] - 32 + n, 18, 16, i, p)
    yazi(f, h[0] - 3 + (1 if ch == '!' else 0), h[1] - 29 + n, ch, '#C8FAFF', 1.6)
    return f


def lejyon(k, p, i):
    """Eli havada, Demir Lejyon'u cagirir; yukarida HUD isaretleri."""
    n = sin(p)
    f, el = poz(k, goz='kisik', bakis=(0, -2), sag_el=(14, -30), sag_tur='acik', sag_dirsek=1, on=('sag',), sol_el=(-14, 2))
    for j in range(3):
        a = (p + j / 3) % 1
        x, y = 30 + j * 30, 20 + 4 * sin(a)
        cember(f, (x, y), 3 + 1.5 * a, HOLO, 0.3)
        f.koy(x, y, '#FFFFFF')
    return f


def giyin(k, p, i):
    """Nanoteknoloji zirh reaktorden yayilir; en son kask kapanir."""
    q = min(1, p * 1.3)
    f = poz(k, goz='acik', maske=1.0 - max(0, (q - 0.8) / 0.2), sol_el=(-14, 1), sag_el=(14, 1))[0]
    alt = poz(KADRO['ironman'], goz='acik', maske=1.0, sol_el=(-14, 1), sag_el=(14, 1))[0]
    hayalet(alt, (40, 44, 60), 0.75, 0xFF)
    t = Tuval()
    mx, my = 59.5, 66
    for (x, y), c in alt.px.items():
        t.px[(x, y)] = c
    r = 60 * q
    for (x, y), c in f.px.items():
        if math.hypot(x / 2 - mx, (y / 2 - my) * 0.8) < r:
            t.px[(x, y)] = c
    cember(t, (mx, my), r, '#9DF1FF', 0.4, 1.25)
    return t


def maske_gag(k, p, i):
    """Yuz plakasi kalkar: Tony goz kirpar, sirittir, plaka iner."""
    q = p / 0.2 if p < 0.2 else 1 if p < 0.8 else (1 - p) / 0.2
    return poz(k, goz='mutlu' if 0.4 < p < 0.7 else 'acik', maske=min(1, q), kafa_aci=5 * sin(p * 2), sag_el=(14, -4), sol_el=(-13.5, 1), avuc=False)[0]


def unibeam(k, p, i):
    """Gogus reaktorunden kalin isin."""
    z = min(1, p / 0.35)
    f, el = poz(k, x=46, goz='kisik', aci=-4 * z, sol_el=(-18, 6), sag_el=(-4, 6), sol_ayak=(-9, 17), sag_ayak=(6, 17), avuc=False)
    L = sum(k.bacak) / 17.6
    g0 = Eksen(46, 78, -4 * z)
    g = Eksen(*g0.dunya(0, -(L - 1) * 16.9), -4 * z)
    m = g.dunya(0, -9.0 * k.govde_boy)
    if p < 0.35:
        for r, c in ((2 + 4 * z, '#2BA8E8'), (1.4 + 3 * z, '#9DF1FF'), (0.8 + 2 * z, '#FFFFFF')):
            daire(f, m, r, c)
    elif p < 0.85:
        kal = 6 + (i % 2)
        for r, c in ((kal, '#2BA8E8'), (kal * 0.66, '#9DF1FF'), (kal * 0.34, '#FFFFFF')):
            kapsul(f, m, (125, m[1] - 4), r, r, c)
        daire(f, m, kal + 2, '#9DF1FF'); daire(f, m, kal, '#FFFFFF')
    return f


def fuze(k, p, i):
    """Omuzlardan minik fuzeler cikar ve yukari dogru kivrilarak gider."""
    f, el = poz(k, goz='kisik', bakis=(0, -2), kafa_aci=-4, sol_el=(-14, 2), sag_el=(14, 2), avuc=False)
    for j in range(6):
        q = p * 1.6 - j * 0.1
        if 0 < q < 1:
            s = -1 if j % 2 else 1
            x0, y0 = 59.5 + s * 9, 56
            x, y = x0 + s * (10 + j * 3) * q, y0 - 56 * q + 14 * q * q
            a = math.atan2(-56 + 28 * q, s * (10 + j * 3))
            kapsul(f, (x - 2.2 * math.cos(a), y - 2.2 * math.sin(a)), (x + 2.2 * math.cos(a), y + 2.2 * math.sin(a)), 0.9, 0.9, '#D8DCE6', k.kontur)
            for z in range(1, 6):
                daire(f, (x - z * 2.2 * math.cos(a), y - z * 2.2 * math.sin(a)), 0.5 + z * 0.3, '#C8CCD4' if z % 2 else '#9AA0AC')
    return f


def tamir(k, p, i):
    """Eldivenini hologram anahtarla tamir eder, kivilcimlar."""
    rnd = random.Random(i)
    f, el = poz(k, goz='kisik', bakis=(-1, 1.6), kafa_aci=8, sol_el=(-4, -10), on=('sol', 'sag'), sag_el=(4, -9 + 2 * sin(p * 4)), sag_tur='acik', avuc=False, maske=0.0)
    m = el['sol']
    if i % 3 != 2:
        kivilcim(f, (m[0], m[1] - 1), 7, rnd, 8, ATES)
    holo_panel(f, 82, 34, 24, 16, i, p)
    f.cizgi((86, 46), (86 + 16 * (p * 2 % 1), 46), '#C8FAFF', kalin=2)
    return f


def havada(k, p, i, yerinde=False):
    aci = 6 * sin(p) if yerinde else 38
    return ucus(k, p, i, aci=aci, x=59.5 if yerinde else 50, y=74 + (1.5 * sin(p) if yerinde else 0), kafa_aci=-aci * 0.6, bakis=(0, 0) if yerinde else (2.4, 0))[0]


def oyku(k, p, i):
    h = 24 * math.sin(math.pi * p) ** 0.6
    f = havada(k, (p * 5) % 1, i, True)
    return kaydir(f, 0, -h + 3)


# ---- Efektler ----
M = (60, 55)


def e_patlama(i, n, rampa=ATES, r=44, duman=True):
    t, rnd = Tuval(), random.Random(i * 5)
    q = (i + 1) / n
    if q < 0.5:
        z = q / 0.5
        for j, c in enumerate(rampa[1:]):
            daire(t, M, r * z * (1 - j * 0.2), c)
    else:
        z = (q - 0.5) / 0.5
        for j in range(18):
            a = j / 18 + rnd.uniform(-0.02, 0.02)
            d = r * (0.6 + 0.5 * z)
            daire(t, (M[0] + d * cos(a), M[1] + d * sin(a)), 5 * (1 - z) + 1, rampa[2 if j % 2 else 3])
        if duman:
            for j in range(8):
                a = j / 8
                daire(t, (M[0] + 18 * z * cos(a), M[1] + 18 * z * sin(a) - 10 * z), 8 * (1 - z * 0.5), '#6E6E78AA' if j % 2 else '#9A9AA488')
    return t


def e_repulsor(i, n):
    t, rnd = Tuval(), random.Random(11)
    q = min(1, (i + 1) / 6)
    for j in range(16):
        a, r = j / 16 + rnd.uniform(-.02, .02), rnd.uniform(24, 46) * q
        simsek(t, M, (M[0] + r * cos(a), M[1] + r * sin(a)), '#2BA8E8', '#E8FDFF', rnd, 5, 2.4)
    for r, c in ((30, '#2BA8E8'), (22, '#9DF1FF')):
        cember(t, M, r * q, c, 0.7)
    for r, c in ((13, '#2BA8E8'), (10, '#9DF1FF'), (6, '#FFFFFF')):
        daire(t, M, r * (1 if q < 1 else 0.7 + 0.1 * (i % 2)) * (1 - 0.6 * max(0, (i - n * 0.6) / (n * 0.4))), c)
    return t


def m_fuze(i, n):
    """Saga bakan fuze, arkasinda alev."""
    t = Tuval()
    kapsul(t, (34, 55), (82, 55), 6, 6, ['#5A5E70', '#8A90A2', '#B4BAC8', '#DDE2EA', '#FFFFFF'], '#16080C')
    poli(t, Eksen(0, 0), [(82, 49), (96, 55), (82, 61)], ['#7E1020', '#B81E2A', '#DE3A38', '#FF7A62', '#FF7A62'], '#16080C')
    for s in (-1, 1):
        poli(t, Eksen(0, 0), [(36, 55 + 5 * s), (30, 55 + 13 * s), (44, 55 + 5 * s)], '#B81E2A', '#16080C')
    boy = 16 + 6 * (i % 2)
    for r, c, l in ((6, '#FF8A20', 1), (4, '#FFD060', 0.7), (2, '#FFFFFF', 0.4)):
        kapsul(t, (30, 55), (30 - boy * l, 55), r, 0.6, c)
    return t


def e_kesik(i, n):
    """Lazer kesigi: kirmizi-beyaz parlak cizgi ve kivilcim."""
    t, rnd = Tuval(), random.Random(i)
    q = min(1, (i + 1) / 5)
    a, b = (M[0] - 40 * q, M[1] + 10 * q), (M[0] + 40 * q, M[1] - 10 * q)
    for k_, c in ((3, '#B81E2A'), (2, '#FF5060'), (1, '#FFFFFF')):
        t.cizgi(a, b, c, kalin=k_ * 2 if i < n - 3 else k_)
    kivilcim(t, b, 14, rnd, 10, ATES)
    return t


def e_salvo(i, n):
    """Birkac kucuk patlama ust uste."""
    t = Tuval()
    for j in range(4):
        r = random.Random(j)
        m = (M[0] + r.uniform(-30, 30), M[1] + r.uniform(-24, 24))
        z = i - j * 2
        if 0 <= z < n - 4:
            q = (z + 1) / (n - 4)
            for jj, c in enumerate(ATES[1:]):
                daire(t, m, 16 * min(1, q * 2) * (1 - jj * 0.2) * (1 - max(0, q - 0.6)), c)
    return t


def durumlar(k):
    return {
        'thinking': (16, 150, True, dusun),
        'tool_running': (16, 80, True, guc),
        'tool_failure': (12, 85, True, hata),
        'done': (18, 85, False, bitti),
        'asleep': (16, 190, True, uyu),
        'question': (12, 95, True, lambda k, p, i: soru(k, p, i, '?')),
        'permission': (12, 95, True, lambda k, p, i: soru(k, p, i, '!')),
        'subagent_running': (12, 100, True, lejyon),
        'auth_success': (16, 85, False, giyin),
        'jump': (8, 60, True, havada),
        'gag-oyku': (48, 85, False, oyku),
        'gag-guc': (32, 80, False, lambda k, p, i: guc(k, p * 2 % 1, i % 16)),
        'gag-maske': (36, 90, False, maske_gag),
        'gag-unibeam': (28, 75, False, unibeam),
        'gag-fuze': (28, 70, False, fuze),
        'gag-tamir': (30, 90, False, tamir),
        'atis': (8, 55, False, lambda k, p, i: atis(k, p, i)[0]),
        'efekt': (12, 70, False, lambda k, p, i: e_repulsor(i, 12)),
        'efekt-2': (12, 70, False, lambda k, p, i: e_patlama(i, 12)),
        'mermi-2': (4, 50, True, lambda k, p, i: m_fuze(i, 4)),
        'efekt-3': (12, 70, False, lambda k, p, i: e_patlama(i, 12, ['#15407A', '#2B7FD8', '#7FE0FF', '#CFF6FF', '#FFFFFF'], 48, False)),
        'efekt-4': (10, 70, False, lambda k, p, i: e_kesik(i, 10)),
        'efekt-5': (14, 65, False, lambda k, p, i: e_salvo(i, 14)),
    }


def yardimcilar(k):
    """Vision ve Demir Lejyon zirhlari, iticilerle havada."""
    z = DemirAdam()
    z.yuz = z.KIR = K_METAL
    z.ust_kol = z.alt_kol = z.baldir = z.kaval = z.el = z.ayak = z.omuzluk = K_METAL
    z.ALT = K_METAL
    w = DemirAdam()  # War Machine renkleri
    w.yuz = w.KIR = K_GRI
    w.ust_kol = w.alt_kol = w.baldir = w.kaval = w.el = w.ayak = w.omuzluk = K_GRI
    w.ALT = K_METAL
    liste = [Vizyon(), z, w]

    def yap(a, p):
        t = Tuval(1)
        L = sum(a.bacak) / 17.6
        f, el = figur(a, y=74 + 2 * sin(p), goz='kisik', sol_el=(-15, 0), sag_el=(15, -2), sol_ayak=(-3.6, 17), sag_ayak=(3.6, 16), ruzgar=2 * sin(p), kalk=2, faz=p, s=1, avuc=False)
        if isinstance(a, DemirAdam):
            g = Eksen(59.5, 74 + 2 * sin(p) - (L - 1) * 16.9)
            for u in (-4, 4):
                alev(t, g.dunya(u, 21.4), 0, 1, p + u, ALEV)
        return ust(t, f)
    return [lambda p, a=a: yap(a, p) for a in liste]


def bilgi(k, durum):
    el = atis(k, 1.0)[1]['sag']
    elk = [round(el[0] / W, 3), round(el[1] / H, 3)]
    at = dict(poz='atis', birakma=0.3, el=elk)
    L = sum(k.bacak) / 17.6
    gogus = [0.5, round((78 - (L - 1) * 16.9 - 9 * k.govde_boy) / H, 3)]
    return dict(
        etiketYardimci='Vision ve zırhlar',
        etiketler={'gag-maske': 'Yüz plakası', 'gag-unibeam': 'Göğüs ışını', 'gag-fuze': 'Omuz füzeleri', 'gag-tamir': 'Zırh tamiri', 'gag-oyku': 'Yerinde uçuş',
                   'gag-guc': 'Repulsor', 'gag-dans': 'Dans ediyor'},
        efektler=[
            dict(ad='efekt', iz=dict(renk='#2BA8E8', ic='#FFFFFF', kalin=6, parilti=True, kalis=0.35), hiz=3200, boy=1.6, replik=['Repulsor!', 'Ateş!', 'Tam isabet'], **at),
            dict(ad='efekt-2', mermi='mermi-2', mermiBoy=0.32, yonlu=True, iz=dict(renk='#A0A6B4', kalin=2.5, tur='dalga', kalis=0.9), hiz=1100, yay=1.2, boy=1.6,
                 replik=['Füze gitti!', 'J.A.R.V.I.S., kilitle', 'Hedefe kilitlendi'], **at),
            dict(ad='efekt-3', iz=dict(renk='#2B7FD8', ic='#FFFFFF', kalin=12, parilti=True, kalis=0.5), hiz=3600, boy=1.9, poz='gag-unibeam', birakma=0.95, el=gogus,
                 replik=['Göğüs ışını!', 'Unibeam!', 'Tüm güç reaktöre']),
            dict(ad='efekt-4', iz=dict(renk='#FF3040', ic='#FFFFFF', kalin=2, parilti=True, kalis=0.4), hiz=4000, boy=1.4, replik=['Lazer kesici', 'Kes!', 'Hassas iş'], **at),
            dict(ad='efekt-5', mermi='mermi-2', mermiBoy=0.25, yonlu=True, hedef='yukari', hiz=900, yay=2.0, boy=1.6, poz='gag-fuze', birakma=0.5, el=[0.56, 0.48],
                 replik=['Mikro füzeler!', 'Havai fişek zamanı', 'Hepsi birden!']),
        ],
        replik=dict(
            done=['J.A.R.V.I.S.: Görev tamam efendim', 'Kusursuz. Her zamanki gibi.', 'Bir dahi daha iyisini yapamazdı. Ben yaptım.', 'Bitti. Sıradaki?',
                  'J.A.R.V.I.S.: Tüm sistemler yeşil', 'Bunu bir kahve molasında yaptım', 'Tasarım: Stark. Sonuç: mükemmel'],
            question=['J.A.R.V.I.S.: Bir soru var efendim', 'Hızlı bir soru, sonra uçuyorum', 'Karar senin, patron', 'J.A.R.V.I.S.: Talimat bekleniyor', 'İki seçenek var. Seç.'],
            permission=['J.A.R.V.I.S.: Onayınız gerekiyor', 'Protokol: izin lazım', 'Bu düğmeye basayım mı?', 'J.A.R.V.I.S.: Yetki gerekli efendim', 'Onay ver, gerisi bende'],
            tool_failure=['J.A.R.V.I.S.: Sistem hatası efendim', 'Bunu bilerek yaptım.', 'Prototip. Prototipler patlar.', 'J.A.R.V.I.S.: Güç %12', 'Mark 2 bundan iyiydi…',
                          'Not: bunu düzelt, Tony'],
            auth_success=['J.A.R.V.I.S.: Hoş geldiniz efendim', 'Zırh hazır', 'Stark burada', 'Sistemler çevrimiçi', 'Ben Iron Man.'],
            subagent_running=['Vision, zırhlar: göreve!', 'Demir Lejyon, kalkış', 'Herkes pozisyona', 'Yardım yolda', 'Takım iş başında'],
            thinking=['J.A.R.V.I.S.: Analiz ediliyor…', 'Hesaplıyorum…', 'Biraz bilim yapalım', 'Hologramları açın', 'Simülasyon çalışıyor'],
            tiklama=['Zırha dokunma!', 'Dahi. Milyarder.', 'J.A.R.V.I.S.: Dinliyorum efendim', 'İmza mı istiyorsun?', 'Parmak izi bıraktın', 'Boya yeni!'],
            tutma=['İticiler devrede!', 'Hey, boya yeni!', 'Uçabilirim, biliyorsun', 'J.A.R.V.I.S.: İrtifa artıyor', 'Bırak, kendim uçarım'],
            efekt=['Repulsor!'],
            bosta=['J.A.R.V.I.S., müzik aç', 'Yeni zırh tasarlasam mı?', 'Peppers bugün ne yapıyor?', 'Cheeseburger zamanı', 'Bu arka plan biraz sıkıcı',
                   'J.A.R.V.I.S.: Batarya %100', 'Atölyeye dönsem iyi olur', 'Kimse beni yenemez. Teknik olarak.'],
            **{'gag-maske': ['Merhaba!', 'Yüzüm de güzel'], 'gag-unibeam': ['Göğüs ışını!'], 'gag-fuze': ['Havai fişek!', 'Füzeler gitti'], 'gag-tamir': ['Küçük bir ayar…', 'Tamir modunda'],
               'gag-oyku': ['Kalkış!', 'Uçuş testi'], 'gag-guc': ['Repulsor!'], 'gag-dans': ['Zırhlı dans!']},
        ),
    )
