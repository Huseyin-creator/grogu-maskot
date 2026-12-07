import json, sys
from PIL import Image, ImageDraw
from grogu24 import GRID, PAL
S = 12; BG = (40, 42, 54)
def hexc(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def draw(grid, colorOf):
    h, w = len(grid), len(grid[0]); im = Image.new('RGB', (w*S, h*S), BG); d = ImageDraw.Draw(im)
    for y, row in enumerate(grid):
        for x, v in enumerate(row):
            c = colorOf(v)
            if c: d.rectangle([x*S, y*S, x*S+S-1, y*S+S-1], fill=hexc(c))
    return im
p = json.load(open(sys.argv[1])); pal = p['sprite']['palette']
old = draw(p['sprites']['idle_1'], lambda v: pal[v])
new = draw(GRID, lambda v: PAL[v])
ref = Image.open(sys.argv[2]).convert('RGBA'); ref.thumbnail((288*2, 288*2))
bg = Image.new('RGB', ref.size, BG); bg.paste(ref, mask=ref.split()[3]); ref = bg.resize((ref.width*288//ref.height, 288))
pad = 40; W = old.width + new.width + ref.width + pad*4; H = 288 + pad*2 + 30
out = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(out); x = pad
for im, label in ((old, 'şimdiki 16x16'), (new, 'yeni 24x24'), (ref, '3D model (referans)')):
    out.paste(im, (x, pad + 288 - im.height)); d.text((x, pad + 288 + 10), label, fill=(200, 200, 210)); x += im.width + pad
out.save(sys.argv[3]); print('ok', out.size)
