"""Loki: ozel sahneler, ekran efektleri ve sozler (uret.py okur)."""
from uret import *
from efektkit import hayalet, kaydir, kivilcim, ZUMRUT
from efektkit import ustune as ust

YB = ['#0E5A34', '#1F9A5C', '#46D88A', '#A8FFD0', '#F0FFF6']
MAVI = ['#103A7A', '#2B6FD8', '#5AB0FF', '#BFE4FF', '#FFFFFF']
HANCER = ['#5E677E', '#8D98AB', '#BAC5D2', '#E6EEF6', '#FFFFFF']


def poz(k, **kw):
    return figur(k, **kw)


def hancer(t, h, aci, boy=7.0, K='#06080E'):
    """Elden cikan kisa hancer: altin sap, celik agiz."""
    ra = math.radians(aci)
    u = (math.cos(ra), math.sin(ra))
    nok = lambda d, z=0: (h[0] + u[0] * d - u[1] * z, h[1] + u[1] * d + u[0] * z)
    kapsul(t, nok(-1.6), nok(1.2), 0.8, 0.8, KADRO['loki'].ALT, K)
    kapsul(t, nok(1.2, -1.6), nok(1.2, 1.6), 0.6, 0.6, KADRO['loki'].ALT, K)
    poli(t, Eksen(0, 0), [nok(1.6, -1.0), nok(boy, -0.2), nok(boy + 1.4, 0), nok(boy, 0.2), nok(1.6, 1.0)], HANCER, K)


def isilti(t, m, r, rnd, n=20, rampa=YB):
    for j in range(n):
        a, q = rnd.random(), r * rnd.random() ** 0.6
        t.koy(m[0] + q * cos(a), m[1] + q * sin(a), rampa[rnd.choice((2, 3, 4))])


def bekle(k, p, i):
    """Sol eli belde, kendinden emin durus; ara sira tek kasini kaldirir."""
    n = 0.5 - 0.5 * cos(p)
    return poz(k, goz='kisik' if 6 <= i <= 9 else 'kapali' if i == 13 else 'acik', kafa_dy=0.6 * n, kafa_aci=2, sol_el=(-11, -2), sol_dirsek=1,
               sag_el=(13.5 + 0.4 * n, 1 + 0.5 * n), faz=p, ruzgar=1.2 * sin(p))[0]


def dusun(k, p, i):
    """Cenesini parmaklarina dayar; ellerinin arasinda kucuk yesil isik oynar."""
    n = sin(p)
    rnd = random.Random(i)
    f, el = poz(k, goz='kisik', bakis=(1.6, -1.4), kafa_aci=5, sag_el=(4.4, -16.4), on=('sag',), sol_el=(3, -5), sol_dirsek=-1, faz=p, ruzgar=n)
    m = (el['sol'][0] + 5 + 2 * n, el['sol'][1] - 3)
    daire(f, m, 1.6 + 0.4 * n, YB[2]); daire(f, m, 0.8, YB[4])
    isilti(f, m, 5, rnd, 8)
    return f


def guc(k, p, i):
    """Ellerinde yesil buyu doner, etrafinda isilti halkasi."""
    n = sin(p)
    f, el = poz(k, goz='kisik', sol_el=(-18, -12), sag_el=(18, -12), sol_tur='acik', sag_tur='acik', on=('sol', 'sag'), sol_dirsek=-1, sag_dirsek=1, ruzgar=3 * n, faz=p, kalk=2,
                pelerin_gen=15)
    for j in range(26):
        a = j / 26 + p
        r = 26 + 3 * sin(j * 0.37 + p)
        daire(f, (59.5 + r * cos(a), 58 + r * 0.42 * sin(a)), 0.5 + 0.7 * (0.5 + 0.5 * sin(j * 0.21 + p)), YB[1 + j % 3])
    for ad in ('sol', 'sag'):
        h = el[ad]
        m = (h[0] + h[2] * 4, h[1] + h[3] * 4 - 1)
        daire(f, m, 3 + 0.5 * n, YB[1]); daire(f, m, 2, YB[2]); daire(f, m, 1, YB[4])
    return f


def atis(k, q, i=0):
    """Hancer firlatma: kol geriye, sonra bilekten savurma (q=0.55'te birakir)."""
    geri = q < 0.45
    z = q / 0.45 if geri else min(1, (q - 0.45) / 0.2)
    sag = (4 - 6 * z, -22 + 2 * z) if geri else (-2 + 28 * z, -20 + 8 * z)
    f, el = poz(k, goz='kisik', bakis=(2.4, 0), aci=-3 * z if geri else 5 * z, sag_el=sag, on=('sag',), sol_el=(-14, -4), sol_tur='acik', sol_ayak=(-8, 17), sag_ayak=(6, 17.4),
                ruzgar=-3 * z, faz=q)
    h = el['sag']
    if q < 0.58:
        hancer(f, (h[0], h[1]), math.degrees(math.atan2(h[3], h[2])) - 70 + (60 * z if not geri else 0))
    return f, el


def hata(k, p, i):
    """Ofkelenir; illuzyonu bozulur (yesil parazit), unlem."""
    rnd = random.Random(i)
    f, el = poz(k, x=59.5 + (0.8 if i % 2 else -0.8), goz='genis' if p < 0.5 else 'uzgun', kafa_aci=-4, sol_el=(-16, -20), sag_el=(16, -20), sol_dirsek=-1, sag_dirsek=1,
                sol_tur='acik', sag_tur='acik', on=('sol', 'sag'), faz=p)
    for (x, y) in list(f.px):
        if (y // 3 + i) % 7 == 0 and rnd.random() < 0.7:
            f.px[(x + rnd.choice((-3, 3)), y)] = f.px.pop((x, y))
    for j in range(12):
        y = 30 + rnd.random() * 64
        f.cizgi((40 + rnd.random() * 10, y), (70 + rnd.random() * 10, y), YB[2] + '99')
    yazi(f, 88, 28 + sin(p), '!', YB[2], 1.6, k.kontur)
    return f


def bitti(k, p, i):
    """Pelerinini savurarak teatral reverans; migfer altin isikla belirir."""
    q = min(1, p * 1.8)
    egil = math.sin(math.pi * min(1, p * 1.3))
    rnd = random.Random(i)
    f, el = poz(k, aci=12 * egil, kafa_aci=6 * egil, goz='mutlu', sag_el=(10, -4), on=('sag',), sol_el=(-22, -14 + 6 * egil), sol_tur='acik', sol_dirsek=-1,
                sag_ayak=(9, 16), sol_ayak=(-4, 17.4), ruzgar=-9 * egil, kalk=6 * egil, pelerin_gen=15 + 4 * egil, migfer=q, faz=p)
    if p < 0.6:
        isilti(f, (59.5, 30), 14 * q + 2, rnd, 18, KADRO['loki'].ALT)
    return f


def uyu(k, p, i):
    """Altin-yesil tahtinda kaykilip uyuklar."""
    n = sin(p)
    A, Y = KADRO['loki'].ALT, KADRO['loki'].YES
    t = Tuval()
    poli(t, Eksen(0, 0), [(40, 98), (40, 44), (46, 34), (59.5, 28), (73, 34), (79, 44), (79, 98)], A, k.kontur)  # arkalik
    poli(t, Eksen(0, 0), [(44, 90), (44, 46), (49, 38), (59.5, 33), (70, 38), (75, 46), (75, 90)], Y, k.kontur)
    for s_ in (-1, 1):
        kapsul(t, (59.5 + 19 * s_, 80), (59.5 + 19 * s_, 98), 2.4, 2.4, A, k.kontur)
    f = poz(k, y=90, goz='kapali', kafa_aci=13 + n, kafa_dy=2 + 0.6 * n, sol_ayak=(-10, 4), sag_ayak=(11, 6), sol_el=(-14, -1), sag_el=(12, 2), kalk=10,
            pelerin_gen=16, faz=p)[0]
    ust(t, f)
    for j in range(3):
        q = (p + j / 3) % 1
        yazi(t, 80 + 12 * q + 2 * sin(q), 44 - 24 * q, 'Z', YB[2] if q < 0.75 else YB[2] + '77', 0.5 + q * 0.9)
    return t


def soru(k, p, i, ch):
    """Bir elinde hancer cevirir, diger elinde yesil soru/unlem."""
    n = sin(p)
    f, el = poz(k, goz='kisik' if ch == '?' else 'genis', bakis=(1.4, -1), sag_el=(18, -18), sag_tur='acik', sag_dirsek=1, on=('sag',), sol_el=(-12, -6), sol_dirsek=1, faz=p)
    h = el['sag']
    yazi(f, h[0] - 3, h[1] - 18 + n, ch, YB[2], 1.8, k.kontur)
    hancer(f, (el['sol'][0], el['sol'][1]), p * 360)
    return f


def kopyalar(k, p, i, gag=False):
    """Iki yari saydam illuzyon kopyasi yanlarinda belirir (alt ajanlar / gag)."""
    n = sin(p)
    t = Tuval()
    q = 1 if not gag else min(1, p * 4) if p < 0.75 else (1 - p) * 4
    for dx, ay in ((-30, 1), (30, -1)):
        g = poz(k, x=59.5 + dx * q, goz='kisik', sag_el=(14, -16) if ay > 0 else (13, 1), sag_tur='acik', sol_el=(-13, 1) if ay > 0 else (-14, -16), sol_tur='acik',
                faz=p + 0.3, siluet=False)[0]
        hayalet(g, (90, 255, 160), 0.45, 0x88 if not gag else int(0x30 + 0x60 * q), serit=i)
        ust(t, g)
    f = poz(k, goz='mutlu', sol_el=(-18, -14), sag_el=(18, -14), sol_tur='acik', sag_tur='acik', sol_dirsek=-1, sag_dirsek=1, faz=p, ruzgar=2 * n)[0]
    return ust(t, f)


def gelis(k, p, i):
    """Yesil isiltidan belirir: pikseller rastgele yerine oturur."""
    rnd = random.Random(1)
    q = min(1, p * 1.4)
    f = poz(k, goz='mutlu' if q > 0.8 else 'kisik', sag_el=(22, -21), sag_tur='acik', sag_dirsek=1, on=('sag',), faz=p)[0]
    t = Tuval()
    for (x, y), c in f.px.items():
        if rnd.random() < q:
            t.px[(x, y)] = c
        elif rnd.random() < 0.3:
            t.px[(x, y)] = YB[rnd.choice((2, 3))]
    return t


def hancer_gag(k, p, i):
    """Iki hanceri havada hokkabaz gibi cevirir."""
    f, el = poz(k, goz='mutlu', bakis=(0, -2), sol_el=(-10, -10), sag_el=(10, -10), sol_tur='acik', sag_tur='acik', on=('sol', 'sag'), faz=p)
    for j in range(2):
        q = (p * 3 + j * 0.5) % 1
        x = 59.5 + (-8 + 16 * q if j == 0 else 8 - 16 * q)
        y = 52 - 30 * math.sin(math.pi * q)
        hancer(f, (x, y), q * 720 + j * 90)
    return f


def yilan(k, p, i):
    """Yesil dumanla yilana donusur, kivrilir, geri doner."""
    rnd = random.Random(i)
    if p < 0.18 or p > 0.86:
        f = poz(k, goz='mutlu', faz=p)[0]
        if 0.1 < p < 0.18 or 0.86 < p < 0.94:
            isilti(f, (59.5, 60), 30, rnd, 60)
        return f
    t = Tuval()
    q = (p - 0.18) / 0.68
    Y = KADRO['loki'].YES
    nok = [(36 + j * 4.6, 92 - 4 * sin(j / 10 + q * 3) * (1 if j < 9 else 0.5)) for j in range(11)]
    nok[-1] = (nok[-1][0] + 2, nok[-1][1] - 10 - 3 * sin(q * 4))
    nok[-2] = (nok[-2][0], nok[-2][1] - 4)
    for gecis in (k.kontur, None):
        for j, (a, b) in enumerate(zip(nok, nok[1:])):
            r = 1.0 + 1.8 * (j / 10)
            kapsul(t, a, b, r + (0.6 if gecis else 0), r + 0.2 + (0.6 if gecis else 0), gecis or Y)
    h = nok[-1]
    daire(t, h, 3.4, Y, k.kontur); daire(t, h, 3.4, Y)
    t.koy(h[0] + 1.2, h[1] - 1, '#FFE060'); t.koy(h[0] + 1.2, h[1] - 0.5, '#0A0A10')
    if i % 4 < 2:
        t.cizgi((h[0] + 3, h[1] + 1), (h[0] + 6, h[1] + 1), '#D02040'); t.koy(h[0] + 6.5, h[1] + 0.5, '#D02040'); t.koy(h[0] + 6.5, h[1] + 1.5, '#D02040')
    for j in range(0, 10, 2):
        t.koy(*nok[j], Y[3])
    return t


def boynuz(k, p, i):
    """Migfer altin isikla belirir; ellerini acip kendini gosterir."""
    q = min(1, p * 2)
    rnd = random.Random(i)
    f = poz(k, goz='kisik' if q < 1 else 'mutlu', kafa_aci=-3, sol_el=(-22, -16), sag_el=(22, -16), sol_tur='acik', sag_tur='acik', sol_dirsek=-1, sag_dirsek=1, migfer=q,
            ruzgar=3 * sin(p), kalk=3, faz=p)[0]
    if q < 1:
        isilti(f, (59.5, 24), 16, rnd, 26, KADRO['loki'].ALT)
    return f


def asa(k, p, i):
    """Asanin mavi tasindan isin."""
    z = min(1, p / 0.3)
    f, el = poz(k, x=52, goz='kisik', bakis=(2.4, 0), sag_el=(18, -8), on=('sag',), sol_el=(14, -6), sol_dirsek=1, faz=p)
    h = el['sag']
    A = KADRO['loki'].ALT
    a, b = (h[0] - 8, h[1] + 9), (h[0] + 10, h[1] - 9)
    kapsul(f, a, b, 0.9, 0.9, A, k.kontur)
    for s in (-1, 1):
        f.cizgi(b, (b[0] + 2 + s * 1.5, b[1] - 3 + s * 2), A[3], kalin=2)
    daire(f, b, 1.6, MAVI[2]); daire(f, b, 0.8, MAVI[4])
    if 0.3 < p < 0.8:
        for r, c in ((2.6, MAVI[1]), (1.6, MAVI[2]), (0.7, MAVI[4])):
            kapsul(f, b, (125, b[1] - 18), r, r, c)
    return f


def oyku(k, p, i):
    """Kilik degistirme: Spider-Man, Iron Man, Venom, Strange; aralarda yesil isilti."""
    rnd = random.Random(i + 3)
    sira = [k, KADRO['spiderman'], KADRO['ironman'], KADRO['venom'], KADRO['strange'], k]
    z = p * 5.999
    a, q = sira[int(z)], z % 1
    f = figur(a, goz='mutlu' if 0 < int(z) < 5 else 'kisik', sol_el=(-15, -16), sag_el=(15, -16), sol_dirsek=-1, sag_dirsek=1, sol_tur='acik', sag_tur='acik', faz=q)[0]
    sis = max(0, 1 - q / 0.25) if int(z) else 0
    sis = max(sis, max(0, (q - 0.75) / 0.25) if int(z) < 5 else 0)
    for (x, y) in list(f.px):
        if rnd.random() < sis * 0.9:
            f.px[(x, y)] = rnd.choice([YB[1], YB[2], YB[3]])
    isilti(f, (59.5, 60), 32, rnd, 30)
    return f


def havada(k, p, i, yerinde=False):
    n = sin(p)
    return figur(k, y=75 + 1.4 * n, aci=9, kafa_aci=-4.5, goz='kisik', bakis=(2.2, 0), sol_el=(-17, -3), sag_el=(17, -5), sol_tur='acik', sag_tur='acik', sol_ayak=(-3, 17),
                 sag_ayak=(4, 14), ruzgar=-13, kalk=7, pelerin_gen=15, faz=p)[0]


# ---- Efektler ----
M = (60, 55)


def e_isilti(i, n):
    """Yesil illuzyon patlamasi (isinlanma ve buyu)."""
    t, rnd = Tuval(), random.Random(11)
    q = min(1, (i + 1) / 6)
    for j in range(220):
        a, r = rnd.random(), abs(rnd.gauss(0.62, 0.2)) * 48 * q
        a += i / 40 * (1 if j % 2 else 0.6)
        if rnd.random() < 1 - max(0, (i - n * 0.6) / (n * 0.4)):
            daire(t, (M[0] + r * cos(a), M[1] + r * sin(a)), rnd.uniform(0.2, 1.3), YB[rnd.choice((1, 2, 3))])
    return t


def m_hancer(i, n):
    t = Tuval()
    hancer(t, (34, 55), 0, 44)
    return t


def e_saplanma(i, n):
    """Hancer saplanir; etrafinda yesil parlama, titresim cizgileri."""
    t, rnd = Tuval(), random.Random(i)
    q = min(1, (i + 1) / 4)
    for r, c in ((18 * q, YB[1]), (12 * q, YB[2])):
        if i < n - 3:
            cember(t, M, r, c, 0.6)
    hancer(t, (M[0] - 26, M[1] + 10), -20, 26)
    if i < 6:
        for s in (-1, 1):
            t.cizgi((M[0] - 34, M[1] + 13 + 4 * s), (M[0] - 40, M[1] + 15 + 6 * s), '#FFFFFF')
    isilti(t, M, 22, rnd, 16)
    return t


def m_buyu(i, n):
    t, rnd = Tuval(), random.Random(i)
    daire(t, M, 12, YB[1]); daire(t, M, 8, YB[2]); daire(t, M, 4, YB[4])
    isilti(t, M, 26, rnd, 24)
    return t


def e_mavi(i, n):
    t, rnd = Tuval(), random.Random(i * 7)
    q = (i + 1) / n
    for j, c in enumerate(MAVI[1:]):
        if q < 0.55:
            daire(t, M, 40 * (q / 0.55) * (1 - j * 0.22), c)
    if q >= 0.55:
        kivilcim(t, M, 30 + 24 * q, rnd, 30, MAVI, 3)
    return t


def e_kopya(i, n):
    """Uzakta bir illuzyon Loki belirir, el sallar, isiltiyla kaybolur."""
    k = KADRO['loki']
    q = i / (n - 1)
    w = sin(q * 2) * 3
    f = figur(k, goz='mutlu', sag_el=(23 + w * 0.6, -21.5 - w * 0.5), sag_tur='acik', sag_dirsek=1, on=('sag',), faz=q)[0]
    hayalet(f, (90, 255, 160), 0.4, 0xC0)
    rnd = random.Random(i)
    if q > 0.6:
        for (x, y) in list(f.px):
            if rnd.random() < (q - 0.6) / 0.4:
                del f.px[(x, y)]
    if q < 0.2 or q > 0.6:
        isilti(f, (59.5, 62), 30, rnd, 40)
    return f


def m_yilan(i, n):
    t = Tuval()
    Y = KADRO['loki'].YES
    nok = [(26 + j * 7, 55 + 6 * sin(j / 6 + i / n)) for j in range(10)]
    for gecis in ('#06080E', None):
        for j, (a, b) in enumerate(zip(nok, nok[1:])):
            r = 2 + 3 * (j / 9)
            kapsul(t, a, b, r + (1 if gecis else 0), r + 0.3 + (1 if gecis else 0), gecis or Y)
    t.koy(nok[-1][0] + 2, nok[-1][1] - 2, '#FFE060')
    return t


def e_yilan(i, n):
    """Yilan yere kivrilir, yesil dumanla kaybolur."""
    t, rnd = Tuval(), random.Random(i)
    Y = KADRO['loki'].YES
    q = i / (n - 1)
    if q < 0.7:
        for j in range(14):
            a = j / 14 * 1.7
            r = 18 - j * 0.9
            b = (j + 1) / 14 * 1.7
            kapsul(t, (M[0] + r * cos(a), M[1] + r * 0.5 * sin(a)), (M[0] + (r - 0.9) * cos(b), M[1] + (r - 0.9) * 0.5 * sin(b)), 3.0 - j * 0.1, 2.9 - j * 0.1, Y, '#06080E')
        daire(t, (M[0] + 2, M[1] - 10 - 3 * sin(q * 4)), 4, Y, '#06080E')
        t.koy(M[0] + 3.4, M[1] - 11 - 3 * sin(q * 4), '#FFE060')
    if q > 0.5:
        isilti(t, M, 30 * q, rnd, 40)
    return t


def durumlar(k):
    return {
        'idle': (16, 170, True, bekle),
        'thinking': (16, 150, True, dusun),
        'tool_running': (16, 80, True, guc),
        'tool_failure': (12, 85, True, hata),
        'done': (18, 90, False, bitti),
        'asleep': (16, 190, True, uyu),
        'question': (12, 95, True, lambda k, p, i: soru(k, p, i, '?')),
        'permission': (12, 95, True, lambda k, p, i: soru(k, p, i, '!')),
        'subagent_running': (12, 100, True, kopyalar),
        'auth_success': (14, 85, False, gelis),
        'jump': (8, 60, True, havada),
        'gag-oyku': (48, 85, False, oyku),
        'gag-guc': (32, 80, False, lambda k, p, i: guc(k, p * 2 % 1, i % 16)),
        'gag-kopya': (32, 85, False, lambda k, p, i: kopyalar(k, p, i, True)),
        'gag-hancer': (30, 75, False, hancer_gag),
        'gag-yilan': (44, 85, False, yilan),
        'gag-boynuz': (26, 85, False, boynuz),
        'gag-asa': (26, 80, False, asa),
        'atis': (9, 55, False, lambda k, p, i: atis(k, p, i)[0]),
        'efekt': (12, 70, False, lambda k, p, i: e_isilti(i, 12)),
        'efekt-1': (10, 70, False, lambda k, p, i: e_saplanma(i, 10)),
        'mermi-1': (4, 50, True, lambda k, p, i: m_hancer(i, 4)),
        'efekt-2': (12, 70, False, lambda k, p, i: e_isilti(i, 12)),
        'mermi-2': (6, 70, True, lambda k, p, i: m_buyu(i, 6)),
        'efekt-3': (12, 70, False, lambda k, p, i: e_mavi(i, 12)),
        'efekt-4': (20, 90, False, lambda k, p, i: e_kopya(i, 20)),
        'efekt-5': (14, 80, False, lambda k, p, i: e_yilan(i, 14)),
        'mermi-5': (8, 70, True, lambda k, p, i: m_yilan(i, 8)),
    }


def yardimcilar(k):
    def yap(j, p):
        n = sin(p)
        if j == 0:
            f = figur(k, x=59.5 + 2 * n, goz='mutlu', sol_el=(-11, -2), sag_el=(13, 1), faz=p, s=1)[0]
        elif j == 1:
            f = figur(k, goz='kisik', sol_el=(-18, -12), sag_el=(18, -12), sol_tur='acik', sag_tur='acik', on=('sol', 'sag'), sol_dirsek=-1, sag_dirsek=1, faz=p, s=1)[0]
        else:
            f = figur(k, goz='mutlu', sag_el=(22, -21 + 3 * n), sag_tur='acik', sag_dirsek=1, on=('sag',), faz=p, migfer=1.0, s=1)[0]
        return hayalet(f, (90, 255, 160), 0.45, 0xC8, serit=int(p * 12))
    return [lambda p, j=j: yap(j, p) for j in range(3)]


def bilgi(k, durum):
    el = atis(k, 1.0)[1]['sag']
    elk = [round(el[0] / W, 3), round(el[1] / H, 3)]
    at = dict(poz='atis', birakma=0.3, el=elk)
    return dict(
        isinlanma='efekt',
        etiketYardimci='İllüzyon kopyaları',
        etiketler={'gag-kopya': 'Kopyalar', 'gag-hancer': 'Hançer hokkabazlığı', 'gag-yilan': 'Yılana dönüşme', 'gag-boynuz': 'Miğfer', 'gag-asa': 'Asa ışını',
                   'gag-oyku': 'Kılık değiştirme', 'gag-guc': 'İllüzyon', 'gag-dans': 'Dans ediyor'},
        efektler=[
            dict(ad='efekt-1', mermi='mermi-1', mermiBoy=0.3, yonlu=True, hiz=1700, yay=0.3, boy=1.4, replik=['Hançer!', 'Yakala bakalım', 'Iskalamam'], **at),
            dict(ad='efekt-2', mermi='mermi-2', mermiBoy=0.35, hiz=1000, yay=0.7, boy=1.6, replik=['Yeşil büyü!', 'İllüzyon!', 'Sürpriz!'], **at),
            dict(ad='efekt-3', iz=dict(renk='#2B6FD8', ic='#BFE4FF', kalin=4, parilti=True, kalis=0.4), hiz=3000, boy=1.5, poz='gag-asa', birakma=0.5, el=elk,
                 replik=['Asanın gücü!', 'Diz çök!', 'Mavi taş konuşuyor']),
            dict(ad='efekt-4', hedef='uzak', boy=1.0, poz='tool_running', birakma=0.2, el=elk, sure=2.4, replik=['Ben oradayım. Ya da değilim.', 'Hangisi gerçek?', 'Kopyam selam söylüyor']),
            dict(ad='efekt-5', mermi='mermi-5', mermiBoy=0.3, yonlu=True, hiz=800, yay=0.2, boy=1.4, replik=['Tıss!', 'Yılan zamanı', 'Bir yılan, neden olmasın?'], **at),
        ],
        replik=dict(
            done=['Şanlı bir amaç, tamamlandı', 'Hepsi planımdı', 'Alkışlarınızı kabul ediyorum', 'Tanrılara yakışır bir iş', 'Tabii ki başardım',
                  'Kimse fark etmedi bile', 'Bu kadar kolay olacağını söylemiştim'],
            question=['Sana bir teklifim var…', 'Bir soru. Dürüstçe cevapla.', 'Seçim senin… sözde', 'Hangisini seçersin, ölümlü?', 'İlginç. Ne dersin?'],
            permission=['İznini istiyorum. Şimdilik.', 'Bir tanrı izin ister mi? Bu sefer.', 'Evet de, pişman olmazsın', 'Anlaşma yapalım mı?', 'Kibarca soruyorum, nadiren olur'],
            tool_failure=['Bu da planın parçasıydı!', 'Kim yaptı bunu? Thor mu?', 'Bir illüzyondu zaten', 'Hmm. Beklenmedik.', 'Kimse görmedi, değil mi?', 'Bir dahaki sefere…'],
            auth_success=['Asgard selam verir', 'Beni özledin mi?', 'Ben geldim. Sevinebilirsin.', 'Yaramazlık tanrısı burada', 'Sahne benim'],
            subagent_running=['Hangisi gerçek benim?', 'Kopyalarım hallediyor', 'Biri ben, biri ben, biri… ben', 'Ordum hazır', 'İllüzyonlar işte'],
            thinking=['Bir oyun kuruyorum…', 'Plan içinde plan', 'Hmm, ne hileli bir fikir', 'Herkesten bir adım öndeyim', 'Düşünüyorum. Sessiz.'],
            tiklama=['O benim kopyamdı!', 'Küstah ölümlü!', 'Bana dokunmaya cüret mi?', 'Gerçek ben burada değil', 'Ne istiyorsun?', 'Dikkat et, ısırırım'],
            tutma=['Ben bir tanrıyım!', 'Bırak beni, zavallı', 'Beni taşımak bir onurdur', 'Uçmayı da bilirim', 'Bu bir illüzyon!'],
            efekt=['İllüzyon!'],
            bosta=['Thor yine nerede?', 'Bir krallık, bir taht… az şey', 'Sıkıldım. Biraz yaramazlık?', 'Miğferim nerede kaldı?', 'Bugün kimseyi kandırmadım',
                   'Bu masaüstü bir tahta benzemiyor', 'Plan B, plan C, plan D…', 'Bir yılan olmayı özledim'],
            **{'gag-kopya': ['Sayın bakalım', 'Hangisi ben?'], 'gag-hancer': ['Dikkat, keskin', 'Hokkabazlık sanatı'], 'gag-yilan': ['Tısss!', 'Sürpriz!'],
               'gag-boynuz': ['Miğfer zamanı', 'Şimdi tanıdın mı?'], 'gag-asa': ['Asanın gücü!'], 'gag-oyku': ['Bakalım kim olacağım', 'Kılık değiştirme!'],
               'gag-guc': ['Yeşil büyü!'], 'gag-dans': ['Asgard dansı']},
        ),
    )
