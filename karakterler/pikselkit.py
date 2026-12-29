"""Piksel karakter iskeleti: 120x110'luk izgarada cizer, 2x buyutup 240x220 kare verir.

Her parca (kafa, govde, kol) kendi yerel koordinatinda hesaplanir. Bu yuzden karakter
egilince ya da bas asagi donunce resim dondurulmez, pikseller yeniden hesaplanir ve net kalir.
"""
import math
from PIL import Image

W, H, ZEMIN = 120, 110, 98  # ZEMIN: ayak tabani (kanvasta alttan 24/220, GroguOverlay ile ayni)


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


class Tuval:
    def __init__(self):
        self.px = {}

    def koy(self, x, y, renk):
        if 0 <= x < W and 0 <= y < H:
            self.px[(x, y)] = renk

    def parca(self, pikseller, kontur=None):
        """Pikselleri basar; kontur verilirse disina 1 piksel cizgi ceker."""
        if kontur:
            for (x, y) in pikseller:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if (x + dx, y + dy) not in pikseller:
                        self.koy(x + dx, y + dy, kontur)
        for (x, y), renk in pikseller.items():
            self.koy(x, y, renk)

    def cizgi(self, a, b, renk, sarkma=0.0):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1) * 2)
        for i in range(n + 1):
            t = i / n
            self.koy(round(a[0] + (b[0] - a[0]) * t),
                     round(a[1] + (b[1] - a[1]) * t + sarkma * 4 * t * (1 - t)), renk)

    def desen(self, x, y, satirlar, renkler):
        for r, satir in enumerate(satirlar):
            for c, ch in enumerate(satir):
                if ch in renkler:
                    self.koy(round(x) + c, round(y) + r, renkler[ch])

    def resim(self, olcek=2):
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        for (x, y), renk in self.px.items():
            im.putpixel((x, y), hexrgb(renk) + (255,))
        return im.resize((W * olcek, H * olcek), Image.NEAREST)


class Eksen:
    """Yerel <-> ekran donusumu. aci: derece, saat yonu pozitif."""

    def __init__(self, x, y, aci=0):
        self.x, self.y, self.aci = x, y, aci
        self.c, self.s = math.cos(math.radians(aci)), math.sin(math.radians(aci))

    def dunya(self, u, v):
        return self.x + u * self.c - v * self.s, self.y + u * self.s + v * self.c

    def yerel(self, x, y):
        dx, dy = x - self.x, y - self.y
        return dx * self.c + dy * self.s, -dx * self.s + dy * self.c


def ton(rampa, isik):
    """rampa: koyudan aciga 4 renk; isik: -1..1"""
    return rampa[0 if isik < -0.55 else 1 if isik < -0.05 else 2 if isik < 0.72 else 3]


def alan(eksen, r, fonk):
    """fonk(u, v, isikx, isiky) -> renk ya da None; r yaricapli kare taranir."""
    out = {}
    lx, ly = -0.5 * eksen.c - 0.8 * eksen.s, 0.5 * eksen.s - 0.8 * eksen.c  # isik hep ekranin sol ustunden
    for y in range(int(eksen.y - r) - 1, int(eksen.y + r) + 2):
        for x in range(int(eksen.x - r) - 1, int(eksen.x + r) + 2):
            renk = fonk(*eksen.yerel(x, y), lx, ly)
            if renk:
                out[(x, y)] = renk
    return out


def kapsul(a, b, ra, rb, rampa):
    """Uclari yuvarlak, kalinligi ra'dan rb'ye giden uzuv parcasi."""
    out = {}
    dx, dy = b[0] - a[0], b[1] - a[1]
    d2 = dx * dx + dy * dy or 1e-6
    m = max(ra, rb) + 1
    for y in range(int(min(a[1], b[1]) - m), int(max(a[1], b[1]) + m) + 2):
        for x in range(int(min(a[0], b[0]) - m), int(max(a[0], b[0]) + m) + 2):
            t = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / d2))
            ex, ey, r = x - a[0] - t * dx, y - a[1] - t * dy, ra + (rb - ra) * t
            if ex * ex + ey * ey <= r * r:
                out[(x, y)] = ton(rampa, (-0.5 * ex - 0.8 * ey) / r)
    return out


def ik(kok, hedef, l1, l2, yon):
    """Iki kemikli uzuv: kok ve hedeften eklem (dirsek/diz) yerini bulur."""
    dx, dy = hedef[0] - kok[0], hedef[1] - kok[1]
    d = math.hypot(dx, dy) or 1e-6
    if d > l1 + l2 - 0.1:
        k = (l1 + l2 - 0.1) / d
        hedef = (kok[0] + dx * k, kok[1] + dy * k)
        dx, dy, d = dx * k, dy * k, l1 + l2 - 0.1
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(0, l1 * l1 - a * a)) * yon
    return (kok[0] + a * dx / d - h * dy / d, kok[1] + a * dy / d + h * dx / d), hedef


def poligon_ici(u, v, p):
    ic = False
    for i in range(len(p)):
        (x1, y1), (x2, y2) = p[i], p[i - 1]
        if (y1 > v) != (y2 > v) and u < (x2 - x1) * (v - y1) / (y2 - y1) + x1:
            ic = not ic
    return ic
