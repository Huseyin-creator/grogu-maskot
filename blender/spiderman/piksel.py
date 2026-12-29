# Blender renderlarini maskotun piksel bicimine cevirir ve karsilastirma sayfasi yapar.
#   python3 piksel.py <render_klasoru> <cikti_klasoru> <mevcut_kareler_klasoru>
# Render: 240x220 izgaranin 6 kati. Cikti: <poz>-piksel.png ve <poz>-yumusak.png (480x440, kareler gibi),
# karsilastirma.png (gercek boy) ve karsilastirma-buyuk.png (2 kat).
import sys, os
from PIL import Image, ImageDraw, ImageFont

R, O, MEVCUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(O, exist_ok=True)
GX, GY = 240, 220

def hx(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
# Holland kostumunun piksel paleti (karakterler/kadro.py OrumcekHolland ile ayni rampalar)
PALET = [hx(c) for c in ['#52080E', '#92101E', '#CE1A28', '#EE3036', '#FF7468',
                         '#050508', '#0C0C12', '#17171F', '#25252F', '#3A3A46',
                         '#0C080C', '#FFFFFF', '#C3D2EC', '#C8CED8', '#6E7480']]
KONTUR = hx('#16080E')

def en_yakin(c):
    r, g, b = c
    return min(PALET, key=lambda p: 2 * (p[0] - r) ** 2 + 4 * (p[1] - g) ** 2 + 3 * (p[2] - b) ** 2)

def pikselle(im):
    k = im.convert('RGBa').resize((GX, GY), Image.BOX).convert('RGBA')
    px = k.load(); dolu = set()
    for yy in range(GY):
        for xx in range(GX):
            r, g, b, a = px[xx, yy]
            if a >= 128:
                px[xx, yy] = (*en_yakin((r, g, b)), 255); dolu.add((xx, yy))
            else:
                px[xx, yy] = (0, 0, 0, 0)
    for (xx, yy) in list(dolu):                      # tek piksellik dis cizgi
        for nx, ny in ((xx + 1, yy), (xx - 1, yy), (xx, yy + 1), (xx, yy - 1)):
            if 0 <= nx < GX and 0 <= ny < GY and (nx, ny) not in dolu:
                px[nx, ny] = (*KONTUR, 255)
    return k.resize((GX * 2, GY * 2), Image.NEAREST)

def yumusak(im):
    return im.convert('RGBa').resize((GX * 2, GY * 2), Image.LANCZOS).convert('RGBA')

POZLAR = [('durus', 'idle/00', 'Ayakta'), ('atis', 'atis/04', 'Ag atisi'), ('sallan', 'sallan/00', 'Sallanma'),
          ('sarkma', 'sarkma/03', 'Bas asagi sarkma'), ('comel', None, 'Comelme')]
hucre = {}
for ad, mv, _ in POZLAR:
    im = Image.open(os.path.join(R, ad + '.png')).convert('RGBA')
    p, y = pikselle(im), yumusak(im)
    p.save(os.path.join(O, ad + '-piksel.png')); y.save(os.path.join(O, ad + '-yumusak.png'))
    m = Image.open(os.path.join(MEVCUT, mv + '.png')).convert('RGBA') if mv else None
    hucre[ad] = (m, p, y)

KUTU = (80, 30, 400, 420)     # 480x440 karenin icinden kirpilan alan
def sayfa(olcek, yol):
    cw, ch = (KUTU[2] - KUTU[0]) * olcek, (KUTU[3] - KUTU[1]) * olcek
    sol, ust = 260, 60
    s = Image.new('RGBA', (sol + cw * len(POZLAR), ust + ch * 3), (66, 72, 88, 255))
    d = ImageDraw.Draw(s)
    try:
        f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 30)
    except Exception:
        f = ImageFont.load_default()
    for i, (ad, _, baslik) in enumerate(POZLAR):
        d.text((sol + i * cw + 16, 14), baslik, fill=(235, 235, 240), font=f)
        for j in range(3):
            im = hucre[ad][j]
            if im is None:
                d.text((sol + i * cw + 30, ust + j * ch + ch // 2), '(mevcut yok)', fill=(150, 150, 160), font=f); continue
            c = im.crop(KUTU)
            if olcek != 1:
                c = c.resize((cw, ch), Image.NEAREST)
            s.alpha_composite(c, (sol + i * cw, ust + j * ch))
    for j, t in enumerate(['Simdiki piksel', 'Blender -> piksel', 'Blender yumusak']):
        d.text((16, ust + j * ch + ch // 2 - 15), t, fill=(235, 235, 240), font=f)
    s.save(yol)

sayfa(1, os.path.join(O, 'karsilastirma.png'))
sayfa(2, os.path.join(O, 'karsilastirma-buyuk.png'))
print('tamam', O)
