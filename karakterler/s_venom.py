"""Venom: ozel sahneler, ekran efektleri ve sozler (uret.py okur)."""
from uret import *
from efektkit import hayalet, kaydir
from efektkit import ustune as ust

S = KADRO['venom'].S
KONT = '#020205'
DIL = ['#6E0E3A', '#A81C4C', '#DE3C5C', '#F2687A', '#FFA0A0']


def dokunac(t, a, b, r0, faz, dalga=3.0, n=10, kivrim=0.0, kontur=True):
    """Kokten uca incelen, dalgalanan simbiyot kolu. kivrim: ucta kivrilma."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    nok = []
    for j in range(n + 1):
        q = j / n
        o = dalga * math.sin(q * 3.2 + faz * 6.283) * q + kivrim * q * q * 6
        nok.append((a[0] + dx * q + nx * o, a[1] + dy * q + ny * o))
    for gecis in ((KONT, 0.6), (None, 0)):
        for j, (p, q) in enumerate(zip(nok, nok[1:])):
            r1, r2 = r0 * (1 - j / n * 0.85), r0 * (1 - (j + 1) / n * 0.85)
            kapsul(t, p, q, r1 + gecis[1], r2 + gecis[1], gecis[0] or S)
    return nok[-1]


def poz(k, **kw):
    return figur(k, **kw)


def bekle(k, p, i):
    """Kambur nefes alis; ara sira dilini cikarir."""
    n = 0.5 - 0.5 * cos(p)
    dil = 9 <= i <= 12
    return poz(k, y=79, goz='kisik' if i in (5, 6) else 'acik', kafa_dy=1.6 + 0.8 * n, kafa_dx=0.6, kafa_aci=2 * sin(p), aci=2, agiz=0.8 if dil else 0.28 + 0.1 * n,
               dil=0.6 + 0.4 * sin((i - 9) / 4) if dil else 0, sol_el=(-16 - 0.5 * n, 5 + 0.5 * n), sag_el=(16 + 0.5 * n, 5 + 0.5 * n), sol_ayak=(-6.5, 17), sag_ayak=(6.5, 17),
               faz=p)[0]


def dusun(k, p, i):
    """Comelip pencesini cenesine dayar; sirtindan bir dokunac kafasina vurur."""
    n = sin(p)
    t = Tuval()
    f, el = poz(k, y=86, goz='kisik', bakis=(1.4, -1.6), kafa_aci=6, kafa_dy=2, agiz=0.15, sag_el=(4, -16), on=('sag',), sol_el=(-12, 3), sol_ayak=(-10, 10), sag_ayak=(9, 10),
                sol_diz=1, sag_diz=-1)
    uc = dokunac(t, (66, 62), (84 + 2 * n, 30 + 3 * n), 2.4, p, 4)
    if i % 8 < 2:
        cember(t, (uc[0], uc[1]), 2.6, '#9FB4E0', 0.3)
    return ust(t, f)


def guc(k, p, i):
    """Sirttan dort dokunac uzanir, havada isler."""
    n = sin(p)
    t = Tuval()
    for j, (bx, by) in enumerate(((-36, -24), (-40, -2), (36, -28), (41, -4))):
        a = (59.5 + (-7 if bx < 0 else 7), 64)
        b = (59.5 + bx + 4 * sin(p + j * 0.3), 64 + by + 5 * cos(p + j * 0.21))
        dokunac(t, a, b, 2.6, p + j * 0.25, 3.5)
    f = poz(k, goz='kisik', agiz=0.6 + 0.3 * n, y=79, kafa_dy=1.5, sol_el=(-20, -4 + n), sag_el=(20, -4 - n), sol_tur='acik', sag_tur='acik', sol_ayak=(-9, 16.4),
            sag_ayak=(9, 16.4), faz=p)[0]
    return ust(t, f)


def hata(k, p, i):
    """Basini geri atip kukrer; ses dalgalari."""
    d = 0.8 * (1 if i % 2 else -1)
    f = poz(k, x=59.5 + d, goz='genis', agiz=1.0, dil=1.0, kafa_aci=-10 + 5 * sin(p), kafa_dy=-1, sol_el=(-23, -14), sag_el=(23, -14), sol_tur='acik', sag_tur='acik',
            sol_dirsek=-1, sag_dirsek=1, faz=p * 2, sol_ayak=(-9, 17), sag_ayak=(9, 17))[0]
    for j in range(3):
        r = 22 + ((p * 3 + j / 3) % 1) * 30
        for a in range(-60, 61, 6):
            x, y = 59.5 + r * math.sin(math.radians(a)), 40 - r * 0.6 * math.cos(math.radians(a))
            f.koy(x, y, '#C8D6EE' if (a // 6 + j) % 2 else '#6E82B8')
    return f


def bitti(k, p, i):
    """Cift pazu gosterisi, sonra goguse vurur; mutlu gozler."""
    q = p * 3 % 1
    vur = p > 0.55
    if not vur:
        f = poz(k, goz='mutlu', agiz=0.7, dil=0.7, kafa_aci=4 * sin(p * 3), sol_el=(-21, -24), sag_el=(21, -24), sol_dirsek=-1, sag_dirsek=1, sol_ayak=(-9, 17), sag_ayak=(9, 17), faz=p)[0]
    else:
        z = abs(sin(p * 4))
        f = poz(k, goz='mutlu', agiz=0.9, kafa_aci=-6, sol_el=(-4 - 4 * z, -9), sag_el=(4 + 4 * z, -9), on=('sol', 'sag'), sol_dirsek=1, sag_dirsek=-1, sol_ayak=(-9, 17),
                sag_ayak=(9, 17), faz=p)[0]
        for a in (-30, 0, 30):
            x = 59.5 + 26 * math.sin(math.radians(a)) * (1 + z * 0.3)
            f.cizgi((x, 52), (x + math.sin(math.radians(a)) * 5, 49), '#C8D6EE')
    return f


def uyu(k, p, i):
    """Eriyip su birikintisi olur; ustunde kapali gozler, nefesle kabarir."""
    n = sin(p)
    t = Tuval()
    b = 1 + 0.06 * n
    e = Eksen(60, 94)
    t.parca(alan(t, e, 40, lambda u, v: ton(S, -0.45 * u / 30 - 0.9 * v / 8 + 0.1) if (u / 30) ** 2 + (v / (7 * b)) ** 2 < 1 and v < 4 else None), KONT)
    t.parca(alan(t, Eksen(60, 89 - 2 * n), 14, lambda u, v: ton(S, -0.5 * u / 12 - 0.8 * v / 9) if (u / 12) ** 2 + (v / (9 * b)) ** 2 < 1 else None), KONT)
    for s in (-1, 1):
        poli(t, Eksen(60, 87 - 2 * n), [(1.6 * s, 0), (5 * s, -1.4), (9 * s, -4.2), (7 * s, -0.6), (3 * s, 0.8)], '#E8EEF8')
    for j in range(4):
        x = 34 + j * 18
        t.koy(x, 96 + (j % 2), S[4])
    t.siluet(KONT)
    for j in range(3):
        q = (p + j / 3) % 1
        yazi(t, 76 + 12 * q + 2 * sin(q), 74 - 26 * q, 'Z', '#8FA4D8' if q < 0.75 else '#8FA4D877', 0.5 + q * 0.9)
    return t


def isaret(k, p, i, ch):
    """Sirttan cikan dokunac kafasinin ustunde soru/unlem cizer."""
    n = sin(p)
    t = Tuval()
    if ch == '?':
        yol = [(66, 62), (72, 40), (80, 20), (90, 16), (96, 22), (92, 30), (86, 34), (86, 40)]
    else:
        yol = [(66, 62), (76, 44), (86, 30), (86, 14), (86, 34)]
    for j, (a, b) in enumerate(zip(yol, yol[1:])):
        r1, r2 = 2.8 - j * 0.22, 2.8 - (j + 1) * 0.22
        kapsul(t, (a[0] + n * 0.6, a[1]), (b[0] + n * 0.6, b[1]), r1 + 0.6, r2 + 0.6, KONT)
    for j, (a, b) in enumerate(zip(yol, yol[1:])):
        r1, r2 = 2.8 - j * 0.22, 2.8 - (j + 1) * 0.22
        kapsul(t, (a[0] + n * 0.6, a[1]), (b[0] + n * 0.6, b[1]), r1, r2, S)
    daire(t, (86 + n * 0.6, 46), 2.2, S, KONT); daire(t, (86 + n * 0.6, 46), 1.6, S)
    f = poz(k, goz='genis' if ch == '!' else 'acik', agiz=0.4, bakis=(1.6, -2), kafa_aci=4, sag_el=(18, -18) if ch == '!' else (16, 5), sag_tur='acik',
            sol_el=(-16, 5), faz=p)[0]
    return ust(t, f)


def yonet(k, p, i):
    """Govdeden damlalar kopar, yere duser ve zipla­r (alt ajanlar)."""
    n = sin(p)
    f = poz(k, goz='kisik', agiz=0.5, sol_el=(-22, -10 - 4 * n), sag_el=(22, -10 + 4 * n), sol_tur='acik', sag_tur='acik', sol_dirsek=-1, sag_dirsek=1, faz=p)[0]
    for j in range(4):
        q = (p + j / 4) % 1
        x = 59.5 + (-30 + j * 20)
        y = 60 + 36 * q * q
        r = 2 + 0.8 * (j % 2)
        daire(f, (x, min(y, 96)), r * (1.3 if y >= 96 else 1), S, KONT)
    return f


def gelis(k, p, i):
    """Yerdeki birikintiden yukselerek olusur."""
    q = min(1, p * 1.25)
    f = poz(k, goz='acik' if q > 0.7 else 'kisik', agiz=0.6 * q, sol_el=(-16, 5), sag_el=(16, 5), faz=p)[0]
    t = Tuval()
    kes = 98 - 72 * q
    for (x, y), c in f.px.items():
        if y / 2 > kes:
            t.px[(x, y)] = c
    e = Eksen(60, 96)
    gen = 28 * (1 - q * 0.6)
    t.parca(alan(t, e, 34, lambda u, v: ton(S, -0.9 * v / 6) if (u / gen) ** 2 + (v / 4) ** 2 < 1 and v < 2 else None), KONT)
    return t


def cikolata(k, p, i):
    """Cikolatayi dille kapip yer; mutlu."""
    isirik = min(4, int(p * 7))
    f, el = poz(k, goz='mutlu' if p > 0.5 else 'acik', agiz=0.9 if i % 3 == 0 else 0.4, dil=0.5, bakis=(-1, 1.5), sol_el=(-6, -16), sag_el=(16, 5), on=('sol',),
                kafa_aci=-4, faz=p)
    h = el['sol']
    if isirik < 4:
        boy = 7 - isirik * 1.6
        poli(f, Eksen(h[0], h[1] - 3), [(-2.2, -boy), (2.2, -boy), (2.2, 3), (-2.2, 3)], ['#2E1712', '#4E2A1A', '#744424', '#9A6434', '#C48E52'], KONT)
        poli(f, Eksen(h[0], h[1] - 3), [(-2.4, 0), (2.4, 0), (2.4, 3.4), (-2.4, 3.4)], ['#5E0B2A', '#96142C', '#CF2430', '#EA4038', '#FF7A58'], KONT)
    if p > 0.6:
        yazi(f, 84, 30 - 8 * (p - 0.6), 'K', '#FF5A7A', 1.0, KONT)
    return f


def dil_gag(k, p, i):
    """Dilini upuzun cikarip havayi yalar."""
    q = math.sin(math.pi * p)
    return poz(k, goz='kisik' if q > 0.3 else 'acik', agiz=1.0, dil=0.6 + 1.6 * q, kafa_aci=-6 * q, bakis=(2, -1), sol_el=(-18, 2), sag_el=(18, 2), faz=p * 3 % 1)[0]


def kukreme(k, p, i):
    """Buyuk kukreme: ileri egilir, agiz sonuna kadar acik, sok dalgalari."""
    q = min(1, p * 3)
    f = poz(k, aci=8 * q, goz='genis', agiz=0.4 + 0.6 * q, dil=1.2 * q, kafa_aci=-6 * q, kafa_dx=2 * q, sol_el=(-22, -2), sag_el=(22, -2), sol_tur='acik', sag_tur='acik',
            sol_dirsek=-1, sag_dirsek=1, sol_ayak=(-10, 17), sag_ayak=(10, 17), faz=p * 4 % 1)[0]
    if q == 1:
        for j in range(3):
            r = 10 + ((p * 4 + j / 3) % 1) * 40
            cember(f, (68, 48), r, '#C8D6EE' if j % 2 else '#8FA4D8', 0.4, 0.7)
    return f


def sekil(k, p, i):
    """Sag kolu kocaman bir baltaya donusur, savurur, geri doner."""
    q = math.sin(math.pi * min(1, p * 1.1)) ** 0.6
    sav = 0.35 < p < 0.75
    aci = -60 + 140 * (p - 0.35) / 0.4 if sav else -60
    ra = math.radians(aci)
    f, el = poz(k, goz='kisik', agiz=0.6, bakis=(2, 0), sag_el=(12 + 10 * math.cos(ra), -10 + 10 * math.sin(ra)), on=('sag',), sol_el=(-17, 3), sol_ayak=(-8, 17), sag_ayak=(7, 17), faz=p)
    h = el['sag']
    u = (math.cos(ra), math.sin(ra))
    nok = lambda d, z=0: (h[0] + u[0] * d - u[1] * z, h[1] + u[1] * d + u[0] * z)
    boy = 30 * q
    if boy > 1:
        BIC = ['#0C0B16', '#262C48', '#46557E', '#8FA4D8', '#E8EEF8']
        kapsul(f, nok(0), nok(boy), 2.6, 1.8, S, KONT)
        poli(f, Eksen(0, 0), [nok(boy * 0.45, 1), nok(boy * 0.5, -15 * q), nok(boy * 1.1, -16 * q), nok(boy * 1.02, 1)], BIC, KONT)
        f.cizgi(nok(boy * 0.52, -15 * q), nok(boy * 1.09, -15.6 * q), '#E8EEF8', kalin=2)
        kapsul(f, nok(0), nok(boy), 2.6, 1.8, S)
    if sav:
        for j in range(14):
            z = ra - j * 0.07
            f.koy(h[0] + (boy + 6) * math.cos(z), h[1] + (boy + 6) * math.sin(z), '#C8D6EE')
    return f


def tirman(k, p, i):
    n = sin(p)
    return figur(k, y=80, aci=3 * n, goz='kisik', agiz=0.5, bakis=(0, -2.4), sol_el=(-20, -22 - 5 * n), sag_el=(20, -22 + 5 * n), sol_dirsek=-1, sag_dirsek=1, on=('sol', 'sag'),
                 sol_tur='acik', sag_tur='acik', sol_ayak=(-11, 10 + 4 * n), sag_ayak=(11, 10 - 4 * n), faz=p)[0]


def atis(k, q, i=0):
    """Sag kolu geri ceker, savurur: simbiyot topu/dokunac elden cikar."""
    geri = q < 0.45
    z = q / 0.45 if geri else min(1, (q - 0.45) / 0.2)
    sag = (6 - 10 * z, -16 - 4 * z) if geri else (-4 + 30 * z, -20 + 8 * z)
    f, el = poz(k, goz='kisik', agiz=0.7, bakis=(2.4, 0), aci=-4 * z if geri else 6 * z, sag_el=sag, sag_tur='acik', on=('sag',), sol_el=(-16, 2), sol_tur='acik',
                sol_ayak=(-8, 17), sag_ayak=(8, 17))
    h = el['sag']
    if q < 0.62:
        daire(f, (h[0] + h[2] * 3, h[1] + h[3] * 3), 2.6 + 2 * q, S, KONT)
    return f, el


def havada(k, p, i, yerinde=False):
    return figur(k, x=56, y=78, aci=20, kafa_aci=-12, goz='kisik', agiz=1, dil=0.7, bakis=(2.4, 0), sag_el=(23, -22), sol_el=(-4, -24), sol_dirsek=-1, sag_dirsek=1, sag_tur='acik',
                 sol_tur='acik', on=('sag',), sol_ayak=(-9, 13), sag_ayak=(7, 9), faz=p)[0]


# ---- Efektler ----
M = (60, 55)


def e_kapma(i, n):
    """Dokunac ucu hedefi kavrar: kenarlardan kivrilan kollar, ortada siyah leke."""
    t = Tuval()
    q = min(1, (i + 1) / (n * 0.5))
    rnd = random.Random(2)
    for j in range(7):
        a = j / 7 + rnd.uniform(-0.03, 0.03)
        b = (M[0] + 34 * q * cos(a), M[1] + 30 * q * sin(a))
        dokunac(t, M, b, 3.2, i / n + j / 7, 4, kivrim=1.2 * (1 if j % 2 else -1))
    t.parca(alan(t, Eksen(*M), 16, lambda u, v: ton(S, -0.5 * u / 12 - 0.8 * v / 10) if u * u + v * v < (12 * q) ** 2 else None), KONT)
    return t


def m_top(i, n):
    """Simbiyot topu: gozlu siyah damla, ucarken titrer."""
    t = Tuval()
    b = 1 + 0.1 * sin(i / n)
    t.parca(alan(t, Eksen(*M), 30, lambda u, v: ton(S, -0.5 * u / 22 - 0.8 * v / 20) if (u / (22 * b)) ** 2 + (v / (20 / b)) ** 2 < 1 else None), KONT)
    for s in (-1, 1):
        poli(t, Eksen(M[0], M[1] - 2), [(2 * s, 2), (6 * s, -6), (15 * s, -11), (13 * s, -1), (7 * s, 3)], '#FFFFFF')
    for j in range(7):
        x = M[0] - 10 + j * 3.4
        poli(t, Eksen(0, 0), [(x - 1.2, M[1] + 6), (x + 1.2, M[1] + 6), (x, M[1] + 10)], '#FFF8EC')
    t.siluet(KONT)
    return t


def e_leke(i, n):
    """Top carpar: siyah leke sacilir, ortada gozler ve disler belirir."""
    t = Tuval()
    q = min(1, (i + 1) / 5)
    rnd = random.Random(9)
    kol = 20
    uc = [rnd.uniform(26, 46) if j % 2 else rnd.uniform(16, 24) for j in range(kol)]
    p = [(M[0] + uc[j] * q * cos(j / kol), M[1] + uc[j] * q * sin(j / kol) * 0.85) for j in range(kol)]
    poli(t, Eksen(0, 0), p, S, KONT)
    for j in range(1, kol, 2):
        daire(t, p[j], 3.4 * q, S, KONT)
    poli(t, Eksen(0, 0), p, S)
    for j in range(1, kol, 2):
        daire(t, p[j], 3.4 * q, S)
    if i >= 4:
        for s in (-1, 1):
            poli(t, Eksen(*M), [(3 * s, 1), (8 * s, -8), (19 * s, -13), (17 * s, -3), (11 * s, 3)], '#FFFFFF')
        for j in range(8):
            x = M[0] - 14 + j * 4
            poli(t, Eksen(0, 0), [(x - 1.6, M[1] + 8), (x + 1.6, M[1] + 8), (x, M[1] + 13 + (j % 2) * 2)], '#FFF8EC')
    t.siluet(KONT)
    return t


def e_ag(i, n):
    """Siyah simbiyot agi: hedefte yapiskan ag."""
    t = Tuval()
    q = min(1, (i + 1) / 5)
    rnd = random.Random(4)
    kol = 12
    uc = [(j / kol + rnd.uniform(-.02, .02), rnd.uniform(30, 44)) for j in range(kol)]
    nok = lambda j, r: (M[0] + min(r, uc[j % kol][1] * q) * cos(uc[j % kol][0]), M[1] + min(r, uc[j % kol][1] * q) * sin(uc[j % kol][0]))
    for j in range(kol):
        t.cizgi(M, nok(j, 99), S[3], kalin=2)
        for h in range(1, 6):
            r = h * 7
            if r < 40 * q:
                t.cizgi(nok(j, r), nok(j + 1, r), S[2], sarkma=1.2, kalin=2)
    daire(t, M, 5 * q, S, KONT)
    return t


def e_diken(i, n):
    """Yerden firlayan simbiyot dikenleri."""
    t = Tuval()
    q = min(1, (i + 1) / 4)
    rnd = random.Random(6)
    for j in range(9):
        x = M[0] - 36 + j * 9 + rnd.uniform(-2, 2)
        boy = rnd.uniform(18, 44) * q * (1 - 0.6 * max(0, (i - n * 0.6) / (n * 0.4)))
        poli(t, Eksen(0, 0), [(x - 3.4, 98), (x + 3.4, 98), (x + rnd.uniform(-2, 2), 98 - boy)], S, KONT)
    t.parca(alan(t, Eksen(M[0], 98), 44, lambda u, v: S[2] if (u / 42) ** 2 + (v / 3) ** 2 < 1 else None), KONT)
    return t


def e_yuz(i, n):
    """Dev Venom yuzu: 'BIZ' gibi belirir."""
    t = Tuval()
    q = min(1, (i + 1) / 5)
    f = Tuval()
    KADRO['venom'].kafa(f, Eksen(60, 50), 'genis', (0, 0), {'agiz': 0.9 if i % 2 else 0.75, 'dil': 1.0, 'faz': i / n})
    for (x, y), c in f.px.items():
        X, Y = 120 + (x - 120) * 2.4 * q, 100 + (y - 100) * 2.4 * q
        for dx in range(3):
            for dy in range(3):
                t.px[(int(X) + dx, int(Y) + dy)] = c
    return t


def durumlar(k):
    return {
        'idle': (16, 170, True, bekle),
        'thinking': (16, 150, True, dusun),
        'tool_running': (16, 80, True, guc),
        'tool_failure': (12, 85, True, hata),
        'done': (18, 85, False, bitti),
        'asleep': (16, 190, True, uyu),
        'question': (12, 95, True, lambda k, p, i: isaret(k, p, i, '?')),
        'permission': (12, 95, True, lambda k, p, i: isaret(k, p, i, '!')),
        'subagent_running': (16, 90, True, yonet),
        'auth_success': (14, 90, False, gelis),
        'jump': (8, 60, True, havada),
        'tirman': (8, 80, True, tirman),
        'gag-guc': (32, 80, False, lambda k, p, i: guc(k, p * 2 % 1, i % 16)),
        'gag-cikolata': (36, 90, False, cikolata),
        'gag-dil': (24, 80, False, dil_gag),
        'gag-kukreme': (28, 75, False, kukreme),
        'gag-sekil': (30, 75, False, sekil),
        'atis': (9, 55, False, lambda k, p, i: atis(k, p, i)[0]),
        'efekt': (12, 70, False, lambda k, p, i: e_yuz(i, 12)),
        'efekt-1': (12, 70, False, lambda k, p, i: e_kapma(i, 12)),
        'efekt-2': (12, 70, False, lambda k, p, i: e_leke(i, 12)),
        'mermi-2': (6, 70, True, lambda k, p, i: m_top(i, 6)),
        'efekt-3': (10, 70, False, lambda k, p, i: e_ag(i, 10)),
        'efekt-4': (12, 70, False, lambda k, p, i: e_diken(i, 12)),
    }


def yardimcilar(k):
    def damla2(p, j):
        t = Tuval(1)
        y = 88 - 6 * abs(sin(p + j / 3))
        b = 1 + 0.14 * sin(p * 2 + j)
        t.parca(alan(t, Eksen(60, y), 24, lambda u, v: ton(S, -0.5 * u / 15 - 0.8 * v / 13) if (u / (15 / b)) ** 2 + (v / (13 * b)) ** 2 < 1 and y + v < 99 else None), KONT)
        for s in (-1, 1):
            poli(t, Eksen(60, y - 2), [(2 * s, 1), (5 * s, -5), (12 * s, -9), (10 * s, -1), (6 * s, 2)], '#FFFFFF')
        for i in range(6):
            poli(t, Eksen(0, 0), [(52 + i * 3.2, y + 4), (54.4 + i * 3.2, y + 4), (53.2 + i * 3.2, y + 7.5)], '#FFF8EC')
        if j == 1:  # dilli
            kapsul(t, (60, y + 6), (63, y + 12 + 2 * sin(p)), 1.6, 1.0, DIL)
        if j == 2:  # minik dokunaclar
            for s in (-1, 1):
                kapsul(t, (60 + 12 * s, y), (60 + 18 * s, y - 8 + 3 * sin(p + s)), 1.6, 0.6, S, KONT)
        t.siluet(KONT)
        return t
    return [lambda p, j=j: damla2(p, j) for j in range(3)]


def bilgi(k, durum):
    el = atis(k, 1.0)[1]['sag']
    elk = [round(el[0] / W, 3), round(el[1] / H, 3)]
    at = dict(poz='atis', birakma=0.33, el=elk)
    return dict(
        etiketYardimci='Simbiyot damlaları',
        etiketler={'gag-cikolata': 'Çikolata', 'gag-dil': 'Dil şov', 'gag-kukreme': 'Kükreme', 'gag-sekil': 'Kol balta olur', 'gag-oyku': 'Eriyip toparlanma',
                   'gag-guc': 'Dokunaçlar', 'gag-dans': 'Dans ediyor'},
        efektler=[
            dict(ad='efekt-1', iz=dict(renk='#0C0B16', ic='#46557E', kalin=7, tur='dalga', kalis=0.7), hiz=1400, boy=1.6, replik=['Yakala!', 'Gel buraya!', 'Uzanalım…'], **at),
            dict(ad='efekt-2', mermi='mermi-2', mermiBoy=0.42, hiz=950, yay=0.9, boy=1.6, replik=['Al sana!', 'Simbiyot topu!', 'Paylaşalım!'], **at),
            dict(ad='efekt-3', iz=dict(renk='#262C48', ic='#8FA4D8', kalin=2.2, kalis=1.2), hiz=2200, boy=1.4, replik=['Ağ bizde de var', 'Yapıştı!', 'Siyah ağ!'], **at),
            dict(ad='efekt-4', iz=dict(renk='#0C0B16', kalin=4, tur='zikzak', kalis=0.3), hiz=1700, boy=1.6, replik=['Dikenler!', 'Yerden geliyoruz!'], **at),
            dict(ad='efekt', hedef='uzak', boy=1.8, poz='tool_running', birakma=0.2, el=elk, replik=['BİZ geldik!', 'Merhaba, yemek!', 'Bizi gördün mü?']),
        ],
        replik=dict(
            done=['BİZ başardık!', 'Şimdi çikolata!', 'Kafa yemeye gerek kalmadı', 'İş bitti. Acıktık.', 'Güzel. Çok güzel.', 'Bunu da yuttuk', 'Hey Eddie, gördün mü?'],
            question=['BİZ bir şey soracağız', 'Söyle. Hemen.', 'Bunu bilmiyoruz. Sen söyle.', 'Soru var. Cevap ver ki yemeyelim', 'Hangisi? Seç!'],
            permission=['İzin ver. BİZ açız.', 'Onay lazım. Kibarca soruyoruz.', 'İzin ver, kimseyi ısırmayacağız', 'Evet de. Lütfen.', 'Bekliyoruz… sabırsızız'],
            tool_failure=['GRRAAAH!', 'Bu hatayı yiyelim!', 'Kötü. Çok kötü.', 'Biri bunu bozdu. Kim?', 'Sinirlendik!', 'Hata mı? Isıralım mı?'],
            auth_success=["BİZ Venom'uz", 'Döndük!', 'Açız. Ve buradayız.', 'Merhaba, küçük insan', 'Simbiyot hazır'],
            subagent_running=['Parçalarımız çalışıyor', 'Küçükler iş başında', 'Her damla bir yardımcı', 'Bölündük, güçlendik', 'Damlalar, koşun!'],
            thinking=['Eddie, sus. Düşünüyoruz.', 'Hmm… lezzetli bir fikir', 'Düşünmek acıktırıyor', 'Beyin… yani fikir', 'Planı çiğniyoruz'],
            tiklama=['Çikolata var mı?', 'BİZİ gıdıklama!', 'Dokunma, ısırırız!', 'Hey! Parmağın lezzetli', 'Ne istiyorsun?', 'Kafanı yiyebiliriz… şaka'],
            tutma=['BIRAK BİZİ!', 'Yapışırız, bilesin', 'Bizi taşıyamazsın!', 'Vay. Güçlüsün.', 'Ayaklarımız yerde olsun!'],
            efekt=['BİZ geldik!'],
            bosta=['Tavuk mu, çikolata mı?', 'Sıkıldık. Biraz kaos?', 'Eddie uyuyor, biz değil', 'Dişlerimizi saydık: çok', 'Kötü adam var mı etrafta?',
                   'Kediler bizi sever mi?', 'Burası sessiz. Fazla sessiz.', 'Tater tots yok mu?'],
            **{'gag-cikolata': ['Çikolata! Mmm.', 'Bir tane daha!'], 'gag-dil': ['Bleeeh!', 'Dil uzunluğu rekor'], 'gag-kukreme': ['GRRAAAAH!', 'Duydun mu bizi?'],
               'gag-sekil': ['Kol mu? Balta!', 'Şekil değiştir!'], 'gag-oyku': ['Eriyoruz…', 'Toparlandık!'], 'gag-guc': ['Dokunaçlar, çalışın!'], 'gag-dans': ['Simbiyot dansı!']},
        ),
    )
