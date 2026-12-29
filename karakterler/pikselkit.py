"""Piksel karakter iskeleti.

Koordinatlar 120x110 birimdir; Tuval(s=2) bunu 240x220 gercek piksele cizer (ayrinti yarim birim).
Parcalar kendi yerel koordinatinda hesaplanir: karakter egilince resim dondurulmez, net kalir.
"""
import math
from PIL import Image

W, H, ZEMIN = 120, 110, 98  # ZEMIN: ayak tabani (GroguOverlay'deki feetFraction ile ayni)


def rgba(h):
    v = tuple(int(h[i:i + 2], 16) for i in range(1, len(h), 2))
    return v if len(v) == 4 else v + (255,)


class Tuval:
    def __init__(self, s=2, w=W, h=H):
        self.s, self.w, self.h, self.px = s, w * s, h * s, {}

    def koy(self, x, y, renk):
        """Birim koordinata tek piksel."""
        self.px[(math.floor(x * self.s), math.floor(y * self.s))] = renk

    def parca(self, pikseller, kontur=None):
        if kontur:
            for (x, y) in pikseller:
                for k in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if k not in pikseller:
                        self.px[k] = kontur
        self.px.update(pikseller)

    def siluet(self, renk):
        """Butun figurun disina bir piksel daha kontur: dis cizgi kalin, ic cizgiler ince."""
        dis = {k for (x, y) in self.px for k in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if k not in self.px}
        for k in dis:
            self.px[k] = renk

    def ustune(self, diger):
        self.px.update(diger.px)

    def tara(self, x0, y0, x1, y1):
        s = self.s
        for y in range(math.floor(y0 * s), math.ceil(y1 * s) + 1):
            for x in range(math.floor(x0 * s), math.ceil(x1 * s) + 1):
                yield (x, y), (x + 0.5) / s, (y + 0.5) / s

    def cizgi(self, a, b, renk, sarkma=0.0, kalin=1):
        n = max(1, int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) * self.s * 1.5))
        for i in range(n + 1):
            t = i / n
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + sarkma * 4 * t * (1 - t)
            for k in range(kalin):
                self.koy(x + (k / self.s if abs(b[0] - a[0]) < abs(b[1] - a[1]) else 0), y + (k / self.s if abs(b[0] - a[0]) >= abs(b[1] - a[1]) else 0), renk)

    def desen(self, x, y, satirlar, renk, boy=1.0):
        for r, satir in enumerate(satirlar):
            for c, ch in enumerate(satir):
                if ch != '.':
                    n = max(1, round(boy * self.s))
                    for i in range(n):
                        for j in range(n):
                            self.koy(x + c * boy + i / self.s, y + r * boy + j / self.s, renk)

    def resim(self, buyut=1):
        im = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0))
        p = im.load()
        for (x, y), renk in self.px.items():
            if 0 <= x < self.w and 0 <= y < self.h:
                p[x, y] = rgba(renk)
        return im if buyut == 1 else im.resize((self.w * buyut, self.h * buyut), Image.NEAREST)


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

    def isik(self, nu, nv):
        """Kure gibi bombeli yuzeyin sol ustten gelen isikla parlakligi (-1..1)."""
        nx, ny = nu * self.c - nv * self.s, nu * self.s + nv * self.c
        nz = math.sqrt(max(0, 1 - nx * nx - ny * ny))
        return (-0.45 * nx - 0.65 * ny + 0.6 * nz - 0.42) * 1.5


def ton(rampa, i):
    """rampa: koyudan aciga 5 renk; i: -1..1"""
    return rampa[0 if i < -0.62 else 1 if i < -0.2 else 2 if i < 0.38 else 3 if i < 0.76 else 4]


def alan(t, e, r, fonk):
    """fonk(u, v) -> renk ya da None; e merkezli r yaricapli kare taranir."""
    out = {}
    for k, x, y in t.tara(e.x - r, e.y - r, e.x + r, e.y + r):
        renk = fonk(*e.yerel(x, y))
        if renk:
            out[k] = renk
    return out


def ici(u, v, p):
    ic = False
    for i in range(len(p)):
        (x1, y1), (x2, y2) = p[i], p[i - 1]
        if (y1 > v) != (y2 > v) and u < (x2 - x1) * (v - y1) / (y2 - y1) + x1:
            ic = not ic
    return ic


def poli(t, e, p, rampa, kontur=None, egim=1.0):
    """Yerel koordinatli cokgen; rampa listeyse kutunun merkezine gore golgelenir."""
    us, vs = [a for a, _ in p], [b for _, b in p]
    cu, cv = (min(us) + max(us)) / 2, (min(vs) + max(vs)) / 2
    ru, rv = max(0.5, (max(us) - min(us)) / 2), max(0.5, (max(vs) - min(vs)) / 2)
    dunya = [e.dunya(a, b) for a, b in p]
    out = {}
    for k, x, y in t.tara(min(a for a, _ in dunya), min(b for _, b in dunya), max(a for a, _ in dunya), max(b for _, b in dunya)):
        u, v = e.yerel(x, y)
        if ici(u, v, p):
            out[k] = rampa if isinstance(rampa, str) else ton(rampa, e.isik((u - cu) / ru, (v - cv) / rv) * egim)
    t.parca(out, kontur)


def ayna(p):
    return [(-a, b) for a, b in p]


def kapsul(t, a, b, ra, rb, rampa, kontur=None, halka=None):
    """Uclari yuvarlak uzuv. halka=(aralik, renk): boyuna enine cizgiler (ag, zirh boğumu)."""
    out = {}
    dx, dy = b[0] - a[0], b[1] - a[1]
    d2 = dx * dx + dy * dy or 1e-6
    boy, m = math.sqrt(d2), max(ra, rb)
    for k, x, y in t.tara(min(a[0], b[0]) - m, min(a[1], b[1]) - m, max(a[0], b[0]) + m, max(a[1], b[1]) + m):
        q = ((x - a[0]) * dx + (y - a[1]) * dy) / d2
        c = max(0, min(1, q))
        ex, ey, r = x - a[0] - c * dx, y - a[1] - c * dy, ra + (rb - ra) * c
        if ex * ex + ey * ey <= r * r:
            if isinstance(rampa, str):
                out[k] = rampa
                continue
            i = (-0.5 * ex - 0.8 * ey) / r
            if halka:
                yan = (ex * dy - ey * dx) / boy / r
                if (q * boy + 0.9 * abs(yan)) % halka[0] < 0.5 or (halka[2] and abs(yan) * r < 0.27):
                    out[k] = halka[1]
                    continue
            out[k] = ton(rampa, i)
    t.parca(out, kontur)


def daire(t, p, r, rampa, kontur=None):
    kapsul(t, p, p, r, r, rampa, kontur)


def cember(t, p, r, renk, kalin=0.5, basik=1.0, aci=0):
    e = Eksen(p[0], p[1], aci)
    t.parca(alan(t, e, r + 1, lambda u, v: renk if abs(math.hypot(u, v / basik) - r) < kalin else None))


def ik(kok, hedef, l1, l2, yon):
    """Iki kemikli uzuv: kok ve hedeften eklem (dirsek/diz) yerini bulur."""
    dx, dy = hedef[0] - kok[0], hedef[1] - kok[1]
    d = math.hypot(dx, dy) or 1e-6
    if d > l1 + l2 - 0.1:
        k = (l1 + l2 - 0.1) / d
        dx, dy, d = dx * k, dy * k, l1 + l2 - 0.1
        hedef = (kok[0] + dx, kok[1] + dy)
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(0, l1 * l1 - a * a)) * yon
    return (kok[0] + a * dx / d - h * dy / d, kok[1] + a * dy / d + h * dx / d), hedef


def simsek(t, a, b, renk, ic, rnd, kol=6, genlik=3.0):
    """Kirik cizgili enerji/simsek."""
    n = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
    px, py = -(b[1] - a[1]) / n, (b[0] - a[0]) / n
    p = [a]
    for i in range(1, kol):
        o = rnd.uniform(-genlik, genlik)
        p.append((a[0] + (b[0] - a[0]) * i / kol + px * o, a[1] + (b[1] - a[1]) * i / kol + py * o))
    p.append(b)
    for r, w in ((renk, 3), (ic, 1)):
        for q, z in zip(p, p[1:]):
            t.cizgi((q[0] - (0.5 if w == 3 else 0), q[1]), z, r, kalin=w)
