"""Karakter dosyalarinin (s_<id>.py) ortak efekt cizimleri."""
import math
import random
from pikselkit import *

sin = lambda q: math.sin(q * 2 * math.pi)
cos = lambda q: math.cos(q * 2 * math.pi)
TURUNCU = ['#8A2E08', '#D8600C', '#FF9A20', '#FFD060', '#FFF6C8']
ZUMRUT = ['#0A4A22', '#16883C', '#3CD866', '#A2FFB6', '#F0FFF2']
BUZ = ['#15407A', '#2B7FD8', '#7FE0FF', '#CFF6FF', '#FFFFFF']


def mandala(t, m, r, p, rampa=TURUNCU, basik=1.0, rnd=None):
    """Strange tarzi buyu dairesi: dis rune halkasi, ters donen iki kare, ic jant."""
    nok = lambda a, q: (m[0] + q * cos(a), m[1] + q * sin(a) * basik)
    cember(t, m, r + 1.1, rampa[1], 0.5, basik)
    cember(t, m, r, rampa[3], 0.42, basik)
    cember(t, m, r * 0.84, rampa[2], 0.34, basik)
    n = max(10, int(r * 1.5))
    for j in range(n):
        a = j / n + p * 0.25
        if j % 3:
            t.cizgi(nok(a, r * 0.88), nok(a + 0.18 / n, r * 0.96), rampa[4] if j % 2 else rampa[3])
        else:
            t.koy(*nok(a, r * 0.92), rampa[4])
    for kay, yon in ((0, 1), (0.125, -1)):
        c = [nok(i / 4 + yon * p / 4 + kay, r * 0.83) for i in range(4)]
        for i in range(4):
            t.cizgi(c[i], c[(i + 1) % 4], rampa[3 if kay else 2])
    cember(t, m, r * 0.52, rampa[3], 0.34, basik)
    for j in range(8):
        a = j / 8 - p / 6
        t.cizgi(nok(a, r * 0.22), nok(a, r * 0.5), rampa[2])
    cember(t, m, r * 0.22, rampa[4], 0.36, basik)
    if rnd:
        for j in range(int(r)):
            a = rnd.random()
            q = r * rnd.uniform(1.05, 1.35)
            t.koy(*nok(a, q), rampa[rnd.choice((2, 3, 4))])


def kivilcim(t, m, r, rnd, n=14, rampa=TURUNCU, uzun=2.0):
    """Disa sacilan kivilcimlar."""
    for j in range(n):
        a = rnd.random()
        q = r * rnd.uniform(0.6, 1.0)
        b = (m[0] + q * cos(a), m[1] + q * sin(a))
        c = (m[0] + (q - uzun) * cos(a), m[1] + (q - uzun) * sin(a))
        t.cizgi(c, b, rampa[3])
        t.koy(*b, rampa[4])


def zaman(t, m, r, p, rampa=ZUMRUT, basik=0.34, aci=0):
    """Agamotto Gozu: egik, ic ice yesil zaman halkalari."""
    for j, (q, k) in enumerate(((1.0, 0.45), (0.78, 0.35), (0.56, 0.3))):
        cember(t, m, r * q, rampa[3 if j == 1 else 2], k, basik, aci)
        for z in range(10):
            a = z / 10 + p * (0.3 if j % 2 else -0.3)
            u, v = r * q * cos(a), r * q * sin(a) * basik
            c, s = math.cos(math.radians(aci)), math.sin(math.radians(aci))
            t.koy(m[0] + u * c - v * s, m[1] + u * s + v * c, rampa[4])


def hayalet(t, renk=(255, 236, 190), kat=0.55, alfa=0xA8, serit=None):
    """Butun pikselleri yari saydam, aciga kayik bir renge cevirir (astral beden, illuzyon)."""
    for (x, y), c in list(t.px.items()):
        r, g, b, _ = rgba(c)
        a = alfa if serit is None or (y + serit) % 4 else alfa // 2
        t.px[(x, y)] = '#%02X%02X%02X%02X' % (int(r * (1 - kat) + renk[0] * kat), int(g * (1 - kat) + renk[1] * kat), int(b * (1 - kat) + renk[2] * kat), a)
    return t


def kaydir(t, dx, dy):
    """Butun cizimi birim cinsinden kaydirir."""
    n = Tuval(t.s)
    n.px = {(x + round(dx * t.s), y + round(dy * t.s)): c for (x, y), c in t.px.items()}
    return n


def ustune(alt, ust):
    alt.px.update(ust.px)
    return alt
