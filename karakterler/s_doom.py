"""Doctor Doom: ozel sahneler, ekran efektleri ve sozler (uret.py okur)."""
from uret import *
from efektkit import hayalet, kaydir, kivilcim, mandala as mandala2, ZUMRUT
from efektkit import ustune as ust

YB = ['#0A4A22', '#1F9A44', '#3EDC66', '#A8FFB8', '#F0FFF0']
MET = KADRO['doom'].MET


def poz(k, **kw):
    return figur(k, **kw)


def simsek2(t, a, b, rnd, kol=7, genlik=3.0):
    simsek(t, a, b, YB[1], YB[4], rnd, kol, genlik)


def rune(t, m, r, p, rnd=None):
    """Doom'un yesil buyu dairesi: besgen yildiz, rune halkasi."""
    cember(t, m, r, YB[1], 0.7); cember(t, m, r * 0.86, YB[2], 0.35); cember(t, m, r * 0.42, YB[2], 0.4)
    c = [(m[0] + r * 0.86 * cos(z / 5 + p / 8), m[1] + r * 0.86 * sin(z / 5 + p / 8)) for z in range(5)]
    for z in range(5):
        t.cizgi(c[z], c[(z + 2) % 5], YB[2], kalin=2)
    for j in range(12):
        a = j / 12 - p / 6
        t.koy(m[0] + r * 0.93 * cos(a), m[1] + r * 0.93 * sin(a), YB[4])


def bekle(k, p, i):
    """Elleri kemerinde, hukumdar durusu; pelerin agir agir dalgalanir."""
    n = 0.5 - 0.5 * cos(p)
    return poz(k, goz='kisik' if 6 <= i <= 8 else 'acik', kafa_dy=0.5 * n, sol_el=(-9, -2), sag_el=(9, -2), sol_dirsek=1, sag_dirsek=-1, faz=p, ruzgar=1.4 * sin(p))[0]


def dusun(k, p, i):
    """Cenesini eldivenine dayar; havada yesil rune yazilari doner."""
    n = sin(p)
    f, el = poz(k, goz='kisik', bakis=(1.4, -1.4), kafa_aci=4, sag_el=(4.4, -16), on=('sag',), sol_el=(4, -4), sol_dirsek=-1, faz=p, ruzgar=n)
    rnd = random.Random(3)
    for j in range(8):
        a = j / 8 + p / 3
        x, y = 59.5 + 30 * cos(a), 34 + 8 * sin(a)
        g = rnd.choice([['#.#', '.#.', '#.#'], ['###', '#..', '###'], ['#.#', '###', '#.#'], ['.#.', '###', '.#.']])
        t = f
        t.desen(x, y, g, YB[2] if sin(a) > 0 else YB[1], 0.7)
    return f


def guc(k, p, i):
    """Iki eldiven arasinda yesil simsek."""
    rnd = random.Random(i * 7 + 1)
    n = sin(p)
    f, el = poz(k, goz='kisik', sol_el=(-19, -16 - n), sag_el=(19, -16 + n), sol_tur='acik', sag_tur='acik', on=('sol', 'sag'), sol_dirsek=-1, sag_dirsek=1, ruzgar=3 * n, kalk=4,
                pelerin_gen=17, faz=p)
    for ad in ('sol', 'sag'):
        h = el[ad]
        r = 3.4 + 0.7 * (i % 2)
        m = (h[0] + h[2] * 4, h[1] + h[3] * 4)
        daire(f, m, r, YB[1]); daire(f, m, r * 0.68, YB[2]); daire(f, m, r * 0.35, YB[4])
        for j in range(3):
            a = rnd.random()
            simsek2(f, m, (m[0] + 13 * cos(a), m[1] - abs(11 * sin(a))), rnd, 5, 2)
    a, b = el['sol'], el['sag']
    simsek2(f, (a[0] + a[2] * 4, a[1] + a[3] * 4), (b[0] + b[2] * 4, b[1] + b[3] * 4), rnd, 8, 3)
    return f


def atis(k, q, i=0):
    """Eldiveni one uzatir, simsegi/kureyi firlatir (q=0.55)."""
    z = min(1, q / 0.5)
    rnd = random.Random(i)
    f, el = poz(k, x=56, goz='kisik', bakis=(2.4, 0), aci=-3 * z, sag_el=(8 + 18 * z, -10 - 5 * z), sag_tur='acik', on=('sag',), sol_el=(-14, -8), sol_tur='yumruk',
                sol_ayak=(-8, 17), sag_ayak=(7, 17), ruzgar=-5 * z, kalk=3 * z, faz=q)
    h = el['sag']
    m = (h[0] + h[2] * 3.5, h[1] + h[3] * 3.5)
    if q < 0.6:
        r = 1.4 + 3 * z
        daire(f, m, r, YB[1]); daire(f, m, r * 0.66, YB[2]); daire(f, m, r * 0.34, YB[4])
        if i % 2:
            simsek2(f, m, (m[0] + 6, m[1] - 6), rnd, 3, 1.4)
    return f, el


def hata(k, p, i):
    """Yumruklarini kaldirip kukrer: RICHARDS! Etrafinda kirik yesil simsekler."""
    rnd = random.Random(i)
    d = 0.7 * (1 if i % 2 else -1)
    f, el = poz(k, x=59.5 + d, goz='kisik', kafa_aci=-6, sol_el=(-16, -28), sag_el=(16, -28), sol_dirsek=-1, sag_dirsek=1, on=('sol', 'sag'), ruzgar=5 * sin(p * 2), kalk=6, faz=p)
    for ad in ('sol', 'sag'):
        h = el[ad]
        for j in range(2):
            a = rnd.random()
            simsek2(f, (h[0], h[1]), (h[0] + 14 * cos(a), h[1] - abs(14 * sin(a))), rnd, 5, 2.4)
    yazi(f, 90, 26 + sin(p), '!', YB[2], 1.6, k.kontur)
    return f


def bitti(k, p, i):
    """Kollar acik zafer; yerden iki yesil alev sutunu yukselir."""
    rnd = random.Random(i)
    q = min(1, p * 2)
    t = Tuval()
    for s in (-1, 1):
        x = 59.5 + 34 * s
        for j in range(10):
            y = 98 - j * 7 * q
            r = 4.5 - j * 0.35 + rnd.uniform(-0.6, 0.6)
            daire(t, (x + rnd.uniform(-1.5, 1.5), y), max(0.6, r), YB[1 + j % 3])
    f = poz(k, goz='kisik', kafa_aci=-4, sol_el=(-24, -22), sag_el=(24, -22), sol_tur='acik', sag_tur='acik', sol_dirsek=-1, sag_dirsek=1, ruzgar=4 * sin(p * 3), kalk=8 * q,
            pelerin_gen=14 + 6 * q, faz=p)[0]
    return ust(t, f)


def taht(t, k):
    M = MET
    poli(t, Eksen(0, 0), [(38, 98), (38, 40), (43, 30), (50, 34), (59.5, 24), (69, 34), (76, 30), (81, 40), (81, 98)], M, k.kontur)
    poli(t, Eksen(0, 0), [(43, 90), (43, 42), (59.5, 32), (76, 42), (76, 90)], ['#123A22', '#1A4A2C', '#235E38', '#2E7246', '#3E8C58'], k.kontur)
    for s_ in (-1, 1):
        kapsul(t, (59.5 + 20 * s_, 78), (59.5 + 20 * s_, 98), 2.6, 2.6, M, k.kontur)
    daire(t, (59.5, 30), 2.2, KADRO['doom'].ALT, k.kontur)


def uyu(k, p, i):
    """Demir tahtinda, cenesi gogsune dusmus uyur."""
    n = sin(p)
    t = Tuval()
    taht(t, k)
    f = poz(k, y=90, goz='kapali', kafa_aci=6 + n, kafa_dy=2.6 + 0.6 * n, sol_ayak=(-10, 4), sag_ayak=(10, 4), sol_el=(-15, -1), sag_el=(15, -1), kalk=10, pelerin_gen=16, faz=p)[0]
    ust(t, f)
    for j in range(3):
        q = (p + j / 3) % 1
        yazi(t, 80 + 12 * q + 2 * sin(q), 44 - 24 * q, 'Z', YB[2] if q < 0.75 else YB[2] + '77', 0.5 + q * 0.9)
    return t


def taht_gag(k, p, i):
    """Tahtina oturur, parmaklarini kolcaga vurur."""
    t = Tuval()
    taht(t, k)
    f = poz(k, y=90, goz='kisik', bakis=(1.6, 0), kafa_aci=2, sol_ayak=(-10, 4), sag_ayak=(10, 4), sol_el=(-15, -1), sag_el=(15, -2 + (1 if i % 4 < 2 else 0)), kalk=10,
            pelerin_gen=16, faz=p)[0]
    return ust(t, f)


def soru(k, p, i, ch):
    """Parmagini dogrultur; havada yesil soru/unlem."""
    n = sin(p)
    f, el = poz(k, goz='kisik' if ch == '?' else 'genis', bakis=(2, -1), sag_el=(24, -16), sag_tur='acik', on=('sag',), sol_el=(-9, -2), sol_dirsek=1, faz=p, ruzgar=n)
    h = el['sag']
    yazi(f, h[0] - 2, h[1] - 20 + n, ch, YB[2], 1.8, k.kontur)
    return f


def emir(k, p, i):
    """Doombot'lara emir verir: kolunu ileri uzatir, rune parlar."""
    n = sin(p)
    f, el = poz(k, goz='kisik', bakis=(2.4, -1), sag_el=(24, -18 + n), sag_tur='acik', on=('sag',), sol_el=(-9, -2), sol_dirsek=1, faz=p, ruzgar=-2)
    h = el['sag']
    rune(f, (h[0] + 6, h[1] - 6), 5 + 0.6 * n, p)
    return f


def gelis(k, p, i):
    """Yerdeki rune dairesinden yukselir."""
    q = min(1, p * 1.3)
    t = Tuval()
    rune_t = Tuval()
    rune(rune_t, (60, 0), 26, p * 2)
    for (x, y), c in rune_t.px.items():  # yerde yatik daire
        t.px[(x, 196 + (y - 0) // 3)] = c
    f = poz(k, goz='kisik', sol_el=(-9, -2), sag_el=(9, -2), sol_dirsek=1, sag_dirsek=-1, faz=p)[0]
    kes = 98 - 74 * q
    for (x, y), c in f.px.items():
        if y / 2 > kes:
            t.px[(x, y - int(0 * q))] = c
    return t


def kalkan(k, p, i):
    """Kuvvet alani kubbesi; vurulan yerde dalgalanir."""
    q = min(1, p * 3) if p < 0.8 else (1 - p) * 5
    f, el = poz(k, goz='kisik', sol_el=(-18, -14), sag_el=(18, -14), sol_tur='acik', sag_tur='acik', on=('sol', 'sag'), sol_dirsek=-1, sag_dirsek=1, faz=p, ruzgar=2 * sin(p))
    e = Eksen(59.5, 64)
    r = 38 * q

    def kub(u, v):
        d = math.hypot(u, v * 1.15)
        if r - 1.2 < d < r:
            return YB[2]
        if d < r and (int(u + v * 0.5 + i) % 9 == 0) and abs(u * 0.3 - v) % 5 < 0.5:
            return YB[3] + '66'
        return None
    t = Tuval()
    t.parca(alan(t, e, 44, kub))
    return ust(f, t)


def kitap(k, p, i):
    """Buyu kitabini okur; sayfalardan rune harfleri yukselir."""
    rnd = random.Random(i)
    f, el = poz(k, goz='kisik', bakis=(0, 2), kafa_aci=8, kafa_dy=1, sol_el=(-5, -8), sag_el=(5, -8), sol_tur='acik', sag_tur='acik', on=('sol', 'sag'), faz=p)
    m = ((el['sol'][0] + el['sag'][0]) / 2, el['sol'][1] - 2)
    poli(f, Eksen(0, 0), [(m[0] - 8, m[1] - 3), (m[0], m[1] - 1.5), (m[0] + 8, m[1] - 3), (m[0] + 8, m[1] + 3), (m[0], m[1] + 4), (m[0] - 8, m[1] + 3)], ['#3E2210', '#6E4224', '#8E5A30', '#B07A46', '#D09A60'], k.kontur)
    poli(f, Eksen(0, 0), [(m[0] - 7, m[1] - 2.4), (m[0] - 0.5, m[1] - 1), (m[0] - 0.5, m[1] + 3), (m[0] - 7, m[1] + 2)], '#EEE4C8')
    poli(f, Eksen(0, 0), [(m[0] + 0.5, m[1] - 1), (m[0] + 7, m[1] - 2.4), (m[0] + 7, m[1] + 2), (m[0] + 0.5, m[1] + 3)], '#F6EED8')
    for j in range(6):
        q = (p * 2 + j / 6) % 1
        x = m[0] + rnd.uniform(-6, 6) * (1 - q) + 10 * sin(q + j / 6) * q
        f.desen(x, m[1] - 4 - 30 * q, ['#.#', '.#.', '#.#'] if j % 2 else ['##', '#.'], YB[2] if q < 0.7 else YB[1], 0.6)
    return f


def doombot(k, p, i):
    """Yanina bir Doombot iner, selam verir, yukselip gider."""
    q = min(1, p * 2.5)
    git = max(0, (p - 0.75) / 0.25)
    t = Tuval()
    b, _ = figur(k, x=88, y=78 - 40 * (1 - q) - 50 * git, goz='kisik', sag_el=(10, -22) if 0.4 < p < 0.75 else (13, 1), sag_tur='acik', on=('sag',), faz=p)
    for (x, y), c in b.px.items():
        r, g, bb, a = rgba(c)
        t.px[(x - 20 if True else x, y)] = '#%02X%02X%02X' % (int(r * 0.75 + 40), int(g * 0.75 + 40), int(bb * 0.8 + 45))
    if q < 1 or git > 0:
        for u in (-4, 4):
            alev(t, (68 + u, 98 - 40 * (1 - q) - 50 * git + 2), 0, 1, p + u, (YB[1], YB[2], YB[4]))
    t = kaydir(t, 0, 0)
    f = poz(k, x=44, goz='kisik', bakis=(2, 0), sol_el=(-9, -2), sag_el=(20, -14) if 0.4 < p < 0.75 else (9, -2), sag_tur='acik', on=('sag',), faz=p)[0]
    return ust(f, t)


def havada(k, p, i, yerinde=False):
    n = sin(p)
    aci = 0 if yerinde else 9
    f = figur(k, y=75 + 1.4 * n, aci=aci, kafa_aci=-aci * 0.5, goz='kisik', bakis=(0, 0) if yerinde else (2.2, 0), sol_el=(-17, -3), sag_el=(17, -5), sol_tur='acik', sag_tur='acik',
              sol_ayak=(-3, 17), sag_ayak=(4, 14), ruzgar=-4 if yerinde else -13, kalk=2 if yerinde else 7, pelerin_gen=15, faz=p)[0]
    for j in range(12):
        a = j / 12 + p
        f.px.setdefault((int((59.5 + 16 * cos(a)) * 2), int((99 + 2.5 * sin(a)) * 2)), YB[3])
        f.px.setdefault((int((59.5 + 16 * cos(a)) * 2) + 1, int((99 + 2.5 * sin(a)) * 2)), YB[1])
    return f


def oyku(k, p, i):
    """Havalanip firtina cagirir: iki yana dusen simsekler."""
    rnd = random.Random(i + 3)
    h = 24 * math.sin(math.pi * p) ** 0.6
    f = havada(k, (p * 5) % 1, i, True)
    t = kaydir(f, 0, -h + 2)
    if 0.3 < p < 0.75:
        for s in (-1, 1):
            simsek(t, (59.5 + 17 * s, 48 - h), (59.5 + rnd.uniform(35, 55) * s, 98), YB[1], YB[4], rnd, 9, 4)
    return t


# ---- Efektler ----
M = (60, 55)


def e_simsek(i, n):
    t, rnd = Tuval(), random.Random(i)
    q = min(1, (i + 1) / 3)
    for j in range(7):
        a = rnd.random()
        simsek2(t, M, (M[0] + 44 * q * cos(a), M[1] + 40 * q * sin(a)), rnd, 7, 4)
    r = 14 * (1 - i / n)
    daire(t, M, r, YB[2]); daire(t, M, r * 0.6, YB[4])
    return t


def m_kure(i, n):
    t, rnd = Tuval(), random.Random(i)
    daire(t, M, 14, YB[1]); daire(t, M, 10, YB[2]); daire(t, M, 5, YB[4])
    for j in range(4):
        a = rnd.random()
        simsek2(t, M, (M[0] + 24 * cos(a), M[1] + 24 * sin(a)), rnd, 4, 3)
    return t


def e_patla(i, n):
    t, rnd = Tuval(), random.Random(i * 3)
    q = (i + 1) / n
    if q < 0.5:
        for j, c in enumerate(YB[1:]):
            daire(t, M, 44 * (q / 0.5) * (1 - j * 0.22), c)
    else:
        kivilcim(t, M, 30 + 30 * q, rnd, 34, YB, 4)
        cember(t, M, 46 * q, YB[2], 0.5)
    return t


def e_rune(i, n):
    t = Tuval()
    q = min(1, (i + 1) / 6)
    rune(t, M, 44 * q, i / 12)
    z = random.Random(i)
    for j in range(4):
        a = z.random()
        simsek2(t, M, (M[0] + 48 * q * cos(a), M[1] + 48 * q * sin(a)), z, 8, 4)
    return t


def e_dalga(i, n):
    """Kuvvet alani sok dalgasi: ic ice yesil halkalar."""
    t = Tuval()
    q = (i + 1) / n
    for j in range(3):
        r = 50 * ((q + j / 3) % 1)
        cember(t, M, r, YB[2] if j % 2 else YB[3], 0.8 * (1 - r / 50) + 0.2)
    return t


def durumlar(k):
    return {
        'idle': (16, 170, True, bekle),
        'thinking': (16, 150, True, dusun),
        'tool_running': (16, 80, True, guc),
        'tool_failure': (12, 85, True, hata),
        'done': (16, 85, False, bitti),
        'asleep': (16, 190, True, uyu),
        'question': (12, 95, True, lambda k, p, i: soru(k, p, i, '?')),
        'permission': (12, 95, True, lambda k, p, i: soru(k, p, i, '!')),
        'subagent_running': (12, 100, True, emir),
        'auth_success': (14, 90, False, gelis),
        'jump': (8, 60, True, havada),
        'gag-oyku': (48, 85, False, oyku),
        'gag-guc': (32, 80, False, lambda k, p, i: guc(k, p * 2 % 1, i % 16)),
        'gag-kalkan': (30, 80, False, kalkan),
        'gag-taht': (30, 110, False, taht_gag),
        'gag-kitap': (32, 100, False, kitap),
        'gag-doombot': (40, 85, False, doombot),
        'atis': (9, 55, False, lambda k, p, i: atis(k, p, i)[0]),
        'efekt': (12, 70, False, lambda k, p, i: e_rune(i, 12)),
        'efekt-1': (10, 60, False, lambda k, p, i: e_simsek(i, 10)),
        'efekt-2': (12, 70, False, lambda k, p, i: e_patla(i, 12)),
        'mermi-2': (6, 60, True, lambda k, p, i: m_kure(i, 6)),
        'efekt-4': (14, 70, False, lambda k, p, i: e_dalga(i, 14)),
    }


def yardimcilar(k):
    """Doombot'lar: gri-mavi Doom kopyalari, yesil iticilerle."""
    def yap(j, p):
        t = Tuval(1)
        f = figur(k, y=74 + 2 * sin(p + j / 3), goz='kisik', sol_el=(-15, 0) if j != 1 else (-18, -14), sag_el=(15, -2) if j != 2 else (22, -20), sol_tur='acik', sag_tur='acik',
                  sol_ayak=(-3.6, 17), sag_ayak=(3.6, 16), ruzgar=2 * sin(p), kalk=2, faz=p, s=1)[0]
        for (x, y), c in f.px.items():
            r, g, b, a = rgba(c)
            f.px[(x, y)] = '#%02X%02X%02X' % (int(r * 0.7 + 50), int(g * 0.7 + 50), int(b * 0.75 + 60))
        L = sum(k.bacak) / 17.6
        for u in (-4, 4):
            alev(t, (59.5 + u, 74 + 2 * sin(p + j / 3) - (L - 1) * 16.9 + 21.4), 0, 1, p + u, (YB[1], YB[2], YB[4]))
        return ust(t, f)
    return [lambda p, j=j: yap(j, p) for j in range(3)]


def bilgi(k, durum):
    el = atis(k, 1.0)[1]['sag']
    elk = [round(el[0] / W, 3), round(el[1] / H, 3)]
    at = dict(poz='atis', birakma=0.3, el=elk)
    return dict(
        etiketYardimci="Doombot'lar",
        etiketler={'gag-kalkan': 'Kuvvet kalkanı', 'gag-taht': 'Demir taht', 'gag-kitap': 'Büyü kitabı', 'gag-doombot': "Doombot çağırma", 'gag-oyku': 'Fırtına çağırma',
                   'gag-guc': 'Yeşil şimşek', 'gag-dans': 'Dans ediyor'},
        efektler=[
            dict(ad='efekt-1', iz=dict(renk='#1F9A44', ic='#F0FFF0', kalin=4, tur='zikzak', parilti=True, kalis=0.4), hiz=3500, boy=1.6, replik=['Şimşek!', 'Doom çarpar!', 'Diz çök!'], **at),
            dict(ad='efekt-2', mermi='mermi-2', mermiBoy=0.38, hiz=1000, yay=0.5, boy=1.7, replik=['Enerji küresi!', 'Al bunu!', 'Latveria adına!'], **at),
            dict(ad='efekt', iz=dict(renk='#3EDC66', kalin=1.5, parilti=True, kalis=0.3), hiz=2400, boy=2.0, poz='tool_running', birakma=0.2, el=elk,
                 replik=['Büyü dairesi!', 'Bilim ve büyü!', 'Doom her şeyi bilir']),
            dict(ad='efekt-4', hedef='yakin', boy=1.8, poz='gag-kalkan', birakma=0.5, el=elk, sure=2.6, replik=['Kalkan!', 'Doom yenilmez', 'Dokunamazsın']),
        ],
        replik=dict(
            done=['Doom başardı. Elbette.', 'Bundan şüphen mi vardı?', 'Doom asla başarısız olmaz', 'Tamamlandı. Alkış serbest.', 'Latveria gurur duyuyor',
                  'Richards bunu yapamazdı', 'Kusursuz. Doom gibi.'],
            question=['Doom sana soruyor!', 'Cevap ver, ölümlü', 'Doom bir karar bekliyor', 'Hızlı ol. Doom sabırsızdır.', 'Seçimini yap!'],
            permission=["Doom izin istemez… ama ver.", 'Onayla ve Doom devam etsin', 'Bu bir rica değil', 'İznin, Doom içindir', 'Evet de. Akıllıca olur.'],
            tool_failure=['RICHARDS!', "Bu bir Doombot'un hatası!", 'İmkansız!', 'Doom bunu affetmez', 'Kim cüret etti?', 'Bir sabotaj bu!'],
            auth_success=["Doom'un huzurundasın", 'Latveria hükümdarı geldi', 'Diz çök!', 'Doom döndü', 'Hazırlıklı ol'],
            subagent_running=["Doombot'lar, ileri!", 'Ordum iş başında', 'Doom emreder, onlar yapar', "Her yerde Doom'un gözü var", 'Görevlerine!'],
            thinking=['Doom düşünüyor. Sus.', 'Bilim ve büyü birleşiyor', 'Mükemmel bir plan…', 'Hesaplar tamamlanıyor', 'Doom her ihtimali görür'],
            tiklama=["Doom'a dokunulmaz!", 'Diz çök!', 'Cüretkâr!', 'Bir daha dene de görelim', 'Doom seni hatırlayacak', 'Eldivenime dikkat!'],
            tutma=['BU NE CÜRET!', "İndir Doom'u!", 'Doom uçabilir, bilesin', 'Bu son hatan olacak', 'Doombotlar! Yardım!'],
            efekt=['Gücümü gör!'],
            bosta=['Latveria sessiz. Güzel.', 'Richards ne planlıyor?', 'Doom sıkılmaz. Doom bekler.', 'Bir büyü daha öğrenmeli', 'Bu tahtın yeri burası değil',
                   'Doom her şeyi görür', 'Zırhın bakım zamanı', 'Bir Doombot çay getirsin'],
            **{'gag-kalkan': ['Kalkan!', 'Doom yenilmez'], 'gag-taht': ['Tahtım nerede? Ah, burada.', 'Krallar oturarak düşünür'], 'gag-kitap': ['Kadim bilgi…', 'Bu sayfa ilginç'],
               'gag-doombot': ['Doombot, rapor ver!', 'Git ve görevi bitir'], 'gag-oyku': ['Fırtına, gel!', 'Gök Doom\'a itaat eder'], 'gag-guc': ['Yeşil şimşek!'],
               'gag-dans': ['Doom dans etmez… bu sefer eder']},
        ),
    )
