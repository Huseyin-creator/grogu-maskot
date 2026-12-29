"""Doctor Strange: ozel sahneler, ekran efektleri ve sozler (uret.py okur)."""
import copy
from uret import *
from efektkit import mandala as mandala2, kivilcim, zaman, hayalet, kaydir, ZUMRUT
from efektkit import ustune as ust

TR = TURUNCU


def poz(k, **kw):
    """figur'un kisa yolu; varsayilan olarak pelerin dalgalanir."""
    kw.setdefault('faz', 0)
    return figur(k, **kw)


def dusun(k, p, i):
    """Bagdas kurup havada meditasyon; etrafinda donen kivilcimlar, ellerinde kucuk muhurler."""
    n = sin(p)
    y = 80 + 2 * n
    t = Tuval()
    for j in range(12):
        a = j / 12 + p / 2
        if sin(a) < 0:
            daire(t, (59.5 + 30 * cos(a), y - 12 + 7 * sin(a)), 0.8, TR[2])
    f, el = poz(k, y=y, goz='kapali', sol_ayak=(6, 5), sag_ayak=(-6, 6), sol_el=(-14, -1), sag_el=(14, -1), sol_tur='acik', sag_tur='acik',
                ruzgar=2 * n, kalk=6, pelerin_gen=18, faz=p)
    for ad in ('sol', 'sag'):
        h = el[ad]
        mandala2(f, (h[0], h[1] - 4), 3.6 + 0.4 * n, p * (1 if ad == 'sag' else -1))
    for j in range(12):
        a = j / 12 + p / 2
        if sin(a) >= 0:
            daire(f, (59.5 + 30 * cos(a), y - 12 + 7 * sin(a)), 1.1, TR[3])
    return ust(t, f)


def guc(k, p, i):
    """Iki elde donen kalkan muhurleri."""
    n = sin(p)
    rnd = random.Random(i)
    f, el = poz(k, goz='kisik', aci=2 * n, sol_el=(-21, -13 + 2 * n), sag_el=(21, -13 - 2 * n), sol_tur='acik', sag_tur='acik', on=('sol', 'sag'),
                ruzgar=4 * n, kalk=3, pelerin_gen=17, faz=p)
    for ad, y in (('sol', 1), ('sag', -1)):
        h = el[ad]
        mandala2(f, (h[0] + h[2] * 5, h[1] + h[3] * 5), 11, p * y, rnd=rnd)
    return f


def atis(k, q, i=0):
    """Sag el geri cekilir, one itilir; muhur elden ayrilir (q=0.62'de)."""
    geri = q < 0.45
    z = q / 0.45 if geri else min(1, (q - 0.45) / 0.2)
    if geri:
        sag, aci = (8 - 4 * z, -10 - 2 * z), -3 * z
    else:
        sag, aci = (8 - 4 + 21 * z, -12 - 2 * z), -3 + 7 * z
    f, el = poz(k, x=58 if geri else 58 + 2 * z, goz='kisik', bakis=(2.4, 0), aci=aci, sag_el=sag, sag_tur='acik', on=('sag',),
                sol_el=(-16, -6), sol_tur='acik', sol_ayak=(-7, 17.2), sag_ayak=(6, 17.4), ruzgar=-4 * z, kalk=2, pelerin_gen=15, faz=q)
    h = el['sag']
    if q < 0.62:
        mandala2(f, (h[0] + h[2] * 4, h[1] + h[3] * 4), 3 + 5 * (q / 0.62), q * 3)
    return f, el


def hata(k, p, i):
    """Darbe alip geri sendeler; Agamotto Gozu acilir, zaman halkalari geri sarar."""
    d = 0.8 * (1 if i % 2 else -1)
    f, el = poz(k, x=59.5 + d, aci=-6 + 2 * sin(p * 2), goz='genis' if p < 0.5 else 'kisik', kafa_aci=-5, sol_el=(-17, -18), sag_el=(9, -10),
                sag_tur='acik', on=('sag',), sol_dirsek=-1, sol_ayak=(-8, 17), sag_ayak=(6, 17), ruzgar=6, kalk=5, faz=p)
    zaman(f, (59.5, 60), 17 + 2 * sin(p), -p * 2, aci=-8)
    zaman(f, (el['sag'][0] + 2, el['sag'][1]), 5, p * 3, basik=0.5)
    yazi(f, 88, 30 + 1.2 * sin(p), '!', TR[3], 1.6, k.kontur)
    return f


def bitti(k, p, i):
    """Havalanip pelerinini acar; arkasinda altin muhur parlar, kivilcimlar sacilir."""
    rnd = random.Random(i)
    q = min(1, p * 1.6)
    h = 10 * math.sin(math.pi * min(1, p * 1.25)) ** 0.7
    t = Tuval()
    mandala2(t, (59.5, 52 - h), 8 + 22 * q, p * 2, rampa=['#7A3E12', '#B06A18', '#F6C545', '#FFEB9A', '#FFFFFF'])
    f, el = poz(k, y=78 - h, goz='mutlu', sol_el=(-22, -22), sag_el=(22, -22), sol_tur='acik', sag_tur='acik', sol_dirsek=-1, sag_dirsek=1,
                sol_ayak=(-3, 17), sag_ayak=(3, 16), ruzgar=3 * sin(p * 2), kalk=10 * q, pelerin_gen=13 + 7 * q, faz=p, agiz=0.6)
    ust(t, f)
    if p > 0.3:
        kivilcim(t, (59.5, 52 - h), 20 + 30 * (p - 0.3), rnd, 24)
    return t


def bez(t, k, cx, cy, gen, boy, faz, egim=0.0):
    """Ucan pelerin: dar omuz, dalgali genis etek, yuksek yaka, altin kenar."""
    P = k.PEL
    n = 12
    ust_s = [(cx - gen * 0.42 + egim * 2, cy), (cx + gen * 0.42 + egim * 2, cy)]
    alt = [(cx + gen / 2 - gen * j / n + egim * boy * 0.3, cy + boy + 1.6 * sin(j / n * 2 + faz) + (1.2 if j % 2 else -0.4)) for j in range(n + 1)]
    cok = ust_s + alt
    xs, ys = [a for a, _ in cok], [b for _, b in cok]
    out = {}
    for kk, x, y in t.tara(min(xs), min(ys), max(xs), max(ys)):
        if ici(x, y, cok):
            q = (y - cy) / boy
            out[kk] = ton(P, 0.55 * sin((x - cx) / (3 + 3 * q) + faz) - 0.2 - 0.3 * q)
    t.parca(out, k.kontur)
    for s_ in (-1, 1):
        q = [(cx + s_ * gen * 0.12 + egim * 2, cy + 0.5), (cx + s_ * gen * 0.44 + egim * 2, cy + 0.5), (cx + s_ * gen * 0.58 + egim, cy - 7), (cx + s_ * gen * 0.4 + egim, cy - 8.5)]
        poli(t, Eksen(0, 0), q, P, k.kontur)
        t.cizgi(q[1], q[2], '#E8B848')
    t.cizgi(ust_s[0], ust_s[1], '#E8B848', kalin=2)


def uyu(k, p, i):
    """Havada bagdas kurup uyur; pelerin onu battaniye gibi sarar."""
    n = sin(p)
    y = 82 + 1.6 * n
    f, _ = poz(k, y=y, goz='kapali', kafa_aci=14, kafa_dy=1.5, kafa_dx=1, sol_ayak=(6, 5), sag_ayak=(-6, 6), sol_el=(-4, -3), sag_el=(4, -3),
               pelerinsiz=True)
    gy = y - 3.3
    bez(f, k, 59.5, gy - 15, 27, 24, p * 1.5)
    f.siluet(k.kontur)
    for j in range(3):
        q = (p + j / 3) % 1
        yazi(f, 78 + 12 * q + 2 * sin(q), 40 - 24 * q, 'Z', TR[3] if q < 0.75 else TR[3] + '77', 0.5 + q * 0.9)
    return f


def soru(k, p, i, isaret='?'):
    """Bir el kaldirir; havada turuncu kivilcimlarla soru/unlem cizer."""
    n = sin(p)
    comel = isaret == '!'
    f, el = poz(k, goz='genis' if comel else 'acik', kafa_aci=3 * n, sag_el=(23, -24 - 2 * n), sag_tur='acik', sag_dirsek=1, on=('sag',),
                sol_el=(-13.5, 1), faz=p, ruzgar=n, kalk=2)
    h = el['sag']
    rnd = random.Random(i)
    x, y = h[0] - 2, h[1] - 22
    yazi(f, x, y + 1.2 * n, isaret, TR[3], 2.0, TR[0])
    for j in range(8):
        a = rnd.random()
        f.koy(x + 4 + 9 * cos(a), y + 6 + 9 * sin(a), TR[4])
    mandala2(f, (h[0], h[1] - 4), 3.2, p * 2)
    return f


def astral(k, p, i, tek=False):
    """Astral beden govdeden cikar, ustunde suzulur (alt ajanlar calisirken)."""
    n = sin(p)
    t, _ = poz(k, goz='kapali', sol_el=(-13, 1), sag_el=(13, 1), faz=p, ruzgar=n)
    yuk = 9 + 3 * n if not tek else 22 * math.sin(math.pi * p) ** 0.8
    g, _ = poz(k, x=59.5 + 4 * sin(p * 2) * (1 if not tek else 3), y=78 - yuk, aci=4 * n, goz='kisik', sol_el=(-19, -14), sag_el=(19, -16), sol_tur='acik', sag_tur='acik',
               sol_dirsek=-1, sag_dirsek=1, sol_ayak=(-4, 15), sag_ayak=(4, 15), pelerinsiz=True, siluet=False, faz=p)
    hayalet(g, (255, 226, 160), 0.62, 0x96, serit=i)
    ust(t, g)
    return t


def pelerin_gag(k, p, i):
    """Pelerin kendi kendine ucup gezer, sonra omuzlara geri doner."""
    rnd = random.Random(i)
    gidis = 0.12 < p < 0.88
    if not gidis:
        return poz(k, goz='acik', faz=p)[0]
    q = (p - 0.12) / 0.76
    t, _ = poz(k, goz='genis' if q < 0.2 else 'kisik', bakis=(2.4 * cos(q), -1.6), kafa_aci=4 * sin(q), sol_el=(-16, -8), sag_el=(16, -8), sol_tur='acik', sag_tur='acik',
               pelerinsiz=True, faz=p)
    cx, cy = 59.5 + 36 * sin(q), 34 + 12 * sin(q * 2) - 6 * math.sin(math.pi * q)
    bez(t, k, cx, cy, 20, 20, p * 6, egim=-2 * cos(q))
    return t


def elma(k, p, i):
    """Elmayi isirir, Agamotto Gozu ile zamani geri sarar: elma yeniden butun."""
    isirik = min(3, int(p * 9)) if p < 0.45 else max(0, 3 - int((p - 0.45) * 12))
    geri = 0.42 < p < 0.75
    f, el = poz(k, goz='kisik' if geri else 'acik', bakis=(-1.2, 0.6), sol_el=(-6, -16) if not geri else (-14, -10), sag_el=(9, -9) if geri else (13, 1),
                sag_tur='acik', on=('sol', 'sag'), faz=p, agiz=0.5)
    h = el['sol']
    m = (h[0] + 1, h[1] - 3)
    daire(f, m, 3.2, ['#5E0B16', '#96142C', '#CF2430', '#EA4038', '#FF8A70'], k.kontur)
    kapsul(f, (m[0], m[1] - 3), (m[0] + 0.6, m[1] - 4.6), 0.4, 0.3, '#4E2A1A')
    f.koy(m[0] + 1.4, m[1] - 4.2, '#46C24A'); f.koy(m[0] + 1.9, m[1] - 4.4, '#46C24A')
    for b in range(isirik):
        daire(f, (m[0] + 3.2 - b * 0.4, m[1] - 1.2 + b * 1.4), 1.2, '#F6E8C8')
    if geri:
        zaman(f, (el['sag'][0] + 1, el['sag'][1] - 1), 6, -p * 6, basik=0.45, aci=20)
        zaman(f, m, 6.5, -p * 8, basik=0.6)
    return f


def kollar(k, p, i):
    """Cok kollu buyu: arkasinda yari saydam kollar acilir, her birinde muhur."""
    n = sin(p)
    t = Tuval()
    acik = min(1, p * 3) if p < 0.8 else (1 - p) * 5
    for j, (u, v) in enumerate(((-25, -24), (-28, -10), (25, -24), (28, -10), (-18, -32), (18, -32))):
        g, el = poz(k, sol_el=(u * (0.5 + 0.5 * acik), v), sag_el=(-u * (0.5 + 0.5 * acik), v), sol_tur='acik', sag_tur='acik', sol_dirsek=-1, sag_dirsek=1,
                    pelerinsiz=True, siluet=False)
        kol = Tuval()
        for (x, y), c in g.px.items():
            if (x / 2 < 52 or x / 2 > 67) and y / 2 < 74:
                kol.px[(x, y)] = c
        hayalet(kol, (255, 200, 120), 0.5, 0x88)
        ust(t, kol)
        for ad in ('sol', 'sag'):
            mandala2(t, (el[ad][0], el[ad][1]), 2.6 + 1.6 * acik, p * 3 + j / 6)
    f, el = poz(k, goz='kisik', sol_el=(-21, -13), sag_el=(21, -13), sol_tur='acik', sag_tur='acik', on=('sol', 'sag'), faz=p, ruzgar=2 * n)
    for ad in ('sol', 'sag'):
        mandala2(f, (el[ad][0] + el[ad][2] * 5, el[ad][1] + el[ad][3] * 5), 9, p * (1 if ad == 'sag' else -1))
    return ust(t, f)


def ayna(k, p, i):
    """Ayna boyutu: cevresinde dunya kirik camlar gibi katlanir, sonra geri duzelir."""
    rnd = random.Random(7)
    q = math.sin(math.pi * p) ** 0.8
    t = Tuval()
    for j in range(22):
        a = j / 22 + 0.3 * q * (1 if j % 2 else -1)
        r1, r2 = 18 + 6 * rnd.random(), 30 + 22 * rnd.random() * q
        x1, y1, x2, y2 = 59.5 + r1 * cos(a), 56 + r1 * sin(a) * 0.9, 59.5 + r2 * cos(a), 56 + r2 * sin(a) * 0.9
        t.cizgi((x1, y1), (x2, y2), '#BFE8FF' if j % 3 else '#FFFFFF')
        if j % 2:
            b = (j + 1) / 22 + 0.3 * q
            t.cizgi((x2, y2), (59.5 + r2 * 0.8 * cos(b), 56 + r2 * 0.8 * sin(b) * 0.9), '#7FB8E8')
    for r in (16, 30 * q + 4, 46 * q + 4):
        cember(t, (59.5, 56), r, '#9FD4FF', 0.3, 0.9)
    f, el = poz(k, goz='kisik', aci=3 * sin(p * 2), sol_el=(-19, -20), sag_el=(19, -6), sol_tur='acik', sag_tur='acik', on=('sol', 'sag'), sol_dirsek=-1, faz=p,
                ruzgar=3 * sin(p))
    for ad in ('sol', 'sag'):
        h = el[ad]
        cember(f, (h[0], h[1]), 3.2, '#BFE8FF', 0.4)
    return ust(t, f)


def portal_gec(k, p, i):
    return oykü(k, p, i)


# ---- Ekran efektleri (carpma ve mermi kareleri) ----

M = (60, 55)


def e_mandala(i, n):
    """Ucan muhur hedefe carpar: buyur, parlar, kivilcimlara dagilir."""
    t, rnd = Tuval(), random.Random(i)
    q = (i + 1) / n
    if q < 0.6:
        mandala2(t, M, 12 + 32 * q / 0.6, q * 3, rnd=rnd)
    else:
        z = (q - 0.6) / 0.4
        mandala2(t, M, 44 + 4 * z, q * 3)
        for (x, y) in list(t.px):
            if rnd.random() < z * 0.85:
                del t.px[(x, y)]
        kivilcim(t, M, 50 + 10 * z, rnd, 40)
    return t


def m_mandala(i, n):
    """Mermi: ucan, donen kucuk muhur (kanvasin ortasinda)."""
    t = Tuval()
    mandala2(t, M, 30, i / n * 2, rnd=random.Random(i))
    return t


def e_kirbac(i, n):
    """Kirbac ucu: kivilcim patlamasi ve halka."""
    t, rnd = Tuval(), random.Random(i * 3)
    q = (i + 1) / n
    for r, c in ((10 + 38 * q, TR[2]), (6 + 30 * q, TR[3])):
        if q < 0.8:
            cember(t, M, r, c, 0.6 * (1 - q) + 0.25)
    kivilcim(t, M, 12 + 42 * q, rnd, 30, uzun=3)
    if q < 0.4:
        daire(t, M, 7 * (1 - q), TR[4])
    return t


def m_kivilcim(i, n):
    t = Tuval()
    rnd = random.Random(i)
    daire(t, M, 9, TR[2]); daire(t, M, 6, TR[3]); daire(t, M, 3.4, TR[4])
    kivilcim(t, M, 22, rnd, 12, uzun=6)
    return t


def e_portal(i, n):
    """Uzakta acilan portal, ortasinda muhur."""
    q = min(1, (i + 1) / 6)
    t = Tuval()
    portal(t, M, 42 * q, 44 * q, i / 12, random.Random(i), '#120A2ACC')
    if q == 1:
        mandala2(t, M, 18, i / 12)
    return t


def e_ayna(i, n):
    """Ayna boyutu yarigi: kaleydoskop gibi kirik cam."""
    t, rnd = Tuval(), random.Random(5)
    q = min(1, (i + 1) / (n * 0.6))
    for j in range(16):
        a = j / 16 + rnd.uniform(-0.02, 0.02)
        r = 48 * q * rnd.uniform(0.7, 1)
        b = (M[0] + r * cos(a), M[1] + r * sin(a))
        t.cizgi(M, b, '#DFF4FF' if j % 2 else '#9FD4FF')
        for h in (0.35, 0.65, 0.9):
            if h * r > 4:
                c = (M[0] + h * r * cos(a + 1 / 16), M[1] + h * r * sin(a + 1 / 16))
                t.cizgi((M[0] + h * r * cos(a), M[1] + h * r * sin(a)), c, '#BFE8FF')
    for j in range(8):  # yansiyan paneller
        a = j / 8 + i / 40
        for z in range(3):
            r = (14 + z * 11) * q
            c = [(M[0] + r * cos(a + d), M[1] + r * sin(a + d)) for d in (0, 0.04, 0.08)]
            poli(t, Eksen(0, 0), [M if z == 0 else c[0], c[1], c[2]], '#7FB8E833')
    return t


def e_zaman(i, n):
    """Zaman tasi: yesil halkalar acilir ve doner."""
    t = Tuval()
    q = min(1, (i + 1) / 6)
    for j in range(3):
        zaman(t, M, 44 * q * (1 - j * 0.22), i / 12 * (1 if j % 2 else -1), basik=0.32 + j * 0.25, aci=20 * j - 20)
    daire(t, M, 4 * q, ZUMRUT[3]); daire(t, M, 2 * q, ZUMRUT[4])
    return t


def m_yesil(i, n):
    t = Tuval()
    daire(t, M, 8, ZUMRUT[2]); daire(t, M, 5, ZUMRUT[3]); daire(t, M, 2.6, ZUMRUT[4])
    zaman(t, M, 14, i / n, basik=0.4)
    return t


def e_muhur(i, n):
    """Vishanti muhru: buyuk, beyaz-altin kalkan."""
    t = Tuval()
    q = min(1, (i + 1) / 5)
    A = ['#7A3E12', '#B06A18', '#F6C545', '#FFF4C0', '#FFFFFF']
    mandala2(t, M, 46 * q, i / 14, rampa=A)
    for j in range(3):
        a = j / 3 + i / 30
        c = [(M[0] + 30 * q * cos(a + z / 3), M[1] + 30 * q * sin(a + z / 3)) for z in range(3)]
        for z in range(3):
            t.cizgi(c[z], c[(z + 1) % 3], A[3])
    return t


def durumlar(k):
    # (kare sayisi, ms, dongu, fonksiyon(k, p, i))
    return {
        'thinking': (16, 150, True, dusun),
        'tool_running': (16, 80, True, guc),
        'tool_failure': (12, 85, True, hata),
        'done': (16, 85, False, bitti),
        'asleep': (16, 190, True, uyu),
        'question': (12, 95, True, lambda k, p, i: soru(k, p, i, '?')),
        'permission': (12, 95, True, lambda k, p, i: soru(k, p, i, '!')),
        'subagent_running': (14, 100, True, astral),
        'gag-guc': (32, 80, False, lambda k, p, i: guc(k, p * 2 % 1, i % 16)),
        'gag-pelerin': (44, 85, False, pelerin_gag),
        'gag-elma': (40, 90, False, elma),
        'gag-astral': (32, 90, False, lambda k, p, i: astral(k, p, i, tek=True)),
        'gag-kollar': (28, 80, False, kollar),
        'gag-ayna': (30, 80, False, ayna),
        'atis': (9, 60, False, lambda k, p, i: atis(k, p, i)[0]),
        'efekt': (12, 70, False, lambda k, p, i: e_portal(i, 12)),
        'efekt-1': (13, 70, False, lambda k, p, i: e_mandala(i, 13)),
        'mermi-1': (8, 60, True, lambda k, p, i: m_mandala(i, 8)),
        'efekt-2': (11, 65, False, lambda k, p, i: e_kirbac(i, 11)),
        'efekt-4': (14, 70, False, lambda k, p, i: e_ayna(i, 14)),
        'efekt-5': (12, 75, True, lambda k, p, i: e_zaman(i, 12)),
        'mermi-5': (6, 70, True, lambda k, p, i: m_yesil(i, 6)),
        'efekt-6': (12, 70, False, lambda k, p, i: e_muhur(i, 12)),
        'mermi-3': (6, 60, True, lambda k, p, i: m_kivilcim(i, 6)),
    }


def yardimcilar(k):
    """Alt ajanlar: uc astral Strange, havada bagdas kurmus ya da buyu yapan."""
    def yap(j, p):
        n = sin(p)
        if j == 0:
            f = figur(k, y=78 + 2 * n, goz='kapali', sol_ayak=(6, 5), sag_ayak=(-6, 6), sol_el=(-14, -1), sag_el=(14, -1), sol_tur='acik', sag_tur='acik', pelerinsiz=True, s=1)[0]
        elif j == 1:
            f, el = figur(k, y=78 + 2 * n, goz='kisik', sol_el=(-20, -14), sag_el=(20, -14), sol_tur='acik', sag_tur='acik', on=('sol', 'sag'), pelerinsiz=True, s=1)
        else:
            f = figur(k, y=76 + 2 * n, goz='acik', sag_el=(22, -22), sag_tur='acik', sag_dirsek=1, on=('sag',), sol_ayak=(-3, 15), sag_ayak=(3, 15), pelerinsiz=True, s=1)[0]
        hayalet(f, (255, 226, 160), 0.6, 0xB0, serit=int(p * 12))
        if j == 1:
            for ad in ('sol', 'sag'):
                mandala2(f, (el[ad][0], el[ad][1]), 7, p * (1 if ad == 'sag' else -1))
        return f
    return [lambda p, j=j: yap(j, p) for j in range(3)]


def bilgi(k, durum):
    el = atis(k, 1.0)[1]['sag']
    elk = [round(el[0] / W, 3), round(el[1] / H, 3)]
    atis_ = dict(poz='atis', birakma=0.36, el=elk)
    ATES = '#FFB040'
    return dict(
        isinlanma='efekt',
        etiketYardimci='Astral kopyalar',
        etiketler={'gag-pelerin': 'Pelerin kaçıyor', 'gag-elma': 'Zamanla elma', 'gag-astral': 'Astral beden', 'gag-kollar': 'Çok kollu büyü',
                   'gag-ayna': 'Ayna boyutu', 'gag-oyku': 'Portaldan geçiş', 'gag-guc': 'Büyü kalkanı', 'gag-dans': 'Dans ediyor'},
        efektler=[
            dict(ad='efekt-1', mermi='mermi-1', mermiBoy=0.45, hiz=900, yay=0.6, replik=['Al bakalım!', 'Mühür yolda!', 'Yakala!'], **atis_),
            dict(ad='efekt-2', iz=dict(renk=ATES, ic='#FFF0B0', kalin=3.5, tur='dalga', parilti=True, kalis=0.5), hiz=1800, boy=1.4, replik=['Kırbaç!', 'Şak!', 'Uzansın!'], **atis_),
            dict(ad='efekt', mermi='mermi-3', mermiBoy=0.3, hiz=1300, yay=0.3, boy=1.8, sure=4.0, replik=['Kapı açılıyor…', 'Portal!', 'Oraya bir kapı.'], **atis_),
            dict(ad='efekt-4', iz=dict(renk='#BFE8FF', kalin=1.5, parilti=True, kalis=0.3), hiz=2600, boy=2.2, poz='tool_running', birakma=0.2, el=elk,
                 replik=['Ayna boyutu!', 'Gerçeklik katlanıyor', 'Burada kimse zarar görmez']),
            dict(ad='efekt-5', mermi='mermi-5', mermiBoy=0.35, hiz=1000, yay=0.4, sure=3.6, replik=['Zaman, dur.', 'Geri sar…', 'Agamotto!'], **atis_),
            dict(ad='efekt-6', hedef='yakin', boy=1.8, poz='tool_running', birakma=0.15, el=elk, replik=['Vishanti, koru!', 'Kalkan!', 'Mühür kapandı']),
        ],
        replik=dict(
            done=['On dört milyon ihtimalden birini bulduk', 'Tamamlandı. Tahmin ettiğim gibi.', 'Büyü tuttu.', 'Bitti. Sanctum gururlu.', 'Kusursuz bir ameliyat gibi',
                  'Zamanı boşa harcamadık', 'Sonuç: tam başarı', 'İşte buna sanat denir'],
            question=['Bir sorum var. Zaman kısıtlı.', 'Cevabını bilmem gereken bir şey var', 'Kararı sen ver, ben uygularım', 'İki yol görüyorum. Hangisi?',
                      'Tek bir soru, sonra devam'],
            permission=['Bu kapıyı açmam için izin ver', 'Bu büyü onay ister', 'Kuralları çiğnemem. İzin?', 'Vahşi büyüye izin ver…', 'Tek bir onay, sonra portal'],
            tool_failure=['Zamanı geri saralım…', 'Bu büyü ters tepti', 'Hmm. Ellerim titredi.', 'Bir ihtimal daha denerim', 'Sorun yok, Agamotto var',
                          'Bunu kitapta okumamıştım'],
            auth_success=["Sanctum'a hoş geldin", 'Kapılar açık', 'Doktor Strange, hizmetinde', 'Kamar-Taj selamlar', 'Yine buradayız'],
            subagent_running=['Astral bedenim işte', 'Kopyalarım hallediyor', 'Birden çok yerdeyim', 'Ruhum biraz dışarıda', 'Astral düzlemde çalışıyoruz'],
            thinking=['Olasılıklara bakıyorum…', 'Sessizlik lütfen, meditasyon', 'Geleceği tarıyorum', 'Zihin açık, ego kapalı', 'Bir yol var… bekle'],
            tiklama=['Doktor Strange. Doktor.', 'Pelerine dikkat!', 'Ellerime dokunma', 'Usta Strange, lütfen', 'Bir büyü daha mı?', 'Bu bir portal değil, benim'],
            tutma=['Pelerin, yardım et!', 'Yerçekimi bir öneridir', 'Beni bırak, uçabiliyorum', 'Astral olarak buradayım zaten', 'Hey! Büyü yapıyorum!'],
            efekt=['Portal açılıyor!', 'Büyü!', 'Mühür!'],
            bosta=['Wong bir çay yapsa…', 'Pelerinim yine somurtuyor', 'Bu Sanctum çok sessiz', 'Bir büyü kitabı okusam mı?', 'Zamanı izlemek yorucu',
                   'Ellerim bugün iyi', 'Çoklu evren sakin… şimdilik', 'Kimse portal kapatmayı bilmiyor'],
            **{'gag-pelerin': ['Pelerin! Geri gel!', 'Yine kendi kafasına göre…'], 'gag-elma': ['Bir ısırık… ve geri.', 'Zaman taşı da işe yarar'],
               'gag-astral': ['Biraz dışarı çıkıyorum', 'Bedenime göz kulak ol'], 'gag-kollar': ['Daha çok ele ihtiyacım var', 'Çok kollu büyü!'],
               'gag-ayna': ['Ayna boyutuna hoş geldin', 'Burada fizik bana uyar'], 'gag-oyku': ['Kısa yoldan gideyim', 'Kapı açık'],
               'gag-guc': ['Kalkan!', 'Daireler dönsün'], 'gag-dans': ['Büyücüler de dans eder']},
        ),
    )
