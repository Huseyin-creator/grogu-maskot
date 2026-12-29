"""Spider-Man: figur() tek bir pozu cizer. Calistirinca poz sayfasini uretir."""
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw
from pikselkit import Tuval, Eksen, alan, ton, kapsul, ik, poligon_ici, W, H, ZEMIN

KIRMIZI = ['#7E1220', '#B31B2B', '#DB2B37', '#F2585A']
MAVI = ['#16245C', '#23398C', '#3154B8', '#5480DE']
KONTUR, AGCIZGI, SIYAH = '#1A1024', '#8E1526', '#15101C'
AG, AGGOLGE = '#F4F8FF', '#B9C8E0'
GOZ, GOZGOLGE = '#FFFFFF', '#CBD8EA'

GOZLER = {
    'acik': [(-2.2, 5.2), (-3.6, 0), (-7.5, -4.6), (-13.6, -6.2), (-14.6, -1), (-12.4, 4), (-7, 7)],
    'genis': [(-1.8, 6.4), (-3, -1), (-7, -7), (-13.6, -8.4), (-15.2, -1), (-13, 5.4), (-7, 8.6)],
    'kisik': [(-2.2, 5), (-6.6, 1), (-13.8, -1.6), (-14.4, 1), (-12, 4.2), (-7, 6.2)],
    'uzgun': [(-2.2, -1), (-7, -1.6), (-13.8, 2.4), (-13.4, 5.4), (-9, 7), (-4, 5.6)],
}


def kafa(t, e, goz, bakis):
    """36x33'luk kafa; ag cizgileri burun kokunden yayilir."""
    def boya(u, v, lx, ly):
        yari = 17.5 * math.sqrt(max(0, 1 - (v / 16.5) ** 2)) if v < 0 else 17.5 * (max(0, 1 - (v / 16.5) ** 2.3)) ** 0.62
        if abs(v) > 16.4 or abs(u) > yari:
            return None
        isik = (u / 17.5) * lx + (v / 16.5) * ly
        du, dv = u - bakis * 0.5, v - 3
        r, aci = math.hypot(du, dv), math.atan2(dv, du)
        dilim = 2 * math.pi / 12
        k = (aci / dilim + 0.5) % 1
        if r > 2.5 and abs(k - 0.5) * dilim * r < 0.52:
            return AGCIZGI if isik > -0.55 else KIRMIZI[0]
        kavis = r * (1 + 0.16 * (1 - abs(2 * ((aci / dilim + 0.5) % 1) - 1)) - 0.08)  # halkalar ice dogru sarkar
        if any(abs(kavis - h) < 0.5 for h in (5.5, 10.5, 15.5, 20)):
            return AGCIZGI if isik > -0.55 else KIRMIZI[0]
        return ton(KIRMIZI, isik)
    t.parca(alan(e, 19, boya), KONTUR)

    def gozboya(u, v, lx, ly):
        for yon in (1, -1):
            a, b = (u - bakis) * yon, v
            if goz in ('kapali', 'mutlu'):
                if -14.6 < a < -2.2:
                    yay = math.sin((a + 2.2) / 12.4 * -math.pi)
                    m = abs(b - (0.5 + 3 * yay if goz == 'kapali' else 4 - 5.5 * yay))
                    if m < 2.5:
                        return GOZ if m < 1.1 and -13.4 < a < -3.4 else SIYAH
                continue
            p = GOZLER[goz]
            if poligon_ici(a, b, p):
                return GOZGOLGE if b > (3.6 if goz != 'genis' else 5) else GOZ
            if any(poligon_ici(a + i, b + j, p) for i, j in ((1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5), (1, 1), (-1, -1), (1, -1), (-1, 1))):
                return SIYAH
        return None
    t.parca(alan(e, 18, gozboya))


def govde(t, e):
    def boya(u, v, lx, ly):
        if not -15 <= v <= 2.5:
            return None
        yari = 9.6 if v < -9 else 7.4 + (-v / 9) * 2.0 if v < -2 else 7.6
        if v < -13.5:
            yari -= 1.6
        if abs(u) > yari:
            return None
        isik = u / 10 * lx + (v + 6) / 11 * ly
        if v > -2.6 and v < -0.4:
            return ton(KIRMIZI, isik)
        kirmizi = abs(u) < (6.6 if v < -9 else 4.6 + max(0, -v - 5) * 0.4) and v < -0.4
        if not kirmizi:
            return ton(MAVI, isik)
        iu, iv = round(abs(u)), round(v)
        if (iu, iv) in {(0, -10), (0, -9), (0, -8), (0, -7), (1, -8), (1, -9), (2, -10), (3, -11), (2, -7), (3, -6), (3, -9), (2, -6)}:
            return SIYAH
        return ton(KIRMIZI, isik)
    t.parca(alan(e, 17, boya), KONTUR)


def el(t, p, yon, tur):
    """tur: yumruk | thwip (ag atma isareti) | acik"""
    t.parca(kapsul(p, p, 3.3, 3.3, KIRMIZI), KONTUR)
    if tur == 'yumruk':
        return
    n = math.hypot(*yon) or 1
    dx, dy = yon[0] / n, yon[1] / n
    for k in ((-1, 1) if tur == 'thwip' else (-1, 0, 1)):
        a = (p[0] + dx * 2.6 - dy * 2.3 * k, p[1] + dy * 2.6 + dx * 2.3 * k)
        b = (a[0] + dx * 2.6 - dy * 0.7 * k, a[1] + dy * 2.6 + dx * 0.7 * k)
        t.parca(kapsul(a, b, 1.0, 0.8, KIRMIZI[1:] + KIRMIZI[-1:]), KONTUR)
    t.parca(kapsul(p, p, 3.0, 3.0, KIRMIZI))


def figur(t=None, x=59.0, y=83.0, aci=0, kafa_aci=0, kafa_dx=0, kafa_dy=0, goz='acik', bakis=0,
          sol_el=(-14, -1), sag_el=(14, -1), sol_ayak=(-6, 11), sag_ayak=(6, 11), sol_tur='yumruk', sag_tur='yumruk',
          sol_dirsek=1, sag_dirsek=-1, sol_diz=1, sag_diz=-1, on=(), ayak_yon=(-1, 1), kol_boy=8.5):
    """Kalca (x, y)'de. El ve ayak hedefleri kalcaya gore yerel koordinattadir.
    on: kafanin onunde cizilecek kollar ('sol', 'sag')."""
    t = t or Tuval()
    g = Eksen(x, y, aci)
    for kok, hedef, diz, yon in (((-4, 1), sol_ayak, sol_diz, ayak_yon[0]), ((4, 1), sag_ayak, sag_diz, ayak_yon[1])):
        k = g.dunya(*kok)
        d, a = ik(k, g.dunya(*hedef), 7.2, 7.2, diz)
        t.parca(kapsul(k, d, 4.1, 3.6, MAVI), KONTUR)
        t.parca(kapsul(d, a, 3.5, 3.3, KIRMIZI), KONTUR)
        uc = (a[0] + g.c * yon * 2.6, a[1] + g.s * yon * 2.6)
        t.parca(kapsul(a, uc, 3.0, 2.5, KIRMIZI), KONTUR)
        t.parca(kapsul(d, a, 3.3, 3.1, KIRMIZI))
    govde(t, g)

    def kol(ad):
        s = -1 if ad == 'sol' else 1
        hedef, tur, dirsek = (sol_el, sol_tur, sol_dirsek) if s < 0 else (sag_el, sag_tur, sag_dirsek)
        o = g.dunya(9.2 * s, -11.5)
        d, h = ik(o, g.dunya(*hedef), kol_boy, kol_boy, dirsek)
        t.parca(kapsul(o, d, 3.6, 3.0, MAVI), KONTUR)
        t.parca(kapsul(o, o, 3.4, 3.4, KIRMIZI))
        t.parca(kapsul(d, h, 3.0, 2.8, KIRMIZI), KONTUR)
        el(t, h, (h[0] - d[0], h[1] - d[1]), tur)
        return h
    eller = {ad: kol(ad) for ad in ('sol', 'sag') if ad not in on}
    kx, ky = g.dunya(kafa_dx, -29 + kafa_dy)
    kafa(t, Eksen(kx, ky, aci + kafa_aci), goz, bakis)
    eller.update({ad: kol(ad) for ad in ('sol', 'sag') if ad in on})
    return t, eller


def ip(t, a, b):
    """Iki renkli, burgulu ag ipi."""
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1))
    for i in range(n + 1):
        px, py = round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)
        t.koy(px, py, AG)
        t.koy(px + 1, py, AG if i % 4 == 0 else AGGOLGE)


def orumcek(t, x, y, faz=0, tavan=0):
    """Alt ajan yardimcisi: ipten sarkan kucuk orumcek."""
    x, y = round(x), round(y)
    t.cizgi((x, tavan), (x, y - 4), AGGOLGE)
    for s in (-1, 1):
        for i, (dx, dy) in enumerate(((7, -5), (8, -1), (8, 3), (6, 7))):
            k = (dx, dy + (1 if (i + faz) % 2 else 0))
            t.cizgi((x + 2 * s, y + i - 1), (x + (k[0] - 2) * s, y + k[1] - 2), KONTUR)
            t.cizgi((x + (k[0] - 2) * s, y + k[1] - 2), (x + k[0] * s, y + k[1]), KONTUR)
    t.parca(kapsul((x, y), (x, y), 4.3, 4.3, KIRMIZI), KONTUR)
    for s in (-2, 2):
        for i, j in ((0, -1), (0, 0), (0, 1), (1 if s > 0 else -1, -1), (1 if s > 0 else -1, 0)):
            t.koy(x + s + i, y + j, GOZ)
    t.koy(x, y + 3, AGCIZGI)


Z = ['####', '..#.', '.#..', '####']


def pozlar():
    p = []
    p.append(('Durus', figur()[0]))
    p.append(('Yurume', figur(y=82.6, aci=5, bakis=2, sol_el=(-9, -1), sag_el=(12, -5), sol_ayak=(-9, 8), sag_ayak=(8, 11.6), sol_diz=-1, sag_diz=-1, ayak_yon=(1, 1))[0]))
    t = Tuval()
    f, eller = figur(Tuval(), x=50, y=74, aci=28, kafa_aci=-14, bakis=2, goz='genis', sag_el=(23, -34), sag_dirsek=1, kol_boy=12.5, sag_tur='yumruk',
                     sol_el=(-17, -6), sol_tur='thwip', sol_ayak=(-5, 11), sag_ayak=(8, 6), sag_diz=-1, sol_diz=1, ayak_yon=(-1, 1))
    hx, hy = eller['sag']
    ip(t, (hx + 6, 0), (hx, hy))
    t.px.update(f.px)
    p.append(('Agda sallanma', t))
    t = Tuval()
    ip(t, (59, 0), (59, 74))
    f, _ = figur(Tuval(), x=59, y=30, aci=180, goz='kisik', bakis=1, sol_ayak=(-1.5, 6.5), sag_ayak=(1.5, 6.5), sol_diz=1, sag_diz=-1, ayak_yon=(1, -1),
                 sag_el=(9, -17), sag_dirsek=-1, on=('sag',), sol_el=(5, -6), sol_dirsek=-1, kafa_aci=8)
    t.px.update(f.px)
    p.append(('Dusunme (bas asagi)', t))
    t, _ = figur(goz='uzgun', kafa_dy=2, kafa_aci=-7, sol_el=(-20, -33), sag_el=(18, -35), kol_boy=12, sol_dirsek=-1, sag_dirsek=1, on=('sol', 'sag'), sol_ayak=(-8, 11), sag_ayak=(8, 11))
    for a in (-60, -30, 0, 30, 60):
        c, s = math.sin(math.radians(a)), -math.cos(math.radians(a))
        orta = (0, 0) if a % 60 else (1, 0)
        t.cizgi((59 + c * 23, 57 + s * 23), (59 + c * 26 + orta[0], 57 + s * 26), '#FFD84A')
        t.cizgi((59 + c * 26 + orta[0], 57 + s * 26), (59 + c * 30, 57 + s * 30), '#FFD84A')
    p.append(('Hata (orumcek hissi)', t))
    t = Tuval()
    ip(t, (4, 52), (18, 80)); ip(t, (115, 52), (101, 80))
    f, _ = figur(Tuval(), x=74, y=82, aci=-78, goz='kapali', kafa_aci=62, kafa_dx=2, sol_el=(-6, -9), sag_el=(5, -8), sol_ayak=(-3, 13), sag_ayak=(3, 13), sol_dirsek=1, sag_dirsek=1)
    t.px.update(f.px)
    for i in range(6):
        t.cizgi((18, 80), (101, 80), AG if i % 2 == 0 else AGGOLGE, sarkma=9 + i * 2.1)
    for i in range(10):
        a = 24 + i * 8
        k = (a - 18) / 83
        s = 4 * k * (1 - k)
        t.cizgi((a, 80 + 9 * s), (a + (3 if i % 2 else -3), 80 + 19.5 * s), AG)
    t.desen(30, 48, Z, {'#': '#8FA6D8'}); t.desen(22, 38, Z, {'#': '#B9C8E0'})
    p.append(('Uyku (ag hamak)', t))
    f, eller = figur(Tuval(), x=48, aci=-4, kafa_aci=4, bakis=2, goz='kisik', sag_el=(26, -12), sag_dirsek=-1, sag_tur='thwip', on=('sag',), sol_el=(-13, -3), sol_ayak=(-9, 11), sag_ayak=(8, 10.5))
    hx, hy = eller['sag']
    ip(f, (hx + 7, hy - 1), (119, hy - 12))
    p.append(('Ag atma (thwip)', f))
    f, _ = figur(Tuval(), y=88.5, kafa_dy=3, goz='genis', sol_ayak=(-14, 6), sag_ayak=(14, 6), sol_el=(-3, 4), sag_el=(24, -25), kol_boy=10.5, sag_dirsek=1, sag_tur='acik', sol_dirsek=1)
    p.append(('Izin / soru', f))
    t = Tuval()
    orumcek(t, 28, 44); orumcek(t, 60, 68, 1); orumcek(t, 92, 34)
    p.append(('Alt ajanlar (3)', t))
    return p


def sayfa(yol):
    kok = Path(__file__).resolve().parent.parent
    hucreler = [('Mevcut Grogu (olcu)', Image.open(kok / 'grogu/overlay-frames/idle/00.png').convert('RGBA'))]
    hucreler += [(ad, t.resim()) for ad, t in pozlar()]
    s = Image.new('RGBA', (5 * 240, 2 * 240), (233, 236, 228, 255))
    k = ImageDraw.Draw(s)
    for i, (ad, im) in enumerate(hucreler):
        x, y = i % 5 * 240, i // 5 * 240
        if (i % 5 + i // 5) % 2:
            k.rectangle((x, y, x + 239, y + 239), fill=(214, 220, 226, 255))
        s.alpha_composite(im, (x, y))
        k.text((x + 6, y + 223), ad, fill=(30, 34, 26, 255))
    s.save(yol)


if __name__ == '__main__':
    yol = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).parent / 'onizleme' / 'spiderman-pozlar.png')
    sayfa(yol)
    print(yol)
