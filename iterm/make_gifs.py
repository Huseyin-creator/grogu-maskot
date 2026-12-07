# Blender karelerini iTerm arka planına (Dracula #282a36) oturtup GIF yapar.
import glob, os, sys
from PIL import Image
SRC = os.path.expanduser('~/Desktop/maskot/blender/render/anim'); DST = os.path.expanduser('~/Desktop/maskot/iterm/gif')
BG = (40, 42, 54, 255)
for d in sorted(glob.glob(SRC + '/*/')):
    name = os.path.basename(d.rstrip('/')); frames = []
    for f in sorted(glob.glob(d + '*.png')):
        im = Image.open(f).convert('RGBA'); bg = Image.new('RGBA', im.size, BG); bg.alpha_composite(im)
        frames.append(bg.convert('RGB').quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE))
    frames[0].save(f'{DST}/{name}.gif', save_all=True, append_images=frames[1:], duration=83, loop=0, optimize=True, disposal=1)
    print(name, len(frames), os.path.getsize(f'{DST}/{name}.gif') // 1024, 'KB')
