"""Deadpool: ozel sahneler, ekran efektleri ve sozler (uret.py okur)."""
from uret import *
from efektkit import hayalet, kaydir, kivilcim
from efektkit import ustune as ust

FONT.update({'P': ['###.', '#..#', '###.', '#...', '#...'], 'O': ['.##.', '#..#', '#..#', '#..#', '.##.'], 'W': ['#...#', '#...#', '#.#.#', '##.##', '#...#']})
ATES = ['#7A1E08', '#D8400C', '#FF8A20', '#FFD060', '#FFF6C8']
CELIK = ['#5E677E', '#8D98AB', '#BAC5D2', '#E6EEF6', '#FFFFFF']
GOKKUSAGI = ['#FF5A5A', '#FFA040', '#FFE060', '#6AE070', '#5AB8FF', '#B07AFF']


def poz(k, **kw):
    return figur(k, **kw)


def katana(f, h, ra, K, boy=24):
    u = (math.cos(ra), math.sin(ra))
    nok = lambda d, z=0: (h[0] + u[0] * d - u[1] * z, h[1] + u[1] * d + u[0] * z)
    kapsul(f, nok(-4), nok(2), 1.0, 1.0, K_GRI, K)
    poli(f, Eksen(0, 0), [nok(3, -1.1), nok(boy, -1.1), nok(boy + 3, 1.1), nok(3, 1.1)], '#D8E2EE', K)
    f.cizgi(nok(4, 0.6), nok(boy + 1, 0.6), '#FFFFFF')
    kapsul(f, nok(2.6, -2.2), nok(2.6, 2.2), 0.7, 0.7, K_ALTIN, K)


def ciz_yazi(t, x, y, metin, renk, boy, kontur):
    for ch in metin:
        w = len(FONT[ch][0]) * boy
        yazi(t, x, y, ch, renk, boy, kontur)
        x += w + boy


def patlama_balonu(t, m, r, q, renk=('#5E0B2A', '#EA4038', '#FFD23A', '#FFF6B0')):
    for rr, c in zip((r * 1.06, r, r * 0.82, r * 0.68), renk):
        p = [(m[0] + rr * q * (1 if j % 2 else 0.66) * cos(j / 24), m[1] + rr * q * (0.86 if j % 2 else 0.58) * sin(j / 24)) for j in range(24)]
        poli(t, Eksen(0, 0), p, c)


def bekle(k, p, i):
    """Eli belde; ara sira ekrana (sana) el sallar."""
    n = 0.5 - 0.5 * cos(p)
    salla = 9 <= i <= 13
    w = 3 * sin(p * 4)
    return poz(k, goz='mutlu' if salla else 'acik', kafa_aci=4 if salla else 2 * sin(p), kafa_dy=0.6 * n, sol_el=(-10, -2), sol_dirsek=1,
               sag_el=(20 + w, -22) if salla else (13.5, 1 + 0.5 * n), sag_tur='acik' if salla else 'yumruk', sag_dirsek=1 if salla else -1, on=('sag',) if salla else ())[0]


def dusun(k, p, i):
    """Bir katanayi omzuna yaslar, diger eli cenesinde."""
    n = sin(p)
    f, el = poz(k, goz='kisik', bakis=(1.4, -1.6), kafa_aci=6, sag_el=(4.6, -16 + 0.5 * n), on=('sag', 'sol'), sol_el=(-6, -10), kilic=True)
    katana(f, el['sol'], math.radians(-115), k.kontur)
    for j in range(3):
        acik = p * 4 % 4 > j + 0.5
        daire(f, (84 + j * 5.5, 36 - j * 4.5), 1.3 + 0.5 * j, '#FFFFFF' if acik else '#C8D2E0', k.kontur)
    return f


def guc(k, p, i):
    q = p
    a = -150 + 200 * (0.5 - 0.5 * cos(min(1, q * 1.5) / 2)) if q < 0.66 else 50 - 200 * (q - 0.66) / 0.34
    ra = math.radians(a)
    f, el = poz(k, goz='kisik', bakis=(2, 0), aci=4 * math.sin(ra), sag_el=(12 + 9 * math.cos(ra), -9 + 9 * math.sin(ra)), on=('sag',), sol_el=(-17, -8), kilic=True,
                sol_ayak=(-8, 17), sag_ayak=(7, 17.4))
    for h, rr in ((el['sag'], ra), (el['sol'], math.radians(-120 + 10 * sin(p)))):
        katana(f, h, rr, k.kontur)
    if 0.1 < q < 0.6:
        for j in range(26):
            z = ra - j * 0.045
            for d in (22, 24, 26):
                f.px.setdefault((int((el['sag'][0] + d * math.cos(z)) * 2), int((el['sag'][1] + d * math.sin(z)) * 2)), '#FFFFFF' if j < 12 else '#FFFFFF88')
    return f


def atis(k, q, i=0):
    """Katanayi omuz ustunden firlatir (q=0.55)."""
    geri = q < 0.45
    z = q / 0.45 if geri else min(1, (q - 0.45) / 0.2)
    sag = (2 - 6 * z, -24) if geri else (-4 + 30 * z, -24 + 12 * z)
    f, el = poz(k, goz='kisik', bakis=(2.4, 0), aci=-4 * z if geri else 6 * z, sag_el=sag, on=('sag',), sol_el=(-15, -4), sol_tur='acik', sol_ayak=(-8, 17), sag_ayak=(7, 17))
    if q < 0.58:
        katana(f, el['sag'], math.radians(-100 - 30 * z if geri else -130 + 90 * z), k.kontur, 18)
    return f, el


def hata(k, p, i):
    """Kafasi firlar, havada doner, yerine oturur; 'sorun yok, uzar'."""
    kopuk = max(0, sin(p / 2))
    f, el = poz(k, x=59.5 + (0.4 if i % 2 else -0.4), goz='uzgun' if kopuk < 0.3 else 'genis', kafa_dy=1.4 - 11 * kopuk, kafa_aci=-5 + 40 * kopuk * sin(p * 2),
                sol_el=(-15.5, -29 - 5 * kopuk), sag_el=(15.5, -29 - 5 * kopuk), sol_dirsek=-1, sag_dirsek=1, on=('sol', 'sag'), sol_ayak=(-6, 17.2), sag_ayak=(6, 17.2))
    if kopuk > 0.3:
        for j in range(4):
            f.koy(57 + j * 1.6, 46 - j % 2, '#D02040')
    return f


def bitti(k, p, i):
    """Maksimum efor! Zipla, konfeti, yumruk havada."""
    rnd = random.Random(5)
    q = p * 14
    h = 17 * max(0, math.sin(math.pi * (q - 2) / 5)) if 2 <= q <= 7 else 0
    f = poz(k, y=78 - h, goz='mutlu', sag_el=(14, -30), sag_dirsek=1, on=('sag',), sol_el=(-16, -8), sol_ayak=(-6, 17.4 - (4 if h > 4 else 0)), sag_ayak=(6, 17.4))[0]
    if q >= 2:
        for j in range(34):
            a, v = rnd.uniform(-1, 1), rnd.uniform(0.6, 1.3)
            z = (q - 2) / 11
            x, y = 59.5 + a * 62 * min(1, z * 1.7), 58 - v * 60 * z + 92 * z * z
            f.desen(x, y, ['##', '##'] if j % 2 else ['###'], rnd.choice(GOKKUSAGI), 0.5 if j % 3 else 1)
    return f


def uyu(k, p, i):
    """Oturup uyur, kucaginda pelus tek boynuzlu at."""
    n = sin(p)
    f, el = poz(k, y=92, goz='kapali', kafa_aci=12 + n, kafa_dy=2 + 0.6 * n, sol_ayak=(-11, 3.4), sag_ayak=(11, 3.4), sol_el=(-5, -6), sag_el=(5, -6), on=('sol', 'sag'))
    tek_boynuz(f, (59.5, el['sol'][1] - 3), 0.8)
    for j in range(3):
        q = (p + j / 3) % 1
        yazi(f, 80 + 12 * q + 2 * sin(q), 50 - 26 * q, 'Z', '#FF8AA0' if q < 0.75 else '#FF8AA077', 0.5 + q * 0.9)
    return f


def tek_boynuz(t, m, o=1.0, K='#3A2A40'):
    """Pelus tek boynuzlu at: beyaz govde, gokkusagi yele, altin boynuz."""
    B = ['#B8A8C8', '#D8CCE4', '#F2ECF8', '#FFFFFF', '#FFFFFF']
    daire(t, (m[0], m[1] + 2 * o), 4.4 * o, B, K)
    daire(t, (m[0] + 4 * o, m[1] - 2.4 * o), 3.0 * o, B, K)
    poli(t, Eksen(0, 0), [(m[0] + 4.6 * o, m[1] - 5 * o), (m[0] + 5.6 * o, m[1] - 10 * o), (m[0] + 6.4 * o, m[1] - 4.6 * o)], K_ALTIN, K)
    for j, c in enumerate(GOKKUSAGI[:4]):
        daire(t, (m[0] + 1.6 * o - j * 0.9 * o, m[1] - 3.4 * o + j * 1.2 * o), 1.2 * o, c)
    t.koy(m[0] + 5 * o, m[1] - 2.8 * o, '#120C18')


def soru(k, p, i, ch):
    """Dorduncu duvari yikar: ekrana (sana) dogru egilip parmakla tiklatir."""
    n = sin(p)
    tik = i % 6 < 2
    f, el = poz(k, aci=-6, kafa_dx=1.5, goz='genis' if ch == '!' else 'acik', bakis=(0, 0), sag_el=(17, -13 + (1 if tik else 0)), sag_tur='acik', on=('sag',),
                sol_el=(-10, -2), sol_dirsek=1, kafa_aci=-8 + 4 * n)
    h = el['sag']
    if tik:
        for a in (-40, 0, 40):
            f.cizgi((h[0] + 4 + 2 * math.cos(math.radians(a)), h[1] + 2 * math.sin(math.radians(a))),
                    (h[0] + 4 + 5 * math.cos(math.radians(a)), h[1] + 5 * math.sin(math.radians(a))), '#FFFFFF')
    yazi(f, 88, 26 + n, ch, '#FFD23A', 1.8, k.kontur)
    return f


def tabanca(k, p, i, gag=False):
    """Parmak tabancalar (alt ajan) ya da iki tabancayla pew pew (gag)."""
    n = sin(p)
    ates = i % 4 < 2
    f, el = poz(k, goz='mutlu' if not gag else 'kisik', bakis=(2, 0), sol_el=(-22, -12 + (1 if ates else 0)), sag_el=(22, -12 + (1 if ates else 0)), on=('sol', 'sag'),
                sol_dirsek=-1, sag_dirsek=1, faz=p)
    for ad, s in (('sol', -1), ('sag', 1)):
        h = el[ad]
        if gag:
            poli(f, Eksen(0, 0), [(h[0], h[1] - 1.4), (h[0] + 6 * s, h[1] - 1.4), (h[0] + 6 * s, h[1] + 0.4), (h[0], h[1] + 0.4)], '#22222E', k.kontur)
        else:
            f.cizgi((h[0], h[1]), (h[0] + 3.4 * s, h[1]), k.R[3], kalin=2)
        if ates:
            m = (h[0] + (8 if gag else 5) * s, h[1] - 0.6)
            daire(f, m, 1.8, ATES[3]); daire(f, m, 0.9, ATES[4])
    if gag and ates:
        ciz_yazi(f, 40, 24 + n, 'POW!', '#FFD23A', 1.1, '#5E0B2A')
    return f


def inis(k, p, i):
    """Kahraman inisi: yukaridan duser, tek dizi ve yumrugu yerde, catlak."""
    q = min(1, p / 0.4)
    if p < 0.4:
        y = 78 - 70 * (1 - q * q)
        return poz(k, y=y, goz='genis', sol_el=(-16, -22), sag_el=(16, -22), sol_dirsek=-1, sag_dirsek=1, sol_ayak=(-4, 15), sag_ayak=(4, 14))[0]
    f = poz(k, y=86, aci=8, goz='kisik' if p < 0.8 else 'mutlu', sol_el=(-17, 12), sag_el=(14, -6), sol_ayak=(-9, 10), sag_ayak=(8, 6), sol_diz=1, sag_diz=-1, kafa_aci=-4)[0]
    rnd = random.Random(2)
    for j in range(5):
        x = 59.5 - 22 + j * 11
        f.cizgi((x, 98), (x + rnd.uniform(-5, 5), 98 - rnd.uniform(1, 3)), '#5A5A6E')
    if p < 0.6:
        for j in range(8):
            a = 0.5 + j / 16
            f.koy(59.5 + 30 * cos(a) * (p - 0.4) * 5, 98 + 6 * sin(a) * (p - 0.4) * 5, '#9AA0AC')
    return f


def gelis(k, p, i):
    return inis(k, p, i)


def kalpler(k, p, i):
    """Parmaklarla kalp yapar; kalpler ucusur."""
    f, el = poz(k, goz='mutlu', kafa_aci=6 * sin(p * 3), sol_el=(-4, -12), sag_el=(4, -12), on=('sol', 'sag'), sol_dirsek=1, sag_dirsek=-1, y=78 + abs(sin(p * 3)))
    for j in range(5):
        q = (p * 2 + j / 5) % 1
        yazi(f, 57 + 34 * math.sin(j * 2.3) * q, 62 - 54 * q, 'K', '#FF4A6A' if j % 2 else '#FF8AA0', 0.5 + 0.7 * (1 - abs(q - 0.4)), '#5E0B2A')
    return f


def chimichanga(k, p, i):
    """Maskeyi burnuna kadar kaldirir, chimichanga yer."""
    isirik = min(3, int(p * 5))
    f, el = poz(k, goz='mutlu' if p > 0.6 else 'acik', bakis=(-1, 1.4), sol_el=(-6, -15), on=('sol',), sag_el=(13, 1), kafa_aci=-4)
    h = el['sol']
    if isirik < 3:
        boy = 6 - isirik * 1.8
        poli(f, Eksen(h[0] + 1, h[1] - 3), [(-2.4, -boy), (2.4, -boy - 0.6), (2.6, 3), (-2.2, 3)], ['#7A4A18', '#B07A2C', '#D8A44A', '#F0C870', '#FFE6A8'], '#3A2210')
        for j in range(2):
            f.koy(h[0] + 0.4 + j * 1.6, h[1] - 3 - boy + 1, '#D02040')
    if p > 0.5:
        yazi(f, 84, 30 - 8 * (p - 0.5), 'K', '#FF5A7A', 1.0, '#5E0B2A')
    return f


def unicorn(k, p, i):
    """Tek boynuzlu ati havaya kaldirir; gokkusagi parlak tozu."""
    rnd = random.Random(i)
    f, el = poz(k, goz='mutlu', sol_el=(-9, -28), sag_el=(9, -28), on=('sol', 'sag'), sol_dirsek=-1, sag_dirsek=1, faz=p)
    m = ((el['sol'][0] + el['sag'][0]) / 2, el['sol'][1] - 5 + sin(p * 2))
    tek_boynuz(f, m, 1.2)
    for j in range(16):
        a, r = rnd.random(), rnd.uniform(6, 22)
        f.koy(m[0] + r * cos(a), m[1] + r * sin(a), rnd.choice(GOKKUSAGI))
    return f


def havada(k, p, i, yerinde=False):
    return figur(k, y=68, goz='mutlu' if yerinde else 'genis', sol_el=(-3, 6), sag_el=(3, 6), on=(), sol_ayak=(-6, 7), sag_ayak=(6, 7), kafa_dy=3)[0]


# ---- Efektler ----
M = (60, 55)


def m_katana(i, n):
    """Donen katana (8 kare tam tur)."""
    t = Tuval()
    ra = i / n * 2 * math.pi
    h = (M[0] - 14 * math.cos(ra), M[1] - 14 * math.sin(ra))
    katana(t, h, ra, '#10060A', 28)
    return t


def e_saplanma(i, n):
    t = Tuval()
    q = min(1, (i + 1) / 3)
    titre = 3 * math.sin(i * 2.3) * max(0, 1 - i / 6)
    katana(t, (M[0] - 26, M[1] + 14), math.radians(-28 + titre), '#10060A', 26)
    if i < 6:
        patlama_balonu(t, (M[0] + 6, M[1] - 18), 16, q, ('#5E0B2A', '#FFFFFF', '#FFD23A', '#FFF6B0'))
        ciz_yazi(t, M[0] - 6, M[1] - 22, 'BAM', '#CF2430', 1.4, '#2E0614')
    return t


def m_mermi(i, n):
    t = Tuval()
    kapsul(t, (44, 55), (76, 55), 4, 4, ['#7A5A20', '#A88030', '#D8B050', '#F0D070', '#FFF0B0'], '#2A1A08')
    for z in range(5):
        t.cizgi((40 - z * 5, 55 + (z % 2) - 0.5), (36 - z * 5, 55), '#E8E8F0' if z % 2 else '#B8B8C8')
    return t


def e_bam(i, n):
    t = Tuval()
    q = min(1, (i + 1) / 6)
    patlama_balonu(t, M, 52, q)
    if q > 0.6:
        ciz_yazi(t, 27, 47, 'BAM!', '#CF2430', 2.8, '#2E0614')
    return t


def m_chimi(i, n):
    t = Tuval()
    a = i / n * 2 * math.pi
    e = Eksen(*M, math.degrees(a))
    poli(t, e, [(-22, -9), (22, -11), (24, 9), (-20, 10)], ['#7A4A18', '#B07A2C', '#D8A44A', '#F0C870', '#FFE6A8'], '#3A2210')
    for x in (-10, 0, 10):
        cizgi_l(t, e, (x, -9), (x + 2, 9), '#8A5A20')
    return t


def e_salsa(i, n):
    t, rnd = Tuval(), random.Random(3)
    q = min(1, (i + 1) / 4)
    for j in range(14):
        a, r = rnd.random(), rnd.uniform(8, 34) * q
        daire(t, (M[0] + r * cos(a), M[1] + r * sin(a) * 0.8), rnd.uniform(2, 5) * q, rnd.choice(['#B01C28', '#D8342E', '#E8A030', '#6AB040']))
    daire(t, M, 14 * q, '#B01C28')
    if i > 4:
        ciz_yazi(t, M[0] - 20, M[1] - 38, 'MMM', '#FFD23A', 1.6, '#5E0B2A')
    return t


def m_bomba(i, n):
    t = Tuval()
    daire(t, M, 14, ['#1E2A16', '#2E4020', '#40582C', '#587438', '#7A9650'], '#10140A')
    kapsul(t, (M[0], M[1] - 14), (M[0], M[1] - 20), 3, 3, K_METAL, '#10140A')
    t.cizgi((M[0] + 2, M[1] - 20), (M[0] + 10, M[1] - 26), '#C8C8D0', kalin=2)
    if i % 2:
        kivilcim(t, (M[0] + 10, M[1] - 26), 6, random.Random(i), 6, ATES)
    return t


def e_boom(i, n):
    t, rnd = Tuval(), random.Random(i)
    q = (i + 1) / n
    if q < 0.55:
        z = q / 0.55
        for j, c in enumerate(ATES[1:]):
            daire(t, M, 46 * z * (1 - j * 0.2), c)
    else:
        z = (q - 0.55) / 0.45
        for j in range(8):
            a = j / 8
            daire(t, (M[0] + 22 * z * cos(a), M[1] + 22 * z * sin(a) - 12 * z), 10 * (1 - z * 0.5), '#6E6E78AA' if j % 2 else '#9A9AA488')
    if 0.3 < q < 0.85:
        ciz_yazi(t, 32, 46, 'BOOM', '#FFD23A', 2.4, '#5E0B2A')
    return t


def e_unicorn(i, n):
    t, rnd = Tuval(), random.Random(i)
    q = min(1, (i + 1) / 5)
    for j, c in enumerate(GOKKUSAGI):
        cember(t, (M[0], M[1] + 20), (40 - j * 3) * q, c, 1.4, 1.0)
    for (x, y) in list(t.px):
        if y / 2 > M[1] + 20:
            del t.px[(x, y)]
    tek_boynuz(t, (M[0], M[1] + 4 - 4 * sin(i / n)), 3.0 * q + 0.5)
    for j in range(30):
        a, r = rnd.random(), rnd.uniform(10, 50) * q
        t.koy(M[0] + r * cos(a), M[1] + r * sin(a), rnd.choice(GOKKUSAGI))
    return t


def durumlar(k):
    return {
        'idle': (16, 170, True, bekle),
        'thinking': (16, 150, True, dusun),
        'tool_running': (16, 80, True, guc),
        'tool_failure': (16, 85, True, hata),
        'done': (15, 85, False, bitti),
        'asleep': (16, 190, True, uyu),
        'question': (12, 95, True, lambda k, p, i: soru(k, p, i, '?')),
        'permission': (12, 95, True, lambda k, p, i: soru(k, p, i, '!')),
        'subagent_running': (12, 90, True, tabanca),
        'auth_success': (16, 70, False, gelis),
        'jump': (8, 60, True, havada),
        'gag-oyku': (48, 85, False, kalpler),
        'gag-guc': (32, 80, False, lambda k, p, i: guc(k, p * 2 % 1, i % 16)),
        'gag-chimichanga': (36, 90, False, chimichanga),
        'gag-tabanca': (24, 70, False, lambda k, p, i: tabanca(k, p, i, True)),
        'gag-inis': (24, 70, False, inis),
        'gag-unicorn': (30, 85, False, unicorn),
        'atis': (9, 55, False, lambda k, p, i: atis(k, p, i)[0]),
        'efekt': (12, 70, False, lambda k, p, i: e_bam(i, 12)),
        'efekt-1': (12, 70, False, lambda k, p, i: e_saplanma(i, 12)),
        'mermi-1': (8, 40, True, lambda k, p, i: m_katana(i, 8)),
        'mermi-2': (2, 60, True, lambda k, p, i: m_mermi(i, 2)),
        'efekt-3': (12, 70, False, lambda k, p, i: e_salsa(i, 12)),
        'mermi-3': (8, 50, True, lambda k, p, i: m_chimi(i, 8)),
        'efekt-4': (14, 70, False, lambda k, p, i: e_boom(i, 14)),
        'mermi-4': (4, 70, True, lambda k, p, i: m_bomba(i, 4)),
        'efekt-5': (16, 80, False, lambda k, p, i: e_unicorn(i, 16)),
    }


def yardimcilar(k):
    PEMBE = ['#6E1450', '#A8246E', '#E0508E', '#F884B0', '#FFC0D8']
    MIG = ['#4A3A10', '#7A6420', '#B89A34', '#DEC45C', '#FFF0A0']
    liste = [Deadpool(PEMBE), Deadpool(K_GRI, K_SIYAH), Deadpool(MIG, K_MAVI)]

    def yap(a, j, p):
        n = sin(p)
        if j == 0:
            return figur(a, x=59.5 + 2 * n, aci=4 * n, goz='mutlu', sol_el=(-15, -12 - 8 * n), sag_el=(15, -12 + 8 * n), sol_dirsek=-1, sag_dirsek=1, s=1)[0]
        if j == 1:
            f, el = figur(a, goz='kisik', sol_el=(-22, -12), sag_el=(22, -12), on=('sol', 'sag'), sol_dirsek=-1, sag_dirsek=1, s=1)
            return f
        return figur(a, goz='mutlu', kafa_aci=6 * n, sol_el=(-4, -12), sag_el=(4, -12), on=('sol', 'sag'), sol_dirsek=1, sag_dirsek=-1, y=78 + abs(n), s=1)[0]
    return [lambda p, a=a, j=j: yap(a, j, p) for j, a in enumerate(liste)]


def bilgi(k, durum):
    el = atis(k, 1.0)[1]['sag']
    elk = [round(el[0] / W, 3), round(el[1] / H, 3)]
    at = dict(poz='atis', birakma=0.3, el=elk)
    tab = dict(poz='gag-tabanca', birakma=0.15, el=[0.79, 0.48])
    return dict(
        etiketYardimci='Varyantlar',
        etiketler={'gag-chimichanga': 'Chimichanga', 'gag-tabanca': 'Pew pew', 'gag-inis': 'Kahraman inişi', 'gag-unicorn': 'Tek boynuzlu at', 'gag-oyku': 'Kalpler',
                   'gag-guc': 'Katana', 'gag-dans': 'Dans ediyor'},
        efektler=[
            dict(ad='efekt-1', mermi='mermi-1', mermiBoy=0.45, hiz=1200, yay=0.5, boy=1.5, replik=['Katana yolda!', 'Pardon, kaydı!', 'Dikkat, sivri!'], **at),
            dict(ad='efekt', mermi='mermi-2', mermiBoy=0.12, yonlu=True, iz=dict(renk='#E8E8F0', kalin=1, kalis=0.2), hiz=3000, boy=1.5, replik=['Pew pew!', 'BAM!', 'Tam on ikiden!'], **tab),
            dict(ad='efekt-3', mermi='mermi-3', mermiBoy=0.32, hiz=900, yay=1.2, boy=1.4, replik=['Chimichanga atağı!', 'Sıcak servis!', 'Ye bunu!'], **at),
            dict(ad='efekt-4', mermi='mermi-4', mermiBoy=0.28, hiz=850, yay=2.2, boy=1.9, replik=['Bomba! Kaç!', 'Ups.', 'Bu biraz fazla mı oldu?'], **at),
            dict(ad='efekt-5', hedef='uzak', boy=1.6, poz='gag-unicorn', birakma=0.6, el=[0.5, 0.2], sure=3.4, replik=['Tek boynuzlu at!', 'Sihirli an!', 'Ağlamıyorum, sen ağlıyorsun']),
        ],
        replik=dict(
            done=['Bitti! Alkış? Yok mu?', 'Maksimum efor!', 'Bunu senarist bile beklemiyordu', 'İş tamam, chimichanga zamanı', 'Bir yıldız ver bari',
                  'Gördün mü? Hiç bir şey patlamadı', 'Ve… perde!'],
            question=['Pışt, ekranın önündeki! Soru var!', 'Evet, sen! Bir sorum var', 'Seçim zamanı, okuyucu', 'Bunu bana bırakma, ben karar veremem', 'A mı B mi? Ya da chimichanga?'],
            permission=['İzin ver, yoksa şarkı söylerim', 'Hadi ama, evet de', 'Onay butonuna bas, kimse bakmıyor', 'Lütfen? Tatlı olurum', 'İzin? Yoksa dördüncü duvarı yıkarım'],
            tool_failure=['Kafam koptu, sorun yok, uzar', 'Senarist hatası!', 'Bütçe yetmedi', 'Bu sahne kesilecek', 'Ay! Bu acıttı. Biraz.', 'Hata mı? Ben ona özellik derim'],
            auth_success=['Özledin mi beni?', 'Ta-daa!', 'Kahraman inişi! Dizim…', 'Deadpool burada, sevinin', 'Yeniden ben!'],
            subagent_running=['Varyantlar, toplanın!', 'Deadpool ordusu iş başında', 'Hepsi ben, hepsi yakışıklı', 'Ekip kurduk', 'Klonlar çalışıyor, ben izliyorum'],
            thinking=['Düşünüyor gibi yapıyorum', 'Hmm… chimichanga mı, taco mu?', 'Beyin yükleniyor…', 'Düşünmek acıtıyor', 'Bir planım var. Kötü bir plan.'],
            tiklama=['Gıdıklanıyorum!', 'Bir daha, bir daha!', 'Bu imleç biraz sivri', 'Hey, yavaş!', 'Bana dokundu! Gördünüz mü?', 'İmza ister misin?'],
            tutma=['Kahraman inişi geliyor!', 'Uçuyorum anne!', 'Beni düşürme, kafam kopar', 'Bu bir çeşit lunapark mı?', 'Wiii!'],
            efekt=['BAM!'],
            bosta=['Bu masaüstü çok sessiz', 'Kimse beni izlemiyor mu?', 'Wolverine burada mı?', 'Bir chimichanga olsa…', 'Şu an dördüncü duvardayım',
                   'Tek boynuzlu atım nerede?', 'Kodun güzel, yalan yok', 'Şarkı söylemememi ister misin? Söylerim.'],
            **{'gag-chimichanga': ['Chimichanga!', 'Mmm, kızarmış!'], 'gag-tabanca': ['Pew pew!', 'Kovboy modu'], 'gag-inis': ['Kahraman inişi!', 'Dizim… dizim gitti'],
               'gag-unicorn': ['Bak, tek boynuzlu at!', 'Büyülü!'], 'gag-oyku': ['Kalp kalp!', 'Sizi seviyorum!'], 'gag-guc': ['Katana!'], 'gag-dans': ['Dans pisti benim!']},
        ),
    )
