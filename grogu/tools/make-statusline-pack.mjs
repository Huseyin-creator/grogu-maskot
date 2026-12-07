// Hand-drawn 16x16 Grogu for claude-code-mascot-statusline (pack spec v2), v2 proportions:
// a small round head (~45%) over a bell-shaped robe with the hands in front.
//   node make-statusline-pack.mjs [variant A|B|C] [output dir]
// Defaults: the chosen variant, written to
// ~/.claude/plugins/claude-code-mascot-statusline/packs/grogu/pack.json
// The v1 pack is kept next to this script as pack-v1.json.
import { mkdirSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import path from 'node:path';

export const CHOSEN = 'A';
const palette = [null, '#2B3324', '#8DB36B', '#6B8F4E', '#D99A8E', '#111111', '#FFFDF5',
  '#9A8F80', '#6F6558', '#CFC6B4', '#5EC4C0', '#3AAB7C', '#D94A3D', '#F3C969', '#8E8A84', '#B3A998'];
const key = { '.': 0, S: 2, D: 3, P: 4, E: 5, W: 6, R: 7, r: 8, C: 9, B: 10, G: 11, X: 12, Y: 13, K: 14, L: 15 };

// Each variant: base grid plus anchors (eyes = top-left of each 2x2 eye, front hands,
// ear-tip cells per pose, the raised right arm, the hand-to-mouth arm and prop spots).
// Head rows 3-8 (6 rows) over robe rows 9-15 (7 rows): about 45:55. Rows 0-2 stay free
// for the hovering stone and the ?/! glyphs.
const A = {
  note: 'head 8 px, thin ears pointing down-out, dark sleeves leading to 2 px hands',
  base: [
    '................',
    '................',
    '................',
    '.....SSSSSS.....',
    '....SSSSSSSS....',
    '.SPPSSSSSSSSPPS.',
    'SS..SWESSWES..SS',
    '....SEESSEES....',
    '.....SSDDSS.....',
    '....CCCSSCCC....',
    '...rRRRCCRRRr...',
    '...rRRRRRRRRr...',
    '..rrrSSRRSSrrr..',
    '..RRRRRRRRRRRR..',
    '.RRRRRRRRRRRRRR.',
    '...SS......SS...',
  ],
  eyes: [[6, 5], [6, 9]], mouth: [[8, 7], [8, 8]],
  handR: [[12, 9], [12, 10]], sleeveR: [[12, 11], [12, 12], [12, 13], [10, 12], [11, 12]],
  ear: { rest: [[6, 0], [6, 1]], up: [[4, 0], [4, 1]], down: [[6, 1], [7, 0]] },
  raise: [[11, 13, 'R'], [10, 13, 'R'], [9, 13, 'R'], [8, 13, 'R'], [7, 13, 'S'], [7, 14, 'S']],
  stone: [[[1, 7], [1, 8]], [[0, 7], [0, 8]], [[0, 8], [0, 9]]],
  toMouth: [[11, 12, 'r'], [10, 11, 'r'], [9, 10, 'S'], [9, 11, 'S']], cookieMouth: [[8, 9], [8, 10]],
  cookieHold: [[11, 9], [11, 10]], crumb: [[13, 8], [14, 9]],
  ask: [[0, 12], [0, 13], [1, 14], [2, 13], [4, 13]], bang: [[0, 13], [1, 13], [3, 13]],
};
const VARIANTS = {
  A,
  // B: 10-wide head, long flat ears with a drooping tip, light sleeves.
  B: { ...A,
    note: 'head 10 px, long flat ears, light sleeves',
    base: [
      '................',
      '................',
      '................',
      '....SSSSSSSS....',
      '...SSSSSSSSSS...',
      'SPPSSSSSSSSSSPPS',
      'S..SWESSSSWES..S',
      '...SEESSSSEES...',
      '....SSSDDSSS....',
      '....CCCSSCCC....',
      '...LRRRCCRRRL...',
      '..LLRRRRRRRRLL..',
      '..RLLSSRRSSLLR..',
      '..RRRRRRRRRRRR..',
      '.RRRRRRRRRRRRRR.',
      '...SS......SS...',
    ],
    eyes: [[6, 4], [6, 10]],
    sleeveR: [[12, 11], [12, 12], [11, 12], [11, 13], [10, 12]],
    ear: { rest: [[6, 0]], up: [[4, 0]], down: [[6, 0], [7, 0]] },
    raise: [[11, 13, 'L'], [10, 13, 'L'], [9, 13, 'L'], [8, 13, 'L'], [7, 13, 'S'], [7, 14, 'S']],
  },
  // C: 8-wide head, two-row ears with pink inside, 2x2 hands.
  C: { ...A,
    note: 'head 8 px, two-row ears with pink, 2x2 hands',
    base: [
      '................',
      '................',
      '................',
      '.....SSSSSS.....',
      '.SS.SSSSSSSS.SS.',
      'SPPPSSSSSSSSPPPS',
      '....SWESSWES....',
      '....SEESSEES....',
      '.....SSDDSS.....',
      '....CCCSSCCC....',
      '...rRRRCCRRRr...',
      '..rrrSSRRSSrrr..',
      '..RRRSSRRSSRRR..',
      '..RRRRRRRRRRRR..',
      '.RRRRRRRRRRRRRR.',
      '...SS......SS...',
    ],
    handR: [[11, 9], [11, 10], [12, 9], [12, 10]], sleeveR: [[11, 11], [11, 12], [11, 13], [10, 12]],
    ear: { rest: [[5, 0]], up: [[3, 0]], down: [[6, 0]] },
    cookieHold: [[10, 9], [10, 10]],
  },
};

export function buildPack(name = CHOSEN) {
  const v = VARIANTS[name];
  if (!v) throw new Error(`Unknown variant ${name}`);
  const mirror = cells => cells.map(([r, c, ch]) => [r, 15 - c, ch]);
  const grid = () => v.base.map(row => [...row]);
  const put = (g, cells, ch) => { for (const [r, c] of cells) if (r >= 0 && r < 16 && c >= 0 && c < 16) g[r][c] = ch; return g; };
  const draw = (g, cells) => { for (const [r, c, ch] of cells) g[r][c] = ch; return g; };
  const eyeCells = (dr, dc) => v.eyes.map(([r, c]) => [r + dr, c + dc]);
  const closed = g => put(put(g, [...eyeCells(0, 0), ...eyeCells(0, 1)], 'S'), [...eyeCells(1, 0), ...eyeCells(1, 1)], 'E');
  const happy = g => put(put(g, [...eyeCells(0, 0), ...eyeCells(0, 1)], 'E'), [...eyeCells(1, 0), ...eyeCells(1, 1)], 'S');
  const lookUp = g => put(put(g, eyeCells(0, 0), 'E'), eyeCells(0, 1), 'W');
  const ear = (g, side, pose) => {
    const map = cells => side === 'left' ? cells : mirror(cells);
    put(g, map(v.ear.rest), '.');
    return put(g, map(v.ear[pose]), 'S');
  };
  const ears = (g, pose) => ear(ear(g, 'left', pose), 'right', pose);
  // Lifting an arm folds its front hand and sleeve back into the robe.
  const freeRight = g => put(put(g, v.handR, 'R'), v.sleeveR, 'R');
  const raiseRight = g => draw(freeRight(g), v.raise);
  const raiseLeft = g => draw(put(put(g, mirror(v.handR), 'R'), mirror(v.sleeveR), 'R'), mirror(v.raise));
  const handToMouth = g => draw(freeRight(g), v.toMouth);
  const shiftLeft = g => g.map(row => [...row.slice(1), '.']);
  const check = g => put(g, [[1, 11], [2, 12], [1, 13], [0, 14]], 'G');
  const stoneAt = (g, i) => put(g, v.stone[i], 'K');
  const { ask, bang } = v;

  const sprites = {
    idle_1: grid(),
    idle_2: closed(grid()),
    idle_3: ear(grid(), 'left', 'up'),
    idle_4: ears(grid(), 'down'),
    // Thinking: the right hand is raised and a small stone hovers above the palm.
    thinking_1: stoneAt(closed(raiseRight(grid())), 0),
    thinking_2: stoneAt(closed(raiseRight(grid())), 1),
    thinking_3: stoneAt(closed(raiseRight(ears(grid(), 'down'))), 1),
    thinking_4: stoneAt(lookUp(raiseRight(grid())), 2),
    tool_1: put(raiseLeft(grid()), [[5, 2], [6, 1]], 'Y'),
    tool_2: put(grid(), [[12, 0], [13, 0], [10, 1]], 'Y'),
    tool_3: put(happy(grid()), [[11, 15], [13, 15]], 'Y'),
    ok_1: happy(ears(grid(), 'up')),
    ok_2: check(happy(ears(grid(), 'up'))),
    fail_1: put(closed(ears(grid(), 'down')), [[9, 15], [10, 15], [12, 15]], 'X'),
    fail_2: shiftLeft(put(closed(ears(grid(), 'down')), [[9, 15], [10, 15], [12, 15]], 'X')),
    question_1: put(ear(ear(grid(), 'right', 'up'), 'left', 'down'), ask, 'Y'),
    question_2: put(closed(ear(ear(grid(), 'right', 'up'), 'left', 'down')), ask, 'Y'),
    permission_1: put(raiseRight(grid()), bang, 'Y'),
    permission_2: put(happy(raiseRight(grid())), bang, 'Y'),
    sub_1: put(put(grid(), [[13, 0], [14, 0]], 'S'), [[14, 15], [15, 15]], 'S'),
    sub_2: put(put(grid(), [[14, 0], [15, 0]], 'S'), [[13, 15], [14, 15]], 'S'),
    sub_3: put(happy(put(put(grid(), [[14, 0], [15, 0]], 'S'), [[14, 15], [15, 15]], 'S')), [[12, 0], [12, 15]], 'D'),
    // Done: a turquoise cookie goes from the hand to the mouth, gets chewed, a crumb falls.
    done_1: put(grid(), v.cookieHold, 'B'),
    done_2: put(happy(handToMouth(grid())), v.cookieMouth, 'B'),
    done_3: put(put(closed(ears(handToMouth(grid()), 'up')), v.cookieMouth.slice(0, 1), 'B'), v.mouth, 'E'),
    done_4: put(happy(ears(grid(), 'up')), v.crumb, 'B'),
    auth_1: happy(raiseRight(ears(grid(), 'up'))),
    auth_2: check(happy(raiseRight(ears(grid(), 'up')))),
  };

  return {
    name: 'grogu', specVersion: 2, displayName: 'Grogu',
    author: 'private', description: `Green foundling, hand-drawn at 16x16 (v2 ${name}: ${v.note}). Private use.`,
    sprite: { width: 16, height: 16, palette, renderMode: 'half-block', pixelWidth: 2, offsetX: 0 },
    states: {
      idle: ['idle_1', 'idle_2', 'idle_3', 'idle_4'],
      thinking: ['thinking_1', 'thinking_2', 'thinking_3', 'thinking_4'],
      tool_running: ['tool_1', 'tool_2', 'tool_3'],
      tool_success: ['ok_1', 'ok_2'],
      tool_failure: ['fail_1', 'fail_2'],
      question: ['question_1', 'question_2'],
      permission: ['permission_1', 'permission_2'],
      subagent_running: ['sub_1', 'sub_2', 'sub_3'],
      done: ['done_1', 'done_2', 'done_3', 'done_4'],
      auth_success: ['auth_1', 'auth_2'],
    },
    sprites: Object.fromEntries(Object.entries(sprites).map(([sprite, g]) => {
      if (g.length !== 16) throw new Error(`${sprite}: ${g.length} rows`);
      return [sprite, g.map(row => {
        if (row.length !== 16) throw new Error(`${sprite}: row width ${row.length}`);
        return row.map(ch => { if (!(ch in key)) throw new Error(`${sprite}: unknown cell ${ch}`); return key[ch]; });
      })];
    })),
    fallbacks: { unknown: 'idle_1', noColor: 'idle_1', narrow: 'idle_1' },
    timing: { idleFramePeriodMs: 1200, thinkingFramePeriodMs: 500, toolFramePeriodMs: 250, doneHoldMs: 2500,
      successHoldMs: 1600, failureHoldMs: 1800, authHoldMs: 2000 },
    meta: { license: 'private', tags: ['pixel', 'grogu', 'private'], variant: name },
  };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const name = process.argv[2] || CHOSEN;
  const out = process.argv[3] || path.join(homedir(), '.claude/plugins/claude-code-mascot-statusline/packs/grogu');
  const pack = buildPack(name);
  mkdirSync(out, { recursive: true });
  writeFileSync(path.join(out, 'pack.json'), JSON.stringify(pack, null, 2) + '\n');
  console.log(`Wrote variant ${name} (${Object.keys(pack.sprites).length} sprites) to ${out}/pack.json`);
}
