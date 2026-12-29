"""Kadro: her karakterin renkleri, maskesi ve govdesi. Kafa 26x29.5 birim; merkez (0, 0)."""
import math
import random
from pikselkit import *

K_AL = ['#5E0B2A', '#96142C', '#CF2430', '#EA4038', '#FF7A58']
K_MAVI = ['#141A4E', '#1E2F7C', '#2A4BAE', '#3F6FD4', '#6FA0F0']
K_ALTIN = ['#7A3E12', '#B06A18', '#DE9C28', '#F6C545', '#FFEB9A']
K_METAL = ['#3A3F55', '#5E677E', '#8D98AB', '#BAC5D2', '#EEF4F8']
K_YESIL = ['#0C2E2C', '#14503A', '#1F7443', '#35984C', '#6CC460']
K_SIYAH = ['#0B0A16', '#15152A', '#22253F', '#363D60', '#5C6A98']
K_GRI = ['#23232F', '#363845', '#4E515E', '#6C707C', '#969BA5']
K_TEN = ['#8E4A44', '#C07A5C', '#E5AA82', '#F6C9A2', '#FFE3C4']
K_SOLUK = ['#8A6072', '#BE9490', '#E6C2B2', '#F6DCCB', '#FFF1E4']
K_LACI = ['#101B3E', '#1A2E60', '#264684', '#3B63A8', '#6A93CC']
K_KAHVE = ['#2E1712', '#4E2A1A', '#744424', '#9A6434', '#C48E52']
BEYAZ, GOLGE = '#FFFFFF', '#C3D2EC'


def yumurta(v, g=13.0, ust=15.0, alt=14.5, us=2.2, inc=0.7):
    if v < 0:
        return g * math.sqrt(max(0, 1 - (v / ust) ** 2))
    return g * max(0, 1 - (v / alt) ** us) ** inc


def kabuk(t, e, rampa, kontur, g=13.0, ust=15.0, alt=14.5, us=2.2, inc=0.7, boya=None):
    def f(u, v):
        if not -ust < v < alt or abs(u) > yumurta(v, g, ust, alt, us, inc):
            return None
        i = e.isik(u / g, v / (ust if v < 0 else alt))
        return (boya and boya(u, v, i)) or ton(rampa, i)
    t.parca(alan(t, e, max(g, ust, alt) + 1, f), kontur)


# Maskeli goz (sag taraf; sol taraf aynalanir)
MASKE = {
    'acik': [(1.5, 4.0), (2.5, -0.6), (5.4, -4.2), (10.4, -5.6), (11.4, -1.2), (9.8, 3.4), (5.6, 5.8)],
    'genis': [(1.2, 5.0), (2.0, -1.4), (5.0, -6.0), (10.4, -7.4), (11.8, -1.2), (10.4, 4.4), (5.6, 7.0)],
    'kisik': [(1.5, 4.0), (4.6, 0.8), (10.6, -1.8), (11.2, 0.6), (9.6, 3.4), (5.6, 5.0)],
    'uzgun': [(1.5, -0.6), (5.2, -1.4), (10.8, 1.8), (10.4, 4.4), (7.0, 5.8), (3.2, 4.6)],
}


def yay_goz(a, b, goz, mx=6.4, my=0.8, r=4.6):
    """Kapali ya da mutlu goz: beyaz yay, koyu cerceve."""
    if abs(a - mx) > r + 0.7:
        return None
    q = 1 - ((a - mx) / r) ** 2
    m = abs(b - (my + 2.0 * q if goz == 'kapali' else my + 2.4 - 3.8 * q))
    return 'ic' if m < 0.75 and abs(a - mx) < r else 'dis' if m < 1.7 else None


def maske_goz(t, e, goz, bakis, olcek=1.0, merkez=(6.4, 0), cerceve=1.0, renk=BEYAZ, golge=GOLGE, siyah='#120C18', kucult=None):
    p = [((a - 6.4) * olcek + merkez[0], b * olcek + merkez[1]) for a, b in MASKE.get(goz, MASKE['acik'])]
    alt = max(b for _, b in p)

    def f(u, v):
        a, b = abs(u - bakis[0]), v - bakis[1]
        if goz in ('kapali', 'mutlu'):
            y = yay_goz(a, b, goz, merkez[0], merkez[1] + 0.8, 4.6 * olcek)
            return {'ic': renk, 'dis': siyah}.get(y)
        if ici(a, b, p):
            return golge if b > alt - 1.7 * olcek and a < 9 else renk
        c = cerceve
        if c and any(ici(a + i * c, b + j * c, p) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1), (.75, .75), (-.75, .75), (.75, -.75), (-.75, -.75))):
            return siyah
    t.parca(alan(t, e, 15, f))


def insan_goz(t, e, goz, bakis, iris, kas, y=0.6):
    """Maskesiz yuz: ak, iris, kirpik ve kas."""
    acik = {'acik': 2.5, 'genis': 3.3, 'kisik': 1.4, 'uzgun': 2.0}.get(goz, 0)

    def f(u, v):
        a, b, s = abs(u), v - y, 1 if u > 0 else -1
        if goz in ('kapali', 'mutlu'):
            return '#2A1620' if yay_goz(a, b, goz, 5.4, -0.6, 2.9) == 'ic' else None
        egri = acik * math.sqrt(max(0, 1 - ((a - 5.4) / 3.2) ** 2))
        if abs(a - 5.4) < 3.2 and -egri < b < egri * 0.8:
            du, dv = u - s * 5.4 - bakis[0] * 0.7, b - bakis[1] * 0.4
            if du * du + dv * dv < 3.0:
                return '#120C18' if du * du + dv * dv < 0.7 else BEYAZ if du < -0.4 and dv < -0.4 else iris
            return BEYAZ
        if abs(a - 5.4) < 3.4 and -egri - 0.8 < b <= -egri * 0.8:
            return '#2A1620'
        egim = {'kisik': 0.32, 'uzgun': -0.4, 'genis': -0.1}.get(goz, 0.12)
        if abs(a - 5.6) < 3.6 and abs(b + acik + 2.4 + (a - 5.6) * egim) < 0.62:
            return kas
    t.parca(alan(t, e, 13, f))


def cizgi_l(t, e, a, b, renk, kalin=1):
    t.cizgi(e.dunya(*a), e.dunya(*b), renk, kalin=kalin)


def govde_sekli(v, omuz, bel, kalca=7.0):
    if v < -11.5:
        return omuz - (-11.5 - v) * 0.9
    if v < -3:
        return bel + (omuz - bel) * ((-3 - v) / 8.5) ** 0.8
    return bel + (kalca - bel) * (v + 3) / 5


class Karakter:
    ad = id = ''
    kontur = '#1A0E22'
    ust_kol = alt_kol = el = baldir = kaval = ayak = K_AL
    kol_halka = bacak_halka = None
    omuz, bel, kalin, kol_ek = 9.4, 6.4, 1.0, 0
    omuzluk = None
    ayak_boy = 2.8
    pelerin = None
    bas_ustu = 35  # ayaktayken basin en ust noktasi (y birimi); balon bunun ustune gelir
    # Oranlar (varsayilanlar Spider-Man ile ayni; degisirse onun kareleri de degisir)
    bacak = (8.8, 8.8)      # uyluk, baldir boyu
    kol = 8.6               # ust kol = on kol (kol_ek eklenir)
    omuz_y = -11.8          # omuz eklemi, kalcaya gore
    kafa_y = -27.5          # kafa merkezi, kalcaya gore
    kalca_x = 3.6
    uzuv = (3.7, 3.0, 2.4, 3.0, 2.4, 2.1, 2.7)  # uyluk, diz, bilek, omuz, dirsek, bilek, el yaricapi
    govde_boy = 1.0         # govde dikey olcegi (cizim fonksiyonlari eski koordinatta kalir)
    pelerin_ust, pelerin_alt = -13.5, 16

    def el_hedef(self, h, yn):
        """Sahnelerdeki el hedefleri varsayilan oranla yazilir; burada karakterin oranina tasinir."""
        if self.omuz_y == -11.8 and self.kafa_y == -27.5 and self.kol == 8.6:
            return h
        s0 = (self.omuz - 0.6) * yn
        a = (self.kol + self.kol_ek) / (8.6 + self.kol_ek)
        u = s0 + (h[0] - s0) * a
        v = self.omuz_y + (h[1] + 11.8) * ((self.omuz_y - self.kafa_y) / 15.7 if h[1] < -11.8 else a)
        return (u, v)

    def arka(self, t, g, e, p):
        if self.pelerin:
            self.pelerin_ciz(t, g, p)

    def on(self, t, g, p):
        pass

    def pelerin_ciz(self, t, g, p):
        rz, kalk, gen = p.get('ruzgar', 0), p.get('kalk', 0), p.get('pelerin_gen', 13)
        so, sa = g.dunya(-8.5, self.pelerin_ust), g.dunya(8.5, self.pelerin_ust)
        orta = g.dunya(0, self.pelerin_alt)
        ax, ay = orta[0] + rz, orta[1] - kalk
        n = 8
        alt = []
        for i in range(n + 1):
            q = i / n
            alt.append((ax + (gen - 2 * gen * q) * g.c, ay + (gen - 2 * gen * q) * g.s + (1.2 if i % 2 else -0.6) + math.sin(q * 6 + p.get('faz', 0) * 6.283) * 1.0))
        cok = [so, sa] + alt
        xs, ys = [a for a, _ in cok], [b for _, b in cok]
        out = {}
        for k, x, y in t.tara(min(xs), min(ys), max(xs), max(ys)):
            if ici(x, y, cok):
                q = max(0, min(1, (y - so[1]) / (ay - so[1] + 1e-6)))
                c = (so[0] + sa[0]) / 2 * (1 - q) + ax * q
                kat = math.sin((x - c) / (4 + 9 * q) * 5 + p.get('faz', 0) * 6.283)
                out[k] = ton(self.pelerin, kat * 0.55 - 0.32)
        t.parca(out, self.kontur)

    def govde(self, t, g, p):
        gb = self.govde_boy

        def f(u, v):
            v /= gb
            if not -14.5 < v < 2.5 or abs(u) > govde_sekli(v, self.omuz, self.bel):
                return None
            return self.govde_boya(u, v, g.isik(u / self.omuz, (v + 6) / 11))
        t.parca(alan(t, g, 18 * gb, f), self.kontur)

    def el_ust(self, t, h, dx, dy, tur, ad, p):
        """Elin ustune cizilen ayrinti (eldiven, hancer, ...)."""

    def ayak_ciz(self, t, a, yon, g):
        uc = (a[0] + g.c * yon * self.ayak_boy, a[1] + g.s * yon * self.ayak_boy)
        kapsul(t, a, uc, 2.7, 2.2, self.ayak, self.kontur)


class Orumcek(Karakter):
    """Spider-Man (klasik kirmizi-mavi, film ayrintilari): atletik oran, kucuk kafa,
    kalin cerceveli sivri gozler, kabarik gumus ag hatlari, buyuk gogus orumcegi, mavi yan paneller."""
    ad, id = 'Spider-Man', 'spiderman'
    KIR = ['#3E0812', '#741022', '#A8182C', '#CC2836', '#EC5A58']
    MAV = ['#0C1638', '#172B66', '#22449A', '#3466C8', '#6E9AEC']
    ag = '#4A0A1C'
    hat = '#F0A0A8'  # kabarik ag hattinin parlak yuzu
    ust_kol = baldir = MAV
    alt_kol = el = kaval = ayak = KIR
    kol_halka = bacak_halka = (2.2, '#4A0A1C', True)
    omuzluk = KIR
    kontur = '#16080E'
    omuz, bel = 9.2, 5.4
    bacak = (10.6, 10.4)
    kol = 9.6
    omuz_y, kafa_y, govde_boy = -14.4, -26.6, 1.18
    kalca_x = 3.5
    uzuv = (3.4, 2.6, 2.1, 2.4, 2.0, 1.8, 2.3)
    bas_ustu = 38
    G, UST, ALT = 9.4, 11.0, 10.6  # kafa yari genislik, ust, alt
    ORUMCEK_BACAK = ((0.6, -1.2, 3.0, -3.2), (0.7, -0.5, 3.6, -1.2), (0.7, 0.3, 3.4, 1.4), (0.6, 0.9, 2.6, 3.2))
    kayit = 'spiderman'      # kareler klasoru / menu kimligi (kostumler ayni cizimi farkli ayarla kullanir)
    kostum_adi = 'Klasik'
    kabarik = True           # ag hattinin parlak kenari (klasik: kabarik gumus-kirmizi)
    goz_olcek, goz_cerceve = 0.78, 1.15
    orumcek_olcek = 1.0
    panel_oran = 0.8
    panel_egim = 0.025       # panel sinirinin asagi dogru iceri kayisi
    kemer = None             # bel bandi rengi (None: koyu ag rengi)
    orumcek_kenar = None     # gogus orumceginin kenar rengi
    doku = False             # yan panellerde orgu dokusu
    panel_kenar = 0.45       # mavi panel ile kirmizi arasindaki siyah seridin kalinligi

    def ag_deseni(self, u, v, m, dilim, halkalar, kal=0.26):
        """Merkez m etrafinda isinlar + sarkan halkalar; koyu hat, ustunde ince parlak kenar."""
        du, dv = u - m[0], v - m[1]
        r, aci = math.hypot(du, dv), math.atan2(dv, du)
        k = (aci / dilim + 0.5) % 1
        d = abs(k - 0.5) * dilim * r
        if r > 0.9 and d < kal:
            return self.ag
        if not self.kabarik:
            return self.ag if any(abs(r * (0.94 + 0.14 * abs(2 * k - 1)) - h) < kal for h in halkalar) else None
        if r > 0.9 and d < kal + 0.2 and (k - 0.5) < 0:
            return 'hat'
        sark = r * (0.94 + 0.14 * abs(2 * k - 1))
        for h in halkalar:
            if abs(sark - h) < kal:
                return self.ag
            if 0 < h - sark < kal + 0.22:
                return 'hat'

    def kafa(self, t, e, goz, bakis, p):
        bu, bv = bakis[0] * 0.7, 1.4 + bakis[1] * 0.7
        dilim = math.pi / 8

        def boya(u, v, i):
            c = self.ag_deseni(u, v, (bu, bv), dilim, (2.3, 4.6, 6.9, 9.2, 11.5))
            if c == 'hat':
                return ton(self.KIR, i + 0.22)
            return c
        kabuk(t, e, self.KIR, self.kontur, g=self.G, ust=self.UST, alt=self.ALT, us=1.6, inc=0.9, boya=boya)
        # film gozleri: sivri, kalin siyah cerceveli, alt kenarda gri golge
        maske_goz(t, e, goz, (bakis[0] * 0.8, bakis[1] * 0.8), olcek=self.goz_olcek, merkez=(4.6, -0.2), cerceve=self.goz_cerceve)

    def govde_boya(self, u, v, i):
        a = abs(u)
        # buyuk gogus orumcegi: govde, kafa, 8 bacak
        o = self.orumcek_olcek
        sx, sy = u / o, (v + 9.4) / o
        for kal, renk in ((0, '#120A12'), (0.5, self.orumcek_kenar)):
            if renk is None:
                continue
            if (sx / (0.95 + kal)) ** 2 + (sy / (1.7 + kal)) ** 2 < 1 or (sx / (0.7 + kal)) ** 2 + ((sy + 2.0) / (0.75 + kal)) ** 2 < 1:
                return renk
            for yn in (-1, 1):
                for (x0, y0, x1, y1) in self.ORUMCEK_BACAK:
                    ax, ay, bx, by = x0 * yn, y0, x1 * yn, y1
                    L = math.hypot(bx - ax, by - ay)
                    q = ((sx - ax) * (bx - ax) + (sy - ay) * (by - ay)) / (L * L)
                    if 0 <= q <= 1 and math.hypot(sx - ax - q * (bx - ax), sy - ay - q * (by - ay)) < 0.34 + kal * 0.45:
                        return renk
        # mavi yan paneller (belde daralir), mavi kalca bandi yok: klasik kirmizi kemer ve mavi bacak ust
        w = govde_sekli(v, self.omuz, self.bel)
        kenar = w * (self.panel_oran if v < -11 else self.panel_oran - (v + 11) * self.panel_egim)
        mavi = a > kenar and v < -1.2
        if mavi:
            if abs(a - kenar) < self.panel_kenar:
                return '#0A0E22'
            return ton(self.MAV, i + (0.12 if self.doku and (int(u * 2.4) + int(v * 2.4)) % 2 else 0))
        if v > -1.2:
            if v > -0.2:
                return ton(self.MAV, i + (0.12 if self.doku and (int(u * 2.4) + int(v * 2.4)) % 2 else 0))
            return ton(self.kemer, i) if self.kemer else self.ag
        c = self.ag_deseni(u, v, (0, -9.4), math.pi / 6, (3.0, 5.6, 8.2, 10.8, 13.4), 0.2)
        if c == 'hat':
            return ton(self.KIR, i + 0.22)
        return c or ton(self.KIR, i)


class OrumcekHolland(Orumcek):
    """Tom Holland (Far From Home) kostumu: kirmizi gogus, maske, eldiven ve botlar (siyah ag cizgili);
    siyah orgu dokulu yanlar, kollar ve uyluklar; ince kirmizi bel bandi; gumus kenarli uzun bacakli orumcek;
    kalin siyah cerceveli beyaz gozler."""
    kayit, kostum_adi = 'spiderman-holland', 'Tom Holland (film)'
    KIR = ['#52080E', '#92101E', '#C81A26', '#E8303A', '#FF6E64']
    MAV = ['#050508', '#0C0C12', '#17171F', '#25252F', '#3A3A46']   # siyah orgu
    ag = '#6A0C16'          # fotograftaki gibi koyu kirmizi kabarik ag (siyah degil)
    kabarik = False
    G, UST, ALT = 8.8, 10.6, 10.4   # filmdeki gibi daha kucuk, cenesi dar kafa
    goz_olcek, goz_cerceve = 0.66, 1.3
    orumcek_olcek = 0.85
    # kisa, kirik bacakli kompakt orumcek (gumus kenarli)
    ORUMCEK_BACAK = ((0.5, -1.2, 1.9, -3.0), (0.7, -0.5, 2.3, -1.2), (0.7, 0.4, 2.3, 1.4), (0.5, 1.0, 1.9, 3.2))
    orumcek_kenar = '#C8CED8'
    panel_kenar, panel_oran, panel_egim = 0.35, 1.0, 0.045
    kemer = KIR
    doku = True
    ust_kol = alt_kol = MAV
    baldir = MAV
    el = kaval = ayak = KIR
    kol_halka = None
    bacak_halka = (2.0, '#6A0C16', True)


class DemirAdam(Karakter):
    """Iron Man (film zirhi): kucuk, koseli kask; altin yuz plakasi, egik parlak goz yariklari;
    kirmizi zirh, altin karin ve dizler, panel cizgileri, yuvarlak ark reaktoru."""
    ad, id = 'Iron Man', 'ironman'
    KIR = ['#4A0812', '#7E1020', '#B81E2A', '#DE3A38', '#FF7A62']
    ALT = ['#6A3A10', '#A26A1C', '#D6A034', '#F2CA5C', '#FFF0A8']
    ust_kol, alt_kol, el = KIR, KIR, KIR
    baldir, kaval, ayak = KIR, KIR, KIR
    omuzluk = KIR
    kol_halka = (3.4, '#5A0C18', False)
    bacak_halka = (4.2, '#5A0C18', False)
    omuz, bel = 9.8, 6.4
    bacak = (10.2, 10.0)
    kol = 9.4
    omuz_y, kafa_y, govde_boy = -14.0, -29.2, 1.15
    kalca_x = 3.8
    uzuv = (3.4, 2.8, 2.4, 2.9, 2.4, 2.3, 2.5)
    kontur = '#16080C'
    bas_ustu = 31
    yuz = ALT

    def kafa(self, t, e, goz, bakis, p):
        K, A = self.KIR, self.yuz
        acik = p.get('maske', 0.0)  # 0 kapali, 1 tamamen acik (plaka yukari kalkar)

        def gen(v):  # yuvarlak tepe, dik yanaklar, dar ceneye kirilan hat
            if v < -10.5 or v > 10.2:
                return 0
            if v < -2:
                return 8.0 * math.sqrt(max(0, 1 - ((v + 2) / 8.5) ** 2))
            if v < 4:
                return 8.0 - 0.2 * (v + 2)
            return 6.8 - 3.0 * (v - 4) / 6.2

        def kask(u, v):
            if abs(u) > gen(v):
                return None
            i = e.isik(u / 8.4, (v + 1) / 10.5)
            if abs(abs(u) - 6.4 + v * 0.05) < 0.3 and -6 < v < 6:  # yan panel cizgisi
                return K[1]
            if abs(v + 6.6) < 0.25 and abs(u) < 5:
                return K[1]
            return ton(K, i)
        t.parca(alan(t, e, 12, kask), self.kontur)
        for s in (-1, 1):
            daire(t, e.dunya(7.8 * s, 1.0), 1.5, ['#5A5E70', '#8A90A2', '#B4BAC8', '#DDE2EA', '#FFFFFF'], self.kontur)
        if acik > 0:
            # Tony: ten, keci sakal, koyu sac
            TEN = ['#8E4A3A', '#B46E50', '#D6946E', '#ECB894', '#FFDCC0']
            t.parca(alan(t, e, 9, lambda u, v: ton(TEN, e.isik(u / 6, v / 8)) if (u / 5.6) ** 2 + ((v - 2.4) / 7.4) ** 2 < 1 and v > -4.4 else None))
            for s in (-1, 1):
                cizgi_l(t, e, (1.2 * s, -1.4), (3.8 * s, -1.9), '#2A1614', 1)
                t.koy(*e.dunya(2.6 * s, -0.2), '#1A0E10'); t.koy(*e.dunya(2.6 * s + 0.5, -0.2), '#1A0E10')
            cizgi_l(t, e, (0.4, 0.6), (0.6, 3.4), TEN[1])
            S = '#2A1A16'
            poli(t, e, [(-2.6, 5.0), (2.6, 5.0), (3.2, 6.0), (0.6, 5.8), (-0.6, 5.8), (-3.2, 6.0)], S)
            cizgi_l(t, e, (-1.4, 6.6), (1.4, 6.4 - (0.5 if goz == 'mutlu' else 0)), '#7A3A34')
            poli(t, e, [(-1.2, 7.2), (1.2, 7.2), (0.8, 9.4), (-0.8, 9.4)], S)
            for s in (-1, 1):
                cizgi_l(t, e, (2.6 * s, 6.0), (1.2 * s, 7.6), S)
            poli(t, e, [(-5.4, -3.6), (-3, -6.4), (3, -6.4), (5.4, -3.6), (4.6, -2.2), (0, -3.6), (-4.6, -2.2)], ['#120A0A', '#1E1210', '#2E1E18', '#3E2C22', '#4E3A2C'])
        oy = -15.5 * acik
        b = lambda q: [(u + bakis[0] * 0.6, v + bakis[1] * 0.45 + oy) for u, v in q]
        plaka = [(-4.4, -6.4), (-2.6, -8.2), (2.6, -8.2), (4.4, -6.4), (5.4, -1.4), (5.2, 2.8), (3.4, 6.6), (1.8, 8.4), (-1.8, 8.4), (-3.4, 6.6), (-5.2, 2.8), (-5.4, -1.4)]
        if acik < 1:
            poli(t, e, b(plaka), A, '#3A1A0A')
            lt = '#8A5418'
            for s in (-1, 1):
                q = lambda l: [(a * s, c) for a, c in l]
                l = b(q([(5.2, 2.6), (3.2, 4.2), (2.6, 8.2)]))
                cizgi_l(t, e, l[0], l[1], lt); cizgi_l(t, e, l[1], l[2], lt)
                cizgi_l(t, e, *b(q([(1.0, -8.4), (1.4, -4.4)])), lt)
                # goz yarigi: ice dogru alcalan, uclari sivri
                yuk = {'genis': 0.9, 'kisik': 0.35, 'uzgun': 0.5, 'kapali': 0.25, 'mutlu': 0.35}.get(goz, 0.6)
                eg = {'uzgun': -0.9, 'mutlu': -0.5, 'kisik': 0.9}.get(goz, 0.5)
                renk = '#6F8794' if goz == 'kapali' else '#F4FEFF'
                poli(t, e, b(q([(1.0, -1.6 + yuk * 0.5), (1.2, -1.6 - yuk * 0.4), (4.6, -2.4 - eg - yuk), (5.0, -2.0 - eg + yuk * 0.3)])), renk, '#1B5A7A' if goz != 'kapali' else '#3A4048')
            cizgi_l(t, e, *b([(-2.0, 6.0), (2.0, 6.0)]), '#6A3A10')
            cizgi_l(t, e, *b([(-3.4, -7.4), (-2.4, -7.4)]), '#FFFBE0')

    def el_ust(self, t, h, dx, dy, tur, ad, p):
        if tur == 'acik' and p.get('avuc', True):  # avuc repulsoru
            daire(t, (h[0] + dx * 0.6, h[1] + dy * 0.6), 1.0, '#BFF6FF')

    def govde_boya(self, u, v, i):
        a, r = abs(u), math.hypot(u, v + 9.0)
        K, A = self.KIR, self.ALT
        if r < 2.0:
            return '#FFFFFF' if r < 0.9 else '#A6F4FF' if r < 1.5 else '#2B8FC0'
        if r < 2.6:
            return '#6A7488' if (math.atan2(u, v + 9) * 3) % 1 > 0.5 else '#3A4256'
        if abs(r - 3.4) < 0.28 and v < -7:
            return K[1]
        # gogus plakasinin alt kenari ve karin segmentleri
        if abs(v + 5.4 - a * 0.22) < 0.28 and a < 7:
            return K[0]
        if -5.2 + a * 0.22 < v < -0.6 and a < 4.6 - (v + 5) * 0.12:
            if abs((v + 5) % 1.6) < 0.3 or a < 0.25:
                return A[1]
            return ton(A, i + 0.15)
        if -0.6 < v < 0.4:
            return K[0] if abs(v + 0.1) < 0.3 else ton(K, i)
        if v > 0.4 and a < 2.4:
            return ton(A, i)
        if (abs(a - 7.2 + (v + 10) * 0.08) < 0.26 and v < -5) or (abs(v + 12.6) < 0.25 and 3 < a < 7):
            return K[1]
        return ton(K, i)

    def ayak_ciz(self, t, a, yon, g):
        uc = (a[0] + g.c * yon * self.ayak_boy, a[1] + g.s * yon * self.ayak_boy)
        kapsul(t, a, uc, 2.6, 2.1, self.KIR, self.kontur)


class Vizyon(Karakter):
    ad, id = 'Vision', 'vision'
    M = ['#4A0F38', '#7E1C44', '#B02E50', '#D04C60', '#EE8080']
    ust_kol = baldir = K_YESIL
    alt_kol = kaval = ['#6E4A10', '#A07818', '#D0A828', '#EDCF4C', '#FFF0A0']
    el, ayak, pelerin = M, alt_kol, alt_kol

    def kafa(self, t, e, goz, bakis, p):
        kabuk(t, e, self.M, self.kontur)
        insan_goz(t, e, goz, bakis, '#7FE8FF', '#5A1034')
        poli(t, e, [(0, -10), (1.7, -7.8), (0, -5), (-1.7, -7.8)], '#FFE25A', '#7A3E12')
        cizgi_l(t, e, (-2.4, 8.4), (2.4, 8.4), '#4A0F38')

    def govde_boya(self, u, v, i):
        a = abs(u)
        return ton(self.alt_kol, i) if abs(a - (-v - 2) * 0.55) < 1.0 or -2.6 < v < -0.8 else ton(K_YESIL, i)


class Doom(Karakter):
    """Doctor Doom: yesil kapusonun icinde dar, percinli metal maske, derin goz yariklari, izgara agiz;
    yesil tunik ve etek, altin tokali kemer, metal kol-bacak zirhi, agir yesil pelerin."""
    ad, id = 'Doctor Doom', 'doom'
    MET = ['#262A38', '#444C60', '#6E788C', '#A2ACBC', '#DCE4EE']
    YES = ['#08261A', '#0E3C26', '#175A36', '#23784A', '#3E9C64']
    ALT = ['#6A4410', '#A07018', '#D6A42C', '#F2CC52', '#FFF0A0']
    ust_kol = alt_kol = el = baldir = kaval = ayak = MET
    kol_halka = bacak_halka = (2.8, '#363C4E', False)
    omuzluk, pelerin = MET, YES
    kontur = '#0A0E16'
    omuz, bel = 10.2, 7.0
    bacak = (10.4, 10.2)
    kol = 9.8
    omuz_y, kafa_y, govde_boy = -14.2, -30.2, 1.15
    kalca_x = 4.0
    uzuv = (3.4, 2.8, 2.4, 3.0, 2.5, 2.3, 2.6)
    pelerin_ust, pelerin_alt = -16.0, 19.5
    bas_ustu = 31

    def arka(self, t, g, e, p):
        self.pelerin_ciz(t, g, p)
        # kapusonun arkasi omuzlara dokulur
        poli(t, e, [(-10.4, -4), (-8.6, -10.8), (0, -13.6), (8.6, -10.8), (10.4, -4), (11.6, 8), (12.6, 14), (-12.6, 14), (-11.6, 8)], self.YES, self.kontur)

    def govde(self, t, g, p):
        gb = self.govde_boy

        def gen(v):
            if v < -11.5:
                return self.omuz - (-11.5 - v) * 0.9
            if v < -3:
                return self.bel + (self.omuz - self.bel) * ((-3 - v) / 8.5) ** 0.8
            return self.bel + 1.2 + (v + 3) * 0.32  # etek genisler

        def f(u, v):
            v /= gb
            if not -14.5 < v < 8.5 or abs(u) > gen(v):
                return None
            if v > 2 and abs(u) < 0.9:  # etek yarigi
                return None
            return self.govde_boya(u, v, g.isik(u / self.omuz, (v + 4) / 12))
        t.parca(alan(t, g, 20 * gb, f), self.kontur)

    def kafa(self, t, e, goz, bakis, p):
        M, Y = self.MET, self.YES
        # kapuson on kenari: maskeyi cevreleyen koyu bosluk
        poli(t, e, [(-8.4, -4), (-6.8, -10.2), (0, -12.2), (6.8, -10.2), (8.4, -4), (8.6, 6), (6, 11.6), (-6, 11.6), (-8.6, 6)], '#040A0A')
        b = lambda q: [(u + bakis[0] * 0.5, v + bakis[1] * 0.4) for u, v in q]

        def gen(v):
            if v < -9.6 or v > 10.6:
                return 0
            if v < -4:
                return 6.0 * math.sqrt(max(0, 1 - ((v + 4) / 5.8) ** 2))
            if v < 4:
                return 6.0
            return 6.0 - 3.0 * (v - 4) / 6.6
        bx, by = bakis[0] * 0.5, bakis[1] * 0.4

        def maske(u, v):
            u, v = u - bx, v - by
            a = abs(u)
            if a > gen(v):
                return None
            i = e.isik(u / 6.4, (v + 1) / 10)
            if abs(v + 4.6) < 0.25 and a < 5.2 or abs(v - 4.4) < 0.25 and a < 5.6:  # plaka eklemleri
                return M[1]
            if abs(a - 4.6) < 0.25 and -4.4 < v < 4.4:
                return M[1]
            return ton(M, i)
        t.parca(alan(t, e, 12, maske), self.kontur)
        kas = {'kisik': 1.3, 'uzgun': -1.0, 'genis': -0.3}.get(goz, 0.8)
        for s in (-1, 1):
            q = lambda l: b([(a * s, c) for a, c in l])
            poli(t, e, q([(1.0, -1.8 + kas * 0.5), (4.6, -1.8 - kas), (4.6, 1.6), (1.2, 1.8)]), '#05080C')
            cizgi_l(t, e, *q([(0.8, -2.6 + kas * 0.5), (5.0, -2.6 - kas)]), M[4], 2)
            if goz == 'kapali':
                cizgi_l(t, e, *q([(1.8, 0.6), (4.0, 0.6)]), '#2E6A40')
            else:
                gx, gy = e.dunya(2.9 * s + bakis[0] * 1.0, 0.2 + bakis[1] * 0.6)
                daire(t, (gx, gy), 1.0, '#3EDC66'); t.koy(gx, gy, '#E8FFE8')
            for c in ((4.2, -6.4), (5.0, 5.6), (3.6, 8.4), (2.4, -7.6)):  # percinler
                t.koy(*e.dunya(*q([c])[0]), M[0])
        poli(t, e, b([(-0.9, -1.2), (0.9, -1.2), (1.4, 3.2), (-1.4, 3.2)]), [M[1], M[2], M[3], M[4], M[4]])
        poli(t, e, b([(-3.0, 5.6), (3.0, 5.6), (2.4, 8.4), (-2.4, 8.4)]), '#05080C')
        for x in (-1.8, -0.6, 0.6, 1.8):
            cizgi_l(t, e, *b([(x, 5.6), (x, 8.2)]), M[2])
        # kapusonun on kenari: alin ustunde kivrim
        def kap(u, v):
            a = abs(u)
            ic = -9.4 + 0.8 * (a / 6) ** 2 if a < 6.6 else 99
            dis = -13.6 + 3.6 * (a / 9.6) ** 2
            if v < dis or a > 9.6 or (a < 6.6 and v > ic and v < 11) or v > 11:
                return None
            if a >= 6.6 and a < 8.0 and v > -6:
                return ton(Y, e.isik(u / 9, v / 12) - 0.4)
            if a < 6.6 or v < -6 or a >= 8.0:
                i = e.isik(u / 9, (v + 4) / 12)
                return Y[1] if (u * 0.6 + v * 0.3) % 3 < 0.35 else ton(Y, i)
        t.parca(alan(t, e, 14, kap), self.kontur)

    def on(self, t, g, p):
        for s in (-1, 1):
            daire(t, g.dunya(6.8 * s, -12.6 * self.govde_boy), 1.8, self.ALT, self.kontur)
        cizgi_l(t, g, (-6.8, -12.6 * self.govde_boy), (6.8, -12.6 * self.govde_boy), self.ALT[1])

    def govde_boya(self, u, v, i):
        a = abs(u)
        Y, A = self.YES, self.ALT
        if -3.6 < v < -1.0:
            if a < 1.6 or abs(a - 4.6) < 1.0:
                return ton(A, i + 0.2) if math.hypot(a - (0 if a < 2 else 4.6), v + 2.3) < 1.3 else '#4E2A10'
            return '#3E2210' if abs((v + 3.6) % 1.3) < 0.3 else ton(['#2E1712', '#4E2A1A', '#6E4224', '#8E5A30', '#B07A46'], i)
        if v > -1:
            return Y[0] if abs((a + 0.2) % 2.8) < 0.3 else ton(Y, i - 0.1)
        if a < 0.27:
            return Y[0]
        return ton(Y, i + 0.12)


class Strange(Karakter):
    """Doctor Strange (film kostumu): uzun dar yuz, cikik elmacik, kir sakaklar, biyik + keci sakal,
    lacivert tunik, kat kat kahve kemer, Agamotto Gozu, yuksek yakali kirmizi pelerin."""
    ad, id = 'Doctor Strange', 'strange'
    LACI = ['#0C1530', '#16244A', '#22376A', '#33508E', '#5677B4']
    TUNIK = ['#101A36', '#1B2B52', '#2A4074', '#3C5A96', '#6283BE']
    PEL = ['#4A0812', '#7C1020', '#AE1E2A', '#D2363A', '#F06A5A']
    TEN = ['#7E4636', '#A8664C', '#CC8A68', '#E6AE8A', '#F8D2B2']
    SAC = ['#0E0A0C', '#1A1214', '#2A1E1E', '#3E2E2A', '#5A463E']
    GRI = ['#5E5E66', '#85868E', '#AAACB2', '#CDD0D4', '#F0F2F4']
    KAHVE = ['#24120C', '#3E2214', '#5C3620', '#7E4E2E', '#A87048']
    ust_kol = baldir = TUNIK
    alt_kol, el, kaval, ayak = LACI, TEN, KAHVE, KAHVE
    kol_halka = (2.2, '#0A1022', False)
    pelerin, kontur = PEL, '#140A16'
    bacak = (10.6, 10.4)
    kol = 9.6
    omuz, bel = 8.6, 5.6
    omuz_y, kafa_y, govde_boy = -14.2, -31.5, 1.2
    pelerin_ust, pelerin_alt = -16.0, 18.5
    uzuv = (3.3, 2.6, 2.1, 2.6, 2.1, 1.8, 2.2)
    bas_ustu = 30

    def arka(self, t, g, e, p):
        if p.get('pelerinsiz'):
            return
        self.pelerin_ciz(t, g, p)
        # Yuksek, sert yaka: omuzlardan kafanin yanlarina, ust ucu disa kivrik
        for s in (-1, 1):
            q = [(2.5 * s, -14.5), (8.6 * s, -14.2), (14.2 * s, -27), (13.6 * s, -33.5), (11.4 * s, -36.6), (9.2 * s, -29), (6.4 * s, -20)]
            poli(t, g, q, self.PEL, self.kontur)
            cizgi_l(t, g, q[1], q[2], '#E8B848'); cizgi_l(t, g, q[2], q[3], '#E8B848')
            cizgi_l(t, g, (12.4 * s, -28), (10.6 * s, -33.4), '#7C1020')

    def kafa(self, t, e, goz, bakis, p):
        T, bx, by = self.TEN, bakis[0] * 0.55, bakis[1] * 0.4

        def gen(v):  # yuz yarim genisligi: genis alin, cikik elmacik, sivri cene
            if v < -10.5:
                return 0
            if v < -6:
                return 7.6 * math.sqrt(max(0, 1 - ((v + 6) / 4.6) ** 2)) + 0.0
            if v < 2.2:
                return 7.6 + 0.35 * (v + 6) / 8.2
            if v < 11.6:
                q = (v - 2.2) / 9.4
                return 7.95 - 5.1 * q ** 1.25
            return 0
        # kulaklar
        for s in (-1, 1):
            kapsul(t, e.dunya(7.9 * s, -0.6), e.dunya(8.3 * s, 2.6), 1.5, 1.2, T, self.kontur)
            t.koy(*e.dunya(8.2 * s, 0.8), T[1])

        def yuz(u, v):
            a = abs(u)
            if a > gen(v):
                return None
            i = e.isik(u / 8.2, (v - 1) / 11)
            if 4.6 < a < 7.2 and 2.4 < v < 6.6 and (a - 4.6) * 0.5 + (v - 2.4) * 0.3 > 0.5:  # elmacik alti golge
                i -= 0.55
            if a > 6.4 and v > 0:
                i -= 0.25
            return ton(T, i)
        t.parca(alan(t, e, 13, yuz), self.kontur)
        # sac: yukari-geri taranmis hacimli tepe, sakaklarda kir
        def sac(u, v):
            a = abs(u)
            ust = -13.8 + 1.6 * (a / 8.4) ** 2 + 0.9 * math.sin(u * 0.9 + 1)
            if v < ust or a > 8.6:
                return None
            alt = -6.4 + 1.3 * math.cos(u * 0.55) if a < 6.3 else 1.4 - (a - 6.3) * 0.2
            if v > alt or (a > 6.3 and a < 7.6 - (v + 6) * 0.08 and v > -5.2):
                return None
            i = e.isik(u / 8.6, (v + 9) / 6)
            if a > 5.6 and v > -8.2:
                return ton(self.GRI, i + 0.1) if (a * 1.3 + v * 0.6) % 1.6 > 0.45 else self.GRI[1]
            if (u * 0.5 - v * 0.9 + 0.4 * math.sin(u)) % 3.2 < 0.45 and v > -12:
                return self.SAC[1]
            return ton(self.SAC, i + 0.35)
        t.parca(alan(t, e, 15, sac))
        # kaslar: kalin, disa dogru yukselen
        kas = {'kisik': 0.7, 'uzgun': -0.9, 'genis': -0.5, 'kapali': 0.2}.get(goz, 0.25)
        for s in (-1, 1):
            cizgi_l(t, e, (1.2 * s, -2.7 + kas * 0.5), (5.8 * s, -3.6 - kas), self.SAC[1], 2)
        # gozler: dar, acik mavi-yesil
        acik = {'acik': 1.05, 'genis': 1.55, 'kisik': 0.55, 'uzgun': 0.85}.get(goz, 0)
        for s in (-1, 1):
            m = (3.5 * s, -0.6)
            if goz in ('kapali', 'mutlu'):
                cizgi_l(t, e, (m[0] - 1.5, m[1] + (0.3 if goz == 'mutlu' else 0)), (m[0] + 1.5, m[1] + (0.3 if goz == 'mutlu' else 0)), '#3A1E1A')
                if goz == 'mutlu':
                    t.koy(*e.dunya(m[0] - 1.7, m[1] + 0.8), '#3A1E1A'); t.koy(*e.dunya(m[0] + 1.6, m[1] + 0.8), '#3A1E1A')
                continue

            def g(u, v, m=m):
                du, dv = u - m[0], v - m[1]
                if abs(du) > 2.1:
                    return None
                h = acik * math.sqrt(max(0, 1 - (du / 2.1) ** 2))
                if -h <= dv <= h * 0.8:
                    iu, iv = du - bx, dv - by
                    if iu * iu + iv * iv < 0.85:
                        return '#0E0A10' if iu * iu + iv * iv < 0.22 else '#6FB8C8' if iv > -0.1 else '#4A8EA4'
                    return '#F2ECE6'
                if -h - 0.6 <= dv < -h:
                    return '#2A1414'
            t.parca(alan(t, e, 9, g))
        # burun: uzun, ince; golge tarafi
        cizgi_l(t, e, (0.6, -0.6), (0.9, 3.6), T[1]); cizgi_l(t, e, (-0.5, 4.2), (1.2, 4.2), T[0])
        t.koy(*e.dunya(-1.0, 4.0), T[1])
        # biyik + keci sakal (koyu, arasi kir)
        S = '#2A1C1A'
        poli(t, e, [(-0.2, 5.6), (-3.4, 6.2), (-4.2, 8.2), (-3.4, 7.8), (-0.4, 6.8), (0.4, 6.8), (3.4, 7.8), (4.2, 8.2), (3.4, 6.2), (0.2, 5.6)], S)
        for s in (-1, 1):
            cizgi_l(t, e, (3.9 * s, 8.0), (2.4 * s, 10.8), S, 2)
        agz = 8.0 + (0.0 if goz != 'mutlu' else -0.2)
        cizgi_l(t, e, (-1.6, agz), (1.6, agz - (0.5 if goz == 'mutlu' else 0)), '#7A3A34')
        poli(t, e, [(-2.2, 9.4), (2.2, 9.4), (1.6, 12.6), (0, 13.6), (-1.6, 12.6)], [S, S, '#3E2C28', '#5A4840', '#5A4840'])
        t.koy(*e.dunya(0.6, 11.4), '#6E625C'); t.koy(*e.dunya(-0.8, 12.2), '#6E625C')

    def el_ust(self, t, h, dx, dy, tur, ad, p):
        pass

    def govde_boya(self, u, v, i):
        a = abs(u)
        r = math.hypot(u, v + 9.4)
        if r < 2.3:  # Agamotto Gozu
            if r < 0.9:
                return '#EAFFE0' if r < 0.45 else '#3EDC6A'
            return '#F6C545' if u + v + 9.4 < 0 else '#B07A18'
        if abs(u) < 0.3 and -14 < v < -11.6:
            return '#B07A18'
        if -4.8 < v < -0.6:  # kat kat kemer
            if abs(v + 2.7) < 0.32 or abs(v + 4.5) < 0.3 or abs(v + 0.9) < 0.3:
                return '#1A0C08'
            if a < 1.2 and -3.6 < v < -1.6:
                return '#E2B040' if v < -2.6 else '#9A6A1A'
            return ton(self.KAHVE, i + 0.2)
        if v < -4.8 and abs(a - 1.6 - (-v - 5) * 0.32) < 0.5:  # capraz tunik kati
            return '#0A1022'
        if v < -4.8 and a < 1.6 + (-v - 5) * 0.32:
            return ton(self.LACI, i - 0.1)
        if v > -0.6:
            return ton(self.LACI, i - 0.2)
        return ton(self.TUNIK, i)


class Deadpool(Karakter):
    """Deadpool (film): atletik govde, kirmizi takim, siyah yan paneller, ifadeli beyaz goz yariklari,
    capraz katana kayislari, cepli kemer, logolu toka."""
    ad, id = 'Deadpool', 'deadpool'
    R = ['#4A0812', '#7C1020', '#B01C28', '#D8342E', '#F86A58']
    S = ['#0A0A10', '#14141C', '#22222E', '#363646', '#5A5A6E']
    omuz, bel = 9.6, 6.0
    bacak = (10.2, 10.0)
    kol = 9.4
    omuz_y, kafa_y, govde_boy = -14.0, -29.0, 1.15
    kalca_x = 3.8
    uzuv = (3.3, 2.7, 2.2, 2.8, 2.3, 2.1, 2.4)
    kontur = '#10060A'
    bas_ustu = 32

    def __init__(self, r=None, s=None):
        self.R, self.S = r or Deadpool.R, s or Deadpool.S
        self.ust_kol, self.alt_kol, self.el = self.R, self.R, self.S
        self.baldir, self.kaval, self.ayak = self.R, self.R, self.S
        self.omuzluk = None
        self.dikis = self.R[0]

    def arka(self, t, g, e, p):
        if p.get('kilic'):
            return
        gb = self.govde_boy
        for s in (-1, 1):  # sirttaki katanalarin saplari omuzlarin ustunden cikar
            a, b, c = g.dunya(3 * s, -6 * gb), g.dunya(11 * s, -20 * gb), g.dunya(13.4 * s, -24.6 * gb)
            kapsul(t, a, b, 1.0, 1.0, K_GRI, self.kontur)
            kapsul(t, b, c, 1.1, 1.1, self.S, self.kontur)
            kapsul(t, g.dunya(9.6 * s, -18.4 * gb), g.dunya(12.4 * s, -16.8 * gb), 0.7, 0.7, K_METAL, self.kontur)

    def kafa(self, t, e, goz, bakis, p):
        R, S = self.R, self.S
        bx, by = bakis[0] * 0.55, bakis[1] * 0.4

        def gen(v):
            if v < -10 or v > 10:
                return 0
            if v < -1:
                return 7.6 * math.sqrt(max(0, 1 - ((v + 1) / 9) ** 2))
            return 7.6 * math.sqrt(max(0, 1 - ((v + 1) / 11) ** 2)) * (1 - 0.18 * max(0, v - 3) / 7)

        def f(u, v):
            a = abs(u)
            if a > gen(v):
                return None
            i = e.isik(u / 8, (v + 1) / 10)
            if abs(u - bx * 0.8) < 0.26 and v < 9:  # orta dikis
                return self.dikis
            du, dv = abs(u - bx) - 4.0, v - by + 0.6  # siyah goz yamalari
            if (du / 3.6) ** 2 + ((dv + du * 0.25) / 3.4) ** 2 < 1:
                return ton(S, i - 0.2)
            return ton(R, i)
        t.parca(alan(t, e, 12, f), self.kontur)
        # beyaz gozler: ifadeye gore bicim degistirir
        for s in (-1, 1):
            m = (4.1 * s + bx, -0.4 + by)
            if goz in ('kapali', 'mutlu'):
                yay = -1 if goz == 'mutlu' else 1
                for j in range(-3, 4):
                    t.koy(*e.dunya(m[0] + j * 0.5, m[1] + yay * (0.12 * (9 - j * j) - 0.6)), '#FFFFFF')
                    t.koy(*e.dunya(m[0] + j * 0.5, m[1] + yay * (0.12 * (9 - j * j) - 0.6) + 0.5), '#FFFFFF')
                continue
            boy = {'genis': 1.9, 'kisik': 0.7, 'uzgun': 1.1}.get(goz, 1.3)
            eg = {'kisik': 0.7, 'uzgun': -0.8}.get(goz, 0.3) * s

            def g(u, v, m=m, boy=boy, eg=eg):
                du, dv = u - m[0], v - m[1]
                dv += du * eg * 0.35
                return '#FFFFFF' if (du / 2.2) ** 2 + (dv / boy) ** 2 < 1 else None
            t.parca(alan(t, e, 10, g))
        for c in ((-6.6, -4), (6.6, -4), (-6.8, 3), (6.8, 3)):  # yan dikisler
            t.koy(*e.dunya(*c), self.dikis)

    def govde_boya(self, u, v, i):
        a = abs(u)
        R, S = self.R, self.S
        if -3.4 < v < -0.6:  # kemer, cepler, logolu toka
            if math.hypot(u, v + 2.0) < 1.7:
                return R[3] if a > 0.32 and math.hypot(u, v + 2) > 0.7 else S[0] if a > 0.32 else S[0]
            if abs((a - 2.6) % 2.8) < 1.6 and a > 2.2:
                return ton(['#2A1810', '#3E2616', '#5A3A20', '#76502C', '#94683A'], i + (0.3 if abs((a - 2.6) % 2.8) < 0.4 else 0))
            return S[0] if abs(v + 2) > 1.1 else ton(S, i)
        if v < -3.4 and abs(abs(u) - (-v - 3.4) * 0.55 - 0.3) < 0.55:  # capraz kayislar
            return ton(['#1A1014', '#2A1A1E', '#3E2A2C', '#523A3C', '#6E5052'], i)
        if a > 5.6 - (v + 8) * 0.06 and v > -10.5:  # siyah yan paneller
            return ton(S, i)
        if a < 0.26 or abs(v + 7.2 - a * 0.16) < 0.26:
            return self.dikis
        if v > -0.6:
            return ton(S, i) if a > 4.6 else ton(R, i - 0.1)
        return ton(R, i)

    def ayak_ciz(self, t, a, yon, g):
        uc = (a[0] + g.c * yon * self.ayak_boy, a[1] + g.s * yon * self.ayak_boy)
        kapsul(t, a, uc, 2.6, 2.1, self.S, self.kontur)


class Loki(Karakter):
    """Loki (film): uzun ince yuz, sivri cene, cikik elmacik, geriye taranmis omuza inen siyah sac,
    solgun ten, yesil gozler, alayci gulus; yesil-siyah deri, altin zirh parcalari, yesil pelerin.
    Boynuzlu migfer yalniz p['migfer'] ile."""
    ad, id = 'Loki', 'loki'
    YES = ['#06261A', '#0E4028', '#18603A', '#25844E', '#48B070']
    SIY = ['#06060C', '#0E0E18', '#1A1A28', '#2A2C40', '#46485E']
    ALT = ['#6A4410', '#A07018', '#D6A42C', '#F2CC52', '#FFF0A0']
    TEN = ['#8A6A70', '#B8949A', '#DCBCBA', '#EED6D0', '#FFF0EA']
    SAC = ['#040308', '#0A0810', '#14101C', '#22202E', '#38364A']
    ust_kol, alt_kol, el = SIY, YES, TEN
    baldir, kaval, ayak = SIY, SIY, SIY
    omuzluk, pelerin = ALT, YES
    kol_halka = (2.8, '#A07018', False)
    kontur = '#06080E'
    bacak = (10.8, 10.6)
    kol = 9.6
    omuz, bel = 8.4, 5.4
    omuz_y, kafa_y, govde_boy = -14.4, -31.0, 1.2
    pelerin_ust, pelerin_alt = -16.2, 19
    uzuv = (3.1, 2.5, 2.0, 2.5, 2.0, 1.8, 2.1)
    bas_ustu = 31

    def arka(self, t, g, e, p):
        self.pelerin_ciz(t, g, p)
        # sac arkada omuzlara iner, uclari hafif disa kivrik
        def f(u, v):
            a = abs(u)
            if v < -6 or v > 11.5:
                return None
            gen = 7.4 + 0.4 * (v / 11) + (0.9 * ((v - 7.5) / 4) if v > 7.5 else 0)
            if a > gen:
                return None
            i = e.isik(u / 9, (v - 4) / 10)
            return self.SAC[1] if (u * 0.9 + v * 0.15) % 2.2 < 0.4 else ton(self.SAC, i + 0.2)
        t.parca(alan(t, e, 18, f), self.kontur)

    def kafa(self, t, e, goz, bakis, p):
        T, bx, by = self.TEN, bakis[0] * 0.5, bakis[1] * 0.35

        def gen(v):
            if v < -10.6 or v > 11:
                return 0
            if v < -5:
                return 6.6 * math.sqrt(max(0, 1 - ((v + 5) / 5.6) ** 2))
            if v < 1.6:
                return 6.6 + 0.3 * (v + 5) / 6.6
            q = (v - 1.6) / 9.4
            return 6.9 - 5.4 * q ** 1.15

        def yuz(u, v):
            a = abs(u)
            if a > gen(v):
                return None
            i = e.isik(u / 7, (v - 1) / 11)
            if 3.8 < a < 6.4 and 2 < v < 6 and (v - 2) > (a - 3.8) * 0.6:  # elmacik alti golge
                i -= 0.5
            if a > gen(v) - 1.0 and v > 4:  # keskin cene hatti
                i -= 0.45
            return ton(T, i)
        t.parca(alan(t, e, 12, yuz), self.kontur)

        def sac(u, v):  # geriye taranmis; alin ortasinda hafif sivri sac cizgisi
            a = abs(u)
            ust = -11.9 + 3.4 * (a / 7.2) ** 2
            alt = -6.4 + 0.9 * a * 0.25 - (0.9 if a < 1.2 else 0) if a < 5.8 else -6.4 + (a - 5.8) * 3.2 + 1.5
            if v < ust or v > alt or a > 7.4 or (a > 6.0 and v > 2):
                return None
            i = e.isik(u / 7, (v + 9) / 5)
            return self.SAC[2] if (u * 1.4 - v * 0.2) % 2.0 < 0.5 else ton(self.SAC, i + 0.4)
        t.parca(alan(t, e, 14, sac))
        for s in (-1, 1):  # sakaktan kulak arkasina taranan sac
            poli(t, e, [(5.6 * s, -6.2), (7.0 * s, -5.8), (7.2 * s, 0.6), (6.6 * s, 1.4), (6.0 * s, -3)], self.SAC)
        kas = {'kisik': 0.6, 'uzgun': -0.8, 'genis': -0.6, 'kapali': 0.1}.get(goz, 0.15)
        for s in (-1, 1):  # ince, kemerli kaslar; biri alayci yukari
            alay = 0.5 if s > 0 and goz in ('acik', 'kisik', 'mutlu') else 0
            cizgi_l(t, e, (1.0 * s, -2.6 + kas * 0.4), (3.0 * s, -3.6 - kas - alay), self.SAC[1], 2)
            cizgi_l(t, e, (3.0 * s, -3.6 - kas - alay), (5.2 * s, -3.0 - kas * 0.5 - alay), self.SAC[1])
        acik = {'acik': 0.95, 'genis': 1.4, 'kisik': 0.5, 'uzgun': 0.8}.get(goz, 0)
        for s in (-1, 1):
            m = (3.1 * s, -0.8)
            if goz in ('kapali', 'mutlu'):
                y = m[1] + (0.3 if goz == 'mutlu' else 0)
                cizgi_l(t, e, (m[0] - 1.4, y), (m[0] + 1.4, y), '#2A1620')
                continue

            def g(u, v, m=m):
                du, dv = u - m[0], v - m[1]
                if abs(du) > 1.9:
                    return None
                h = acik * math.sqrt(max(0, 1 - (du / 1.9) ** 2))
                if -h <= dv <= h * 0.8:
                    iu, iv = du - bx, dv - by
                    if iu * iu + iv * iv < 0.75:
                        return '#0A0A10' if iu * iu + iv * iv < 0.2 else '#3CB070' if iv > -0.1 else '#1E7A48'
                    return '#F0ECEC'
                if -h - 0.6 <= dv < -h:
                    return '#1A1018'
            t.parca(alan(t, e, 8, g))
        cizgi_l(t, e, (0.5, -0.6), (0.8, 3.6), T[1]); cizgi_l(t, e, (-0.6, 4.0), (0.9, 4.0), T[0])
        # alayci gulus: sag kose yukari
        if goz == 'mutlu':
            cizgi_l(t, e, (-2.0, 6.4), (0, 6.9), '#8A4858'); cizgi_l(t, e, (0, 6.9), (2.2, 6.0), '#8A4858')
        elif goz in ('uzgun', 'genis'):
            cizgi_l(t, e, (-1.6, 6.8), (1.6, 6.8), '#8A4858')
        else:
            cizgi_l(t, e, (-1.8, 6.8), (0.8, 6.8), '#8A4858'); cizgi_l(t, e, (0.8, 6.8), (2.2, 6.0), '#8A4858')
        cizgi_l(t, e, (-1.2, 9.0), (1.2, 9.0), T[1])
        if p.get('migfer'):
            self.migfer(t, e, p.get('migfer'))

    def migfer(self, t, e, q=1.0):
        A = self.ALT
        for s in (-1, 1):
            n = [(4.6, -8.6), (7.6, -13.4), (9.4, -19), (8.6, -24.6 * q - 0.4 * (1 - q)), (6.2, -28.6 * q)]
            n = [(a, -8.6 + (b + 8.6) * q) for a, b in n]
            for i, (a, b) in enumerate(zip(n, n[1:])):
                kapsul(t, e.dunya(a[0] * s, a[1]), e.dunya(b[0] * s, b[1]), 2.0 - i * 0.42, 1.6 - i * 0.42, A, self.kontur)
            for i, (a, b) in enumerate(zip(n, n[1:])):
                kapsul(t, e.dunya(a[0] * s, a[1]), e.dunya(b[0] * s, b[1]), 2.0 - i * 0.42, 1.6 - i * 0.42, A)
        mig = [(-7.6, 4), (-7.4, -5), (-5.6, -9.6), (-2.6, -11.6), (0, -12), (2.6, -11.6), (5.6, -9.6), (7.4, -5), (7.6, 4), (6.2, 6.6),
               (6.0, -2.4), (3.6, -4.8), (1.4, -5.2), (0, -2.0), (-1.4, -5.2), (-3.6, -4.8), (-6.0, -2.4), (-6.2, 6.6)]
        poli(t, e, mig, A, self.kontur)
        cizgi_l(t, e, (0, -10.4), (0, -3.6), A[1])
        for s in (-1, 1):
            cizgi_l(t, e, (2.0 * s, -10.6), (5.6 * s, -5.2), A[1])

    def govde_boya(self, u, v, i):
        a = abs(u)
        Y, S, A = self.YES, self.SIY, self.ALT
        if -4.0 < v < -1.0:  # kemer, ortada altin toka
            if a < 1.6:
                return ton(A, i + 0.2)
            return S[0] if abs((v + 4) % 1.5) < 0.3 else ton(S, i + 0.1)
        if v < -4 and abs(a - 2.2 - (-v - 4) * 0.42) < 0.55:  # caprazlama altin seritler
            return ton(A, i)
        if v < -4 and a < 2.2 + (-v - 4) * 0.42:
            return ton(Y, i)
        if v < -10.6 and a > 4.5:
            return ton(A, i - 0.1)
        if v > -1:
            return ton(Y, i - 0.15) if a < 3.2 else ton(S, i)
        return ton(S, i + 0.2) if (a * 0.6 + v * 0.3) % 2.6 > 0.35 else S[1]


class Venom(Karakter):
    """Venom (film): iri kasli kambur govde, kucuk kafa, genis cene, egri beyaz gozler, duzensiz disler,
    uzun dil, uzun pencer; parlak siyah-mavi simbiyot, gogsunde damarli beyaz orumcek."""
    ad, id = 'Venom', 'venom'
    S = ['#050409', '#0C0B16', '#161829', '#262C48', '#46557E']
    ust_kol = alt_kol = el = baldir = kaval = ayak = omuzluk = S
    omuz, bel, kalin, kol_ek, ayak_boy = 13.6, 8.4, 1.0, 0, 3.6
    bacak = (9.8, 9.4)
    kol = 10.4
    omuz_y, kafa_y, govde_boy = -14.0, -27.0, 1.15
    kalca_x = 4.6
    uzuv = (4.6, 3.6, 2.6, 4.2, 3.2, 2.8, 3.1)
    kontur = '#020205'
    bas_ustu = 36

    def govde(self, t, g, p):
        gb = self.govde_boy

        def gen(v):  # trapez kaslari boyna yukselir, genis sirt, ince bel
            if v < -15.2:
                return 6.2 + (v + 18.2) * 1.3 if v > -18.2 else 0
            if v < -11.5:
                return 6.2 + (self.omuz + 0.8 - 6.2) * ((v + 15.2) / 3.7) ** 0.6
            if v < -3:
                return self.bel + (self.omuz + 0.8 - self.bel) * ((-3 - v) / 8.5) ** 0.85
            return self.bel + (7.6 - self.bel) * (v + 3) / 5

        def f(u, v):
            v /= gb
            if not -18.2 < v < 2.5 or abs(u) > gen(v):
                return None
            return self.govde_boya(u, v, g.isik(u / self.omuz, (v + 6) / 11))
        t.parca(alan(t, g, 24, f), self.kontur)

    def kafa(self, t, e, goz, bakis, p):
        S = self.S
        ac = p.get('agiz', 0.5 if goz != 'kapali' else 0.1)
        bx, by = bakis[0] * 0.5, bakis[1] * 0.4

        def gen(v):  # kucuk kafatasi, genis cene
            if v < -10.5 or v > 9 + 5 * ac:
                return 0
            if v < -3:
                return 7.4 * math.sqrt(max(0, 1 - ((v + 3) / 7.5) ** 2))
            if v < 3:
                return 7.4 + 1.6 * (v + 3) / 6
            return 9.0 - 3.4 * ((v - 3) / (6 + 5 * ac)) ** 1.6

        def yuz(u, v):
            if abs(u) > gen(v):
                return None
            i = e.isik(u / 9, (v + 1) / 11)
            if (abs(u) * 0.7 + v * 0.4) % 3.1 < 0.35 and v < 2:  # simbiyot damari
                return S[3] if i > -0.2 else S[2]
            return ton(S, i)
        t.parca(alan(t, e, 16, yuz), self.kontur)
        # gozler: gozun ici beyaz, disa ve yukari sivrilen
        if goz in ('kapali', 'mutlu'):
            for s in (-1, 1):
                q = [(1.4 * s, -1.2), (4.6 * s, -2.6), (8.6 * s, -6.6), (6.6 * s, -1.8), (3 * s, -0.2)] if goz == 'kapali' else \
                    [(1.4 * s, -1.6), (4.4 * s, -4.6), (8.4 * s, -7), (6.8 * s, -3.4), (3.2 * s, -2.4)]
                poli(t, e, [(a + bx, b + by) for a, b in q], '#E8EEF8')
        else:
            k = {'genis': 1.2, 'kisik': 0.7, 'uzgun': 0.85}.get(goz, 1.0)
            for s in (-1, 1):
                q = [(1.2, 0.6), (2.6, -3.4 * k), (5.6, -6.6 * k), (9.2, -8.8 * k), (8.4, -4.6 * k), (9.0, -1.6), (6.8, 0.4), (3.8, 1.2)]
                if goz == 'uzgun':
                    q = [(1.2, -2.6), (4, -3.8), (8.6, -2.6), (8.6, 0), (5.4, 1.2), (2.4, 0.4)]
                q = [(a * 1.12, b * 1.18 - 0.4) for a, b in q]
                pts = [(a * s + bx, b + by) for a, b in q]
                ic_ = [(a * 0.82 * s + bx + 0.5 * s, b * 0.8 + by + 0.3) for a, b in q[2:6]]
                t.parca(alan(t, e, 14, lambda u, v: None if abs(u) > gen(v) - 0.9 or not ici(u, v, pts) else '#C8D6EE' if ici(u, v, ic_) else '#FFFFFF'))
        # agiz: genis, kat kat duzensiz disler
        ust = lambda u: 2.6 + (u / 8.6) ** 2 * 1.8
        alt = lambda u: ust(u) + 0.8 + ac * 9 * math.sqrt(max(0, 1 - (u / 8.4) ** 2))
        rnd = random.Random(3)
        disler = [(rnd.uniform(-8, 8), rnd.uniform(1.6, 3.4)) for _ in range(16)]

        def agiz(u, v):
            u0, v0 = u - bx * 0.6, v - by * 0.5
            if abs(u0) > 8.6 or not ust(u0) <= v0 <= alt(u0):
                return None
            dis = abs((u0 / 1.55 + (0.4 if v0 > (ust(u0) + alt(u0)) / 2 else 0)) % 1 - 0.5) * 2
            boy = 1.4 + 2.6 * ac * (1 - (u0 / 8.6) ** 2)
            if v0 - ust(u0) < boy * (1 - dis) or alt(u0) - v0 < boy * 0.9 * (dis - 0.05):
                return '#FFF8EC' if dis < 0.6 else '#D8CCC0'
            return '#6A0E2E' if v0 > (ust(u0) + alt(u0)) / 2 + 1 else '#2A0414'
        t.parca(alan(t, e, 16, agiz))
        uz = p.get('dil', 0.0)
        if ac > 0.45 and uz > 0:  # dil
            DIL = ['#6E0E3A', '#A81C4C', '#DE3C5C', '#F2687A', '#FFA0A0']
            sal = math.sin(p.get('faz', 0) * 6.283) * 2.4
            n = [(0.4, 6 + ac * 3), (2.4, 9 + ac * 3), (3.6 + sal * 0.4, 9 + ac * 3 + 4 * uz), (2.4 + sal, 9 + ac * 3 + 8 * uz), (0.4 + sal * 1.4, 9 + ac * 3 + 11 * uz)]
            for j in range(2):
                for i, (a, c) in enumerate(zip(n, n[1:])):
                    kapsul(t, e.dunya(*a), e.dunya(*c), 1.6 - i * 0.28, 1.3 - i * 0.28, DIL, None if j else '#3A0418')

    def el_ust(self, t, h, dx, dy, tur, ad, p):
        # uzun beyaz-gri pencer
        for q in (-1, 0, 1):
            a = (h[0] + dx * 2.4 - dy * 1.4 * q, h[1] + dy * 2.4 + dx * 1.4 * q)
            b = (a[0] + dx * 2.6 - dy * 0.6 * q, a[1] + dy * 2.6 + dx * 0.6 * q)
            t.cizgi(a, b, '#B8C4DC')

    def govde_boya(self, u, v, i):
        a = abs(u)
        S = self.S
        # damarli beyaz orumcek: govdeden cikan kivrik bacaklar
        ust_b = abs(v + 10 - 0.9 * math.sin(a * 0.5) * 0) < 0.6 and a < 1.4
        govde_o = math.hypot(u / 2.0, (v + 9.4) / 3.0) < 1
        kol1 = abs(v + 10.4 + (a - 1) * 0.55 - 0.05 * (a - 1) ** 2) < 0.7 and 1 < a < 9.5
        kol2 = abs(v + 9 + (a - 1) * 0.15 - 0.04 * (a - 1) ** 2 * 0) < 0.62 and 1 < a < 8.4
        kol3 = abs(v + 8.4 - (a - 1) * 0.55) < 0.66 and 1 < a < 7.4
        kol4 = abs(v + 7.6 - (a - 1) * 1.15) < 0.7 and 1 < a < 5.2
        if govde_o or kol1 or kol2 or kol3 or kol4 or ust_b:
            return '#F2F6FF' if i > -0.25 else '#A8B8DC'
        # kas hatlari: gogus, karin
        if abs(v + 6.8 - 0.06 * a * a) < 0.28 and a < 8:
            return S[0]
        if a < 0.3 and v > -6.6:
            return S[0]
        if v > -6 and v < 0 and abs((v + 6) % 2.4) < 0.3 and a < 4:
            return S[0]
        if (a * 0.5 - v * 0.8) % 3.6 < 0.3 and v > -1:
            return S[3]
        return ton(S, i + (0.25 if 2 < a < 7 and v < -7 else 0))


KADRO = {getattr(k, 'kayit', k.id): k for k in (Orumcek(), OrumcekHolland(), DemirAdam(), Doom(), Strange(), Deadpool(), Loki(), Venom())}


def figur(k, t=None, x=59.5, y=78.0, aci=0, kafa_aci=0, kafa_dx=0, kafa_dy=0, goz='acik', bakis=(0, 0),
          sol_el=(-13.5, 1), sag_el=(13.5, 1), sol_ayak=(-5.5, 17.4), sag_ayak=(5.5, 17.4), sol_tur='yumruk', sag_tur='yumruk',
          sol_dirsek=1, sag_dirsek=-1, sol_diz=1, sag_diz=-1, on=(), ayak_yon=(-1, 1), siluet=True, s=2, **p):
    """Kalca (x, y)'de. El/ayak hedefleri kalcaya gore yerel. on: kafanin onunde cizilecek kollar."""
    t = t or Tuval(s)
    kn, K = k.kalin, k.kontur
    L = sum(k.bacak) / 17.6
    g = Eksen(x, y, aci)
    if L != 1:  # uzun bacakta kalca yukari kalkar, ayaklar yine yerde
        g = Eksen(*g.dunya(0, -(L - 1) * 16.9), aci)
    e = Eksen(*g.dunya(kafa_dx, k.kafa_y + kafa_dy), aci + kafa_aci)
    k.arka(t, g, e, p)
    r = k.uzuv
    for kok, hedef, diz, yon in (((-k.kalca_x, 0.5), sol_ayak, sol_diz, ayak_yon[0]), ((k.kalca_x, 0.5), sag_ayak, sag_diz, ayak_yon[1])):
        o = g.dunya(*kok)
        if L != 1:
            hedef = (kok[0] + (hedef[0] - kok[0]) * L, kok[1] + (hedef[1] - kok[1]) * L)
        d, a = ik(o, g.dunya(*hedef), k.bacak[0], k.bacak[1], diz)
        kapsul(t, o, d, r[0] * kn, r[1] * kn, k.baldir, K)
        k.ayak_ciz(t, a, yon, g)
        kapsul(t, d, a, r[1] * kn, r[2] * kn, k.kaval, K, k.bacak_halka)
    k.govde(t, g, p)

    def kol(ad):
        yn = -1 if ad == 'sol' else 1
        hedef, tur, dirsek = (sol_el, sol_tur, sol_dirsek) if yn < 0 else (sag_el, sag_tur, sag_dirsek)
        o = g.dunya((k.omuz - 0.6) * yn, k.omuz_y)
        d, h = ik(o, g.dunya(*k.el_hedef(hedef, yn)), k.kol + k.kol_ek, k.kol + k.kol_ek, dirsek)
        kapsul(t, o, d, r[3] * kn, r[4] * kn, k.ust_kol, K)
        if k.omuzluk:
            daire(t, o, (r[3] + 0.3) * kn, k.omuzluk, K)
        kapsul(t, d, h, (r[4] + 0.1) * kn, r[5] * kn, k.alt_kol, K, k.kol_halka)
        n = math.hypot(h[0] - d[0], h[1] - d[1]) or 1
        dx, dy = (h[0] - d[0]) / n, (h[1] - d[1]) / n
        h2 = (h[0] + dx * 1.2, h[1] + dy * 1.2)
        daire(t, h2, r[6] * kn, k.el, K)
        if tur != 'yumruk':
            for q in ((-1, 1) if tur == 'thwip' else (-1.1, -0.35, 0.4, 1.1)):
                a = (h2[0] + dx * 1.8 - dy * 1.9 * q, h2[1] + dy * 1.8 + dx * 1.9 * q)
                b = (a[0] + dx * 2.7 - dy * 0.8 * q, a[1] + dy * 2.7 + dx * 0.8 * q)
                kapsul(t, a, b, 0.75 * kn, 0.6 * kn, k.el[1:] + k.el[-1:], K)
            daire(t, h2, (r[6] - 0.3) * kn, k.el)
        k.el_ust(t, h2, dx, dy, tur, ad, p)
        return (h2[0], h2[1], dx, dy)
    el = {ad: kol(ad) for ad in ('sol', 'sag') if ad not in on}
    k.on(t, g, p)
    k.kafa(t, e, goz, bakis, p)
    el.update({ad: kol(ad) for ad in ('sol', 'sag') if ad in on})
    if siluet:
        t.siluet(K)
    return t, el


if __name__ == '__main__':
    import sys
    from PIL import Image
    hepsi = [KADRO[k] for k in KADRO] + [Vizyon()]
    s = Image.new('RGBA', (4 * 240, 2 * 220), (225, 230, 230, 255))
    for i, k in enumerate(hepsi):
        s.alpha_composite(figur(k)[0].resim(), (i % 4 * 240, i // 4 * 220))
    s.resize((s.width * 2, s.height * 2), Image.NEAREST).save(sys.argv[1])
