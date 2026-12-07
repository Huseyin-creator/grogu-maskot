"""Export the Grogu collection: 2x GIFs, 1x overlay PNG frames and a contact sheet.

Reuses the pose renderer of export-mascot-gifs.py (requires Pillow).
    python scripts/export-grogu.py [output-root]
output-root defaults to ../grogu next to this project.
"""
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('mascot_gifs', ROOT / 'scripts' / 'export-mascot-gifs.py')
gifs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gifs)

OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT.parent / 'grogu'
GIF_DIR = ROOT / 'public' / 'mascot' / 'grogu' / 'gifs'
TERMINAL_HOLD_MS = 1000  # One-shot states hold their final pose; players keep it after the last frame.

# Overlay contract names -> source activity, optional frame slice and loop override.
ALIASES = {
    'idle': ('idle', None, None),
    'walking': ('walking', None, None),
    'thinking': ('thinking', None, None),
    'tool_running': ('using-tool', None, None),
    'tool_success': ('done', ('until', 1.75), False),
    'tool_failure': ('error', None, None),
    'question': ('waiting-for-you', None, None),
    'permission': ('greeting', ('from-index', 4), True),
    'subagent_running': ('directing-helpers', None, None),
    'done': ('done', None, False),
    'auth_success': ('greeting', None, False),
    'asleep': ('asleep', None, None),
}


def source_states():
    script = """
        import { readFileSync } from 'node:fs';
        import { buildGroguStates } from './scripts/grogu-pixel-art.mjs';
        const reference = JSON.parse(readFileSync('src/components/claude-mascot/reference-artwork.json'));
        console.log(JSON.stringify(buildGroguStates(reference)));
    """
    return json.loads(subprocess.check_output(['node', '--input-type=module', '-e', script], cwd=ROOT, text=True))


def palette_for(states):
    values = sorted({gifs.ImageColor.getrgb(s['fill']) for st in states for f in st['frames'] for s in f['shapes']})
    colors = {color: index + 1 for index, color in enumerate(values)}
    palette = [0, 0, 0] + [v for color in values for v in color]
    return colors, palette + [0] * (768 - len(palette))


def render(state, shapes, colors, palette):
    gifs.SCALE = 1
    try:
        image = gifs.render_pose(state, shapes, colors, palette)
    finally:
        gifs.SCALE = 2
    image.info['transparency'] = 0  # palette index 0 is the empty canvas
    return image.convert('RGBA')


def timeline(state, cut=None):
    """Frames as (start_ms, shapes) plus total duration, honouring an alias slice."""
    frames = [(f['time'], f['shapes']) for f in state['frames']]
    duration = state['duration']
    if cut and cut[0] == 'until':
        kept = [f for f in frames if f[0] < cut[1]]
        frames, duration = kept + [(cut[1], state['frames'][-1]['shapes'])], cut[1]
    elif cut and cut[0] == 'from-index':
        start = frames[cut[1]][0]
        frames = [(t - start, s) for t, s in frames[cut[1]:]]
        duration -= start
    return [(round(t * 1000), s) for t, s in frames], round(duration * 1000)


def export_frames(name, state, colors, palette, cut=None, loop=None):
    loop = state['loop'] if loop is None else loop
    frames, total = timeline(state, cut)
    images, durations = [], []
    for i, (start, shapes) in enumerate(frames):
        end = frames[i + 1][0] if i + 1 < len(frames) else total
        hold = end - start
        image = render(state, shapes, colors, palette)
        if images and image.tobytes() == images[-1].tobytes():
            durations[-1] += hold
            continue
        images.append(image)
        durations.append(hold)
    if not loop:
        durations[-1] = max(durations[-1], TERMINAL_HOLD_MS)
    # Drop zero-length holds (a pose replaced at the same instant).
    pairs = [(im, d) for im, d in zip(images, durations) if d > 0]
    folder = OUT / 'overlay-frames' / name
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    files = []
    for index, (image, _) in enumerate(pairs):
        file = f'{index:02d}.png'
        image.save(folder / file)
        files.append(file)
    return {'frames': files, 'durationsMs': [d for _, d in pairs], 'loop': loop}


def contact_sheet(states, colors, palette):
    columns, cell_w, cell_h, label = 8, 240, 220, 18
    rows = -(-len(states) // columns)
    sheet = Image.new('RGBA', (columns * cell_w, rows * (cell_h + label)), (233, 236, 228, 255))
    pen = ImageDraw.Draw(sheet)
    for i, state in enumerate(states):
        frames = state['frames']
        pick = state.get('reducedFrame')
        if pick is None or pick == 0:
            pick = len(frames) // 2
        if state['id'] == 'done':
            pick = next(k for k, f in enumerate(frames) if f['time'] >= 3.4)
        x, y = i % columns * cell_w, i // columns * (cell_h + label)
        if (i // columns + i % columns) % 2:
            pen.rectangle((x, y, x + cell_w - 1, y + cell_h - 1), fill=(222, 226, 215, 255))
        image = render(state, frames[pick]['shapes'], colors, palette)
        sheet.alpha_composite(image, (x, y))
        pen.text((x + 6, y + cell_h + 3), f"{i + 1:02d} {state['id']}", fill=(30, 34, 26, 255))
    return sheet


def main():
    states = source_states()
    by_id = {s['id']: s for s in states}
    colors, palette = palette_for(states)

    GIF_DIR.mkdir(parents=True, exist_ok=True)
    gifs.DESTINATION = GIF_DIR
    gif_results = [gifs.export_state({**s, 'name': s['id']}) for s in states]
    (GIF_DIR / 'manifest.json').write_text(json.dumps({'background': 'transparent', 'scale': 2, 'sampleRate': 50,
        'states': gif_results}, indent=2) + '\n', encoding='utf-8')

    manifest = {'canvas': {'width': states[0]['viewBox'][2], 'height': states[0]['viewBox'][3]}, 'states': {}}
    for alias, (source, cut, loop) in ALIASES.items():
        manifest['states'][alias] = export_frames(alias, by_id[source], colors, palette, cut, loop)
    for state in states:
        if state['id'] not in manifest['states']:
            manifest['states'][state['id']] = export_frames(state['id'], state, colors, palette)
    (OUT / 'overlay-frames' / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')

    preview = OUT / 'preview'
    preview.mkdir(parents=True, exist_ok=True)
    contact_sheet(states, colors, palette).save(preview / 'contact-sheet.png')
    for name in ['walking', 'thinking', 'done']:
        shutil.copyfile(GIF_DIR / f'{name}.gif', preview / f'{name}.gif')
    print(f"Exported {len(gif_results)} Grogu GIFs, {len(manifest['states'])} overlay states and a contact sheet to {OUT}")


if __name__ == '__main__':
    main()
