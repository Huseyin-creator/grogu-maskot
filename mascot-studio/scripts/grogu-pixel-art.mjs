// Grogu is a separate pixel character. It reuses every Clawd story, prop and
// frame time: the Clawd actor blocks are tagged during the build, then replaced
// with Grogu's ears, head, robe, sleeves and feet anchored to the same pose.
import { buildStates, drawMascot, setActorFill } from './mascot-pixel-art.mjs';
import { setStoryActorFill } from './mascot-story-kit.mjs';
import { buildGroguStories } from './grogu-gag-stories.mjs';

const TAG = '#DD775A';
const CORAL = '#DD775B';
export const GROGU = {
  skin: '#9DB98A', shade: '#7B9868', light: '#B7CFA5', ear: '#D8A99D', earDeep: '#BD8B80',
  robe: '#A99A80', robeDark: '#837560', robeLight: '#BFB29B', stitch: '#6C5241',
  collar: '#D3C7AC', collarDark: '#AD9E82', collarLight: '#E4DAC4', sleeve: '#B4A68C',
  ink: '#1E130D', pupil: '#0E0805', shine: '#FFFDF5', nail: '#6E7F55',
  cookie: '#5EC4C0', cookieDark: '#3E9C98',
};
const VIEW = [-20, -40, 240, 220];
const rect = (x, y, w, h, fill) => ({ x, y, w, h, fill });
const isInk = fill => ['#000', '#000000', 'black'].includes(String(fill).toLowerCase());
const isCoral = fill => String(fill).toUpperCase() === CORAL;
function bounds(shape) {
  if (!shape.points) return { x: shape.x, y: shape.y, w: shape.w, h: shape.h };
  const xs = shape.points.map(p => p[0]), ys = shape.points.map(p => p[1]);
  const x = Math.round(Math.min(...xs)), y = Math.round(Math.min(...ys));
  return { x, y, w: Math.round(Math.max(...xs)) - x, h: Math.round(Math.max(...ys)) - y };
}
function union(boxes) {
  const x = Math.min(...boxes.map(b => b.x)), y = Math.min(...boxes.map(b => b.y));
  return { x, y, w: Math.max(...boxes.map(b => b.x + b.w)) - x, h: Math.max(...boxes.map(b => b.y + b.h)) - y };
}

// Ears: long pointed polygons that sweep out and slightly up, pink inside; each
// side lifts or droops on its own.
const EAR_LIFT = { rest: [0, 0], up: [-4, -12], down: [4, 12] };
function ears(hx, hy, hw, [leftPose, rightPose]) {
  const side = pose => {
    const [mid, tip] = EAR_LIFT[pose] || EAR_LIFT.rest;
    return [
      { points: [[hx + 4, hy - 1], [hx - 22, hy + 1 + mid], [hx - 56, hy - 6 + tip], [hx - 50, hy + 1 + tip], [hx - 26, hy + 15 + mid], [hx + 4, hy + 22]], fill: GROGU.skin },
      { points: [[hx + 1, hy + 4], [hx - 22, hy + 5 + mid], [hx - 47, hy - 2 + tip], [hx - 24, hy + 11 + mid], [hx + 1, hy + 16]], fill: GROGU.ear },
      { points: [[hx - 2, hy + 8], [hx - 20, hy + 8 + mid], [hx - 36, hy + 2 + Math.round(tip * 0.8)], [hx - 20, hy + 11 + mid], [hx - 2, hy + 13]], fill: GROGU.earDeep },
    ];
  };
  const cx2 = 2 * hx + hw;
  const mirror = s => ({ ...s, points: s.points.map(([x, y]) => [cx2 - x, y]) });
  return [...side(leftPose), ...side(rightPose).map(mirror)];
}

// Rows of [half width, height] stacked from `top`, centred on cx.
function rows(cx, top, list, fill) {
  let y = top;
  return list.map(([half, h]) => { const r = rect(Math.round(cx - half), y, Math.round(half * 2), h, fill); y += h; return r; });
}

function body({ hx, hy, hw, rx, rw, robeBottom, feet, earPose }) {
  const robeTop = hy + 30;
  const lower = Math.max(robeTop + 16, robeBottom);
  const cx = hx + hw / 2, rcx = rx + rw / 2;
  const stitches = [];
  for (let y = robeTop + 14; y < lower - 7; y += 6) stitches.push(rect(Math.round(rcx) + 3, y, 2, 3, GROGU.stitch));
  return [
    ...feet,
    ...ears(hx, hy, hw, earPose),
    // Robe: narrow shoulders, wider skirt, a fold and a stitched seam down the front.
    rect(rx + 6, robeTop, rw - 12, 16, GROGU.robe),
    rect(rx + 2, robeTop + 16, rw - 4, lower - robeTop - 16, GROGU.robe),
    rect(rx, lower - 14, rw, 14, GROGU.robe),
    rect(rx + 2, robeTop + 16, 5, lower - robeTop - 20, GROGU.robeDark),
    rect(rx + rw - 9, robeTop + 18, 4, lower - robeTop - 24, GROGU.robeLight),
    rect(Math.round(rcx) - 1, robeTop + 12, 3, lower - robeTop - 16, GROGU.robeDark),
    ...stitches,
    rect(rx, lower - 4, rw, 4, GROGU.robeDark),
    // Head: high rounded dome, broad at the eyes, cheeks tapering into the collar.
    ...rows(cx, hy - 22, [[10, 2], [18, 2], [24, 2], [29, 2], [33, 2], [36, 3], [39, 3], [41, 4], [42, 4]], GROGU.skin),
    rect(hx, hy, hw, 18, GROGU.skin),
    ...rows(cx, hy + 18, [[41, 3], [38, 3], [34, 3], [28, 3], [20, 3]], GROGU.skin),
    rect(Math.round(cx - 12), hy - 19, 24, 2, GROGU.light), rect(Math.round(cx - 24), hy - 14, 10, 2, GROGU.light),
    // Brow wrinkles, a small nose and nostrils, a small mouth.
    rect(Math.round(cx - 16), hy - 9, 11, 2, GROGU.shade), rect(Math.round(cx + 5), hy - 9, 11, 2, GROGU.shade),
    rect(Math.round(cx - 6), hy - 5, 12, 2, GROGU.shade),
    rect(Math.round(cx - 3), hy + 9, 6, 3, GROGU.light),
    rect(Math.round(cx - 5), hy + 12, 3, 2, GROGU.shade), rect(Math.round(cx + 2), hy + 12, 3, 2, GROGU.shade),
    rect(Math.round(cx - 5), hy + 19, 10, 2, GROGU.shade),
    // Thick wrapped collar: wider than the shoulders, light top edge and a fold.
    rect(Math.round(cx - 34), hy + 23, 68, 4, GROGU.collar),
    rect(Math.round(cx - 42), hy + 26, 84, 4, GROGU.collar),
    rect(Math.round(cx - 47), hy + 30, 94, 11, GROGU.collar),
    rect(Math.round(cx - 44), hy + 41, 88, 3, GROGU.collar),
    rect(Math.round(cx - 32), hy + 23, 26, 2, GROGU.collarLight), rect(Math.round(cx - 44), hy + 30, 14, 2, GROGU.collarLight),
    { points: [[cx + 2, hy + 25], [cx + 12, hy + 25], [cx + 30, hy + 43], [cx + 18, hy + 43]], fill: GROGU.collarDark },
    { points: [[cx + 4, hy + 25], [cx + 10, hy + 25], [cx + 26, hy + 41], [cx + 20, hy + 41]], fill: GROGU.collarLight },
    rect(Math.round(cx - 44), hy + 42, 88, 3, GROGU.collarDark),
    rect(Math.round(cx - 30), hy + 34, 2, 2, GROGU.collarDark), rect(Math.round(cx - 16), hy + 37, 2, 2, GROGU.collarDark),
    rect(Math.round(cx - 22), hy + 29, 2, 2, GROGU.collarDark), rect(Math.round(cx + 36), hy + 33, 2, 2, GROGU.collarDark),
  ];
}

// Big dark eyes with a brown rim, a large and a small highlight. `gx`/`gy` move the pupil.
export function eye(x, y, style = 'open', gx = 0, gy = 0) {
  const px = Math.max(-3, Math.min(3, Math.round(gx * 0.6))), py = Math.max(-3, Math.min(3, Math.round(gy * 0.6)));
  if (style === 'closed') return [rect(x, y + 8, 4, 3, GROGU.ink), rect(x + 3, y + 10, 14, 3, GROGU.ink), rect(x + 16, y + 8, 4, 3, GROGU.ink)];
  if (style === 'happy') return [rect(x, y + 10, 4, 4, GROGU.ink), rect(x + 3, y + 7, 14, 3, GROGU.ink), rect(x + 16, y + 10, 4, 4, GROGU.ink)];
  if (style === 'squint') return [rect(x - 1, y + 5, 22, 2, GROGU.shade), rect(x, y + 7, 20, 7, GROGU.ink),
    rect(x + 5 + px, y + 8, 10, 5, GROGU.pupil), rect(x + 5 + px, y + 8, 3, 2, GROGU.shine)];
  return [rect(x + 3, y, 14, 18, GROGU.ink), rect(x, y + 3, 20, 12, GROGU.ink), rect(x + 1, y + 1, 18, 16, GROGU.ink),
    rect(x + 4 + px, y + 3 + py, 12, 12, GROGU.pupil),
    rect(x + 4 + px, y + 3 + py, 5, 5, GROGU.shine), rect(x + 13 + px, y + 12 + py, 2, 2, GROGU.shine)];
}

// A small three-finger hand on the ~5px block scale: a palm plus a fingertip band split
// by two shade lines, with the middle finger a little longer. `dir` is where the
// fingers point: 'left', 'right' or 'up'.
export function hand(x, y, dir) {
  if (dir === 'up') return [rect(x + 1, y + 5, 10, 10, GROGU.skin), rect(x, y + 1, 3, 6, GROGU.skin),
    rect(x + 4, y - 2, 4, 8, GROGU.skin), rect(x + 9, y + 1, 3, 6, GROGU.skin),
    rect(x + 4, y - 2, 4, 1, GROGU.nail), rect(x + 3, y + 7, 1, 4, GROGU.shade), rect(x + 8, y + 7, 1, 4, GROGU.shade)];
  if (dir === 'open-right' || dir === 'open-left') {
    // Spread palm for the Force: fingers fan out, thumb up.
    const r = dir === 'open-right';
    const X = (dx, w) => r ? x + dx : x + 15 - dx - w;
    return [rect(X(0, 10), y + 1, 10, 10, GROGU.skin), rect(X(8, 5), y - 1, 5, 3, GROGU.skin), rect(X(12, 3), y - 4, 3, 4, GROGU.skin),
      rect(X(9, 8), y + 4, 8, 3, GROGU.skin), rect(X(8, 5), y + 9, 5, 3, GROGU.skin), rect(X(12, 3), y + 11, 3, 3, GROGU.skin),
      rect(X(2, 3), y - 3, 3, 4, GROGU.skin), rect(X(4, 5), y + 4, 5, 1, GROGU.shade)];
  }
  const r = dir === 'right';
  const X = (dx, w) => r ? x + dx : x + 15 - dx - w;
  return [rect(X(0, 11), y, 11, 12, GROGU.skin), rect(X(10, 6), y, 6, 3, GROGU.skin), rect(X(10, 7), y + 4, 7, 3, GROGU.skin),
    rect(X(10, 5), y + 8, 5, 3, GROGU.skin), rect(X(8, 3), y + 3, 3, 1, GROGU.shade), rect(X(8, 3), y + 7, 3, 1, GROGU.shade)];
}
// Where the wrist meets a hand, so a sleeve can be run up to it.
const wrist = (x, y, dir) => dir === 'up' ? [x + 6, y + 14] : dir === 'right' || dir === 'open-right' ? [x + 2, y + 6] : [x + 13, y + 6];
const flip = dir => dir === 'right' ? 'left' : dir === 'left' ? 'right' : dir;

// One arm in robe coordinates (robe left edge rx, robe top ry, centre cx). Arms are
// authored for the left side and mirrored. `spec` is 'rest' (sleeve down the side,
// forearm across the front, hand at the belly) or { hand: [x, y], dir } in left-side
// coordinates for the default robe (rx 55, ry 100); the sleeve steps out to it in
// 14px blocks. Returns { sleeve, hand } so props can sit between the two.
export function arm(side, spec, { rx = 55, ry = 100, cx = 97.5 } = {}) {
  const ox = rx - 55, oy = ry - 100;
  let sleeve = [rect(48, 103, 14, 20, GROGU.robe)], palm;
  if (spec === 'rest') {
    sleeve.push(rect(51, 116, 30, 13, GROGU.sleeve), rect(71, 114, 9, 17, GROGU.collar), rect(71, 129, 9, 2, GROGU.collarDark), rect(54, 129, 17, 3, GROGU.robeDark));
    palm = hand(77, 117, 'right');
  } else {
    const [hx, hy] = spec.hand, [wx, wy] = wrist(hx, hy, spec.dir);
    const steps = Math.max(1, Math.ceil(Math.hypot(wx - 55, wy - 122) / 9));
    for (let i = 0; i <= steps; i++) {
      const px = Math.round(55 + (wx - 55) * i / steps), py = Math.round(122 + (wy - 122) * i / steps);
      sleeve.push(rect(px - 7, py - 7, 14, 14, i === steps ? GROGU.collar : GROGU.sleeve));
    }
    palm = hand(hx, hy, spec.dir);
  }
  const move = s => ({ ...s, x: s.x + ox, y: s.y + oy });
  const mirror = s => ({ ...s, x: Math.round(2 * cx - s.x - s.w) });
  sleeve = sleeve.map(move); palm = palm.map(move);
  if (side === 'right') { sleeve = sleeve.map(mirror); palm = palm.map(mirror); }
  return { sleeve, hand: palm };
}

function eyeStyle(eyes) {
  if (eyes.some(e => e.w === 10 && e.h === 6)) return 'happy';
  if (eyes.some(e => e.w >= 10 && e.h <= 6)) return 'closed';
  return 'open';
}

// Split one Clawd frame into actor parts and props, then rebuild it as Grogu.
function analyse(shapes) {
  const tagTorso = shapes.some(s => s.fill === TAG && !s.points && s.w >= 80);
  const actorish = s => s.fill === TAG || (isCoral(s.fill)
    && (!tagTorso || (!s.points && s.w === 11 && s.y >= 125)));
  const actor = shapes.map((shape, index) => ({ shape, index, b: bounds(shape) })).filter(o => actorish(o.shape));
  let torso = actor.filter(o => o.b.w >= 80);
  if (!torso.length) torso = actor.filter(o => o.b.w * o.b.h >= 1500);
  if (!torso.length) return null;
  const tb = union(torso.map(o => o.b));
  const legs = actor.filter(o => !torso.includes(o) && o.b.y >= tb.y + tb.h - 12 && o.b.w <= 28 && o.b.h <= 35);
  const arms = actor.filter(o => !torso.includes(o) && !legs.includes(o));
  const eyes = shapes.map((shape, index) => ({ shape, index, b: bounds(shape) })).filter(o => isInk(o.shape.fill)
    && o.b.w <= 12 && o.b.h <= 12 && o.b.x >= tb.x - 3 && o.b.x + o.b.w <= tb.x + tb.w + 3
    && o.b.y >= tb.y && o.b.y + o.b.h <= tb.y + 48);
  const cx = tb.x + tb.w / 2;
  const leftLegs = legs.map(o => o.b).filter(b => b.x + b.w / 2 < cx), rightLegs = legs.map(o => o.b).filter(b => b.x + b.w / 2 >= cx);
  const outer = { left: leftLegs.sort((a, b) => a.x - b.x)[0], right: rightLegs.sort((a, b) => b.x + b.w - a.x - a.w)[0] };
  const floor = legs.length ? Math.max(...legs.map(o => o.b.y + o.b.h)) : 0;
  const lift = side => outer[side] ? floor - outer[side].y - outer[side].h : 0;
  const ordered = [...torso].sort((a, b) => a.b.y - b.b.y);
  const lean = torso.every(o => o.b.w >= 80) ? ordered[0].b.x - ordered[ordered.length - 1].b.x : 0;
  return { torso, tb, legs, arms, eyes, actor, outer, lift: { left: lift('left'), right: lift('right') }, lean };
}

function reskin(shapes, info, earPose) {
  if (!info) return shapes.map(s => isCoral(s.fill) || s.fill === TAG ? { ...s, fill: GROGU.shade } : s);
  const { torso, tb, legs, arms, eyes } = info;
  const sorted = [...torso].sort((a, b) => a.b.y - b.b.y);
  const wide = torso.every(o => o.b.w >= 80);
  const top = wide ? sorted[0].b : tb, bottom = wide ? sorted[sorted.length - 1].b : tb;
  const cx = tb.x + tb.w / 2;
  const floor = legs.length ? Math.max(...legs.map(o => o.b.y + o.b.h)) : tb.y + tb.h + 21;
  const feet = [];
  for (const [side, outer] of [[-1, info.outer.left], [1, info.outer.right]]) {
    if (!outer) continue;
    const lift = Math.round((floor - outer.y - outer.h) / 5) * 5;
    const center = side < 0 ? Math.min(outer.x + outer.w / 2, cx - 14) : Math.max(outer.x + outer.w / 2, cx + 14);
    feet.push(rect(Math.round(center - 9), floor - 7 - lift, 18, 7, GROGU.skin));
  }
  const parts = body({ hx: top.x, hy: top.y, hw: top.w, rx: bottom.x, rw: bottom.w,
    robeBottom: floor - 6, feet, earPose });
  // Sleeves keep the Clawd arm blocks; the outermost block ends in a small hand.
  const armShapes = new Map();
  for (const side of [-1, 1]) {
    const group = arms.filter(o => Math.sign(o.b.x + o.b.w / 2 - cx) === side || (o.b.x + o.b.w / 2 === cx && side === 1));
    const shoulderY = tb.y + 35;
    const far = group.reduce((best, o) => {
      const d = Math.hypot(o.b.x + o.b.w / 2 - cx, o.b.y + o.b.h / 2 - shoulderY);
      return !best || d > best.d ? { o, d } : best;
    }, null);
    // A resting Clawd arm (one 22x23 block) becomes a sleeve down the robe side
    // with the hand in front of the belly.
    if (group.length === 1 && group[0].b.w === 22 && group[0].b.h === 23) {
      const a = arm(side < 0 ? 'left' : 'right', 'rest', { rx: bottom.x, ry: top.y + 30, cx: bottom.x + bottom.w / 2 });
      armShapes.set(group[0].index, [...a.sleeve, ...a.hand]);
      continue;
    }
    for (const o of group) {
      const out = [rect(o.b.x, o.b.y, o.b.w, o.b.h, GROGU.robe)];
      if (far && far.o === o) {
        const up = o.b.y + o.b.h / 2 < shoulderY;
        const x = side > 0 ? o.b.x + o.b.w - 12 : o.b.x - (up ? 0 : 3);
        out.push(...(up ? hand(x, o.b.y - 2, 'up') : hand(x, o.b.y + o.b.h - 12, side > 0 ? 'right' : 'left')));
      }
      armShapes.set(o.index, out);
    }
  }
  const eyeIndex = new Set(eyes.map(o => o.index));
  // One Grogu eye per side, built from all the Clawd eye pieces on that side.
  const eyeOut = new Map(), eyeShift = [];
  for (const side of [-1, 1]) {
    const group = eyes.filter(o => Math.sign(o.b.x + o.b.w / 2 - cx) === side);
    if (!group.length) continue;
    const b = union(group.map(o => o.b));
    const happy = group.some(o => o.b.w === 10 && o.b.h === 6), closed = !happy && b.h <= 6;
    const raw = Math.round(b.y + b.h / 2 - 13), ey = Math.max(top.y - 4, Math.min(top.y + 3, raw));
    const ex = Math.round(b.x + b.w / 2 - 10), gy = raw - ey > 2 ? 5 : raw - ey < -2 ? -5 : 0;
    eyeOut.set(group[0].index, eye(ex, happy || closed ? ey - 2 : ey, happy ? 'happy' : closed ? 'closed' : 'open', 0, gy));
    eyeShift.push(ey + 9 - (b.y + b.h / 2));
  }
  // Sunglasses are drawn over Clawd's eyes, which sit lower than Grogu's: while they
  // are worn (over the eye area), lift the frames and lenses to Grogu's eyes.
  const glasses = new Set();
  if (eyeShift.length && eyes.length) {
    const eb = union(eyes.map(o => o.b));
    const parts = shapes.map((shape, index) => ({ shape, index, b: bounds(shape) })).filter(({ shape, b }) => !shape.points && (
      (isInk(shape.fill) && ((b.w === 27 && b.h === 19) || (b.w === 30 && b.h === 20) || (b.h === 5 && b.w >= 75 && b.w <= 90)))
      || ((shape.fill === '#5A7885' && b.w === 8 && b.h === 4) || (shape.fill === '#337FB7' && b.w === 10 && b.h === 5))));
    const lenses = parts.filter(o => !isInk(o.shape.fill) || o.b.h > 5);
    const worn = lenses.some(o => o.b.y < eb.y + eb.h && o.b.y + o.b.h > eb.y && o.b.x < eb.x + eb.w && o.b.x + o.b.w > eb.x);
    if (worn) for (const o of parts) if (o.b.y >= eb.y - 12 && o.b.y <= eb.y + eb.h + 6) glasses.add(o.index);
  }
  const lift = Math.round(eyeShift.reduce((a, b) => a + b, 0) / Math.max(1, eyeShift.length));
  const actorIndex = new Set(info.actor.map(o => o.index));
  const sleeves = new Set(), restArms = new Map(), armOf = arm, topBox = top, bottomBox = bottom;
  {
    const touch = (a, b) => a.x <= b.x + b.w + 2 && b.x <= a.x + a.w + 2 && a.y <= b.y + b.h + 2 && b.y <= a.y + a.h + 2;
    const loose = shapes.map((shape, index) => ({ shape, index, b: bounds(shape) }))
      .filter(o => !actorIndex.has(o.index) && !o.shape.points && isCoral(o.shape.fill) && o.b.w >= 10 && o.b.h >= 10);
    const chain = [], seen = new Set();
    let frontier = loose.filter(o => touch(o.b, tb));
    while (frontier.length) {
      frontier.forEach(o => { seen.add(o.index); chain.push(o); });
      frontier = loose.filter(o => !seen.has(o.index) && chain.some(c => touch(c.b, o.b)));
    }
    const cxT = tb.x + tb.w / 2, cyT = tb.y + tb.h / 2;
    const dist = o => Math.hypot(o.b.x + o.b.w / 2 - cxT, o.b.y + o.b.h / 2 - cyT);
    for (const side of [-1, 1]) {
      const arm = chain.filter(o => Math.sign(o.b.x + o.b.w / 2 - cxT) === side);
      // A lone resting Clawd arm block becomes Grogu's resting sleeve and hand.
      if (arm.length === 1 && arm[0].b.w === 22 && arm[0].b.h === 23) {
        const a = armOf(side < 0 ? 'left' : 'right', 'rest', { rx: bottomBox.x, ry: topBox.y + 30, cx: bottomBox.x + bottomBox.w / 2 });
        restArms.set(arm[0].index, [...a.sleeve, ...a.hand]);
        continue;
      }
      if (arm.length < 2) continue;
      const tip = Math.max(...arm.map(dist));
      arm.filter(o => dist(o) < tip - 1).forEach(o => sleeves.add(o.index));
    }
  }
  const out = [];
  let placed = false;
  shapes.forEach((shape, index) => {
    if (actorIndex.has(index)) {
      if (!placed) { out.push(...parts); placed = true; }
      if (armShapes.has(index)) out.push(...armShapes.get(index));
      return;
    }
    if (eyeIndex.has(index)) {
      if (eyeOut.has(index)) out.push(...eyeOut.get(index));
      return;
    }
    if (glasses.has(index)) { out.push({ ...shape, y: shape.y + lift }); return; }
    // Untagged coral arm pieces chained to the body become sleeve; the outermost piece
    // of each chain stays green as the hand. Thin lines, lone props and mini helpers
    // keep the shade green.
    if (isCoral(shape.fill) || shape.fill === TAG) {
      if (restArms.has(index)) { out.push(...restArms.get(index)); return; }
      const limb = sleeves.has(index);
      out.push({ ...shape, fill: limb ? GROGU.sleeve : GROGU.shade });
      return;
    }
    out.push(shape);
  });
  const [vx, vy, vw, vh] = VIEW;
  return out.flatMap(s => {
    if (s.points) return [s];
    const x = Math.max(vx, s.x), y = Math.max(vy, s.y), r = Math.min(vx + vw, s.x + s.w), b = Math.min(vy + vh, s.y + s.h);
    return r > x && b > y ? [{ ...s, x, y, w: r - x, h: b - y }] : [];
  });
}

// Ears follow the body one beat behind: they drag when Grogu rises, lift when
// he settles, droop with closed eyes and perk up with happy eyes.
function reskinFrames(frames) {
  const infos = frames.map(f => analyse(f.shapes));
  return frames.map((frame, i) => {
    const info = infos[i];
    let pose = ['rest', 'rest'];
    if (info) {
      const style = eyeStyle(info.eyes.map(o => o.b));
      const prev = infos[(i - 1 + frames.length) % frames.length];
      const dy = prev ? info.tb.y - prev.tb.y : 0, dx = prev ? info.tb.x - prev.tb.x : 0;
      const both = p => [p, p];
      if (style === 'closed') pose = both('down');
      else if (style === 'happy') pose = both('up');
      else if (dy <= -4) pose = both('down');
      else if (dy >= 4) pose = both('up');
      else if (info.lean) pose = info.lean > 0 ? ['up', 'down'] : ['down', 'up'];
      else if (Math.abs(dx) >= 4) pose = dx > 0 ? ['down', 'up'] : ['up', 'down'];
      else if (info.lift.left >= 5 || info.lift.right >= 5) pose = [info.lift.left >= 5 ? 'up' : 'rest', info.lift.right >= 5 ? 'up' : 'rest'];
    }
    return { ...frame, shapes: reskin(frame.shapes, info, pose) };
  });
}

// A round turquoise cookie on a 7x7 grid of 3px cells; `bites` (0-3) eat it from the
// upper right, 4 means gone.
const COOKIE = ['..###..', '.#####.', '##o####', '#####o#', '###o###', '.#####.', '..###..'];
const BITES = [[], [[0, 4], [0, 5], [1, 5], [1, 6], [2, 6], [0, 3], [1, 4]], null, null];
export function cookie(x, y, bites = 0) {
  if (bites >= 4) return [];
  const eaten = (r, c) => bites === 1 ? BITES[1].some(([a, b]) => a === r && b === c)
    : bites === 2 ? c >= 4 || (r <= 1 && c >= 3) : bites === 3 ? c >= 3 || r <= 1 || r >= 6 : false;
  return COOKIE.flatMap((row, r) => [...row].flatMap((ch, c) => ch === '.' || eaten(r, c) ? []
    : [rect(x + c * 3, y + r * 3, 3, 3, ch === 'o' ? GROGU.cookieDark : GROGU.cookie)]));
}

// Grogu's Done: the confetti burst, then a blue cookie, then the resting pose.
function groguDone(frames, draw) {
  // The measured confetti frames squash and split the Clawd torso; Grogu keeps
  // their jump height and confetti but uses his own block pose for the hop.
  const keep = frames.filter(f => f.time < 3).map((frame, i) => {
    const body = frame.shapes.filter(s => isCoral(s.fill));
    const props = frame.shapes.filter(s => !isCoral(s.fill) && !(isInk(s.fill) && s.w <= 12 && s.h <= 12 && s.y > 40));
    const floor = Math.max(...body.map(s => bounds(s).y + bounds(s).h));
    const dy = Math.max(-30, Math.min(0, Math.round((floor - 156) / 5) * 5));
    const arm = dy < 0 ? (i % 2 ? 'wave-out' : 'wave') : 'half-wave';
    return { ...frame, shapes: [...draw({ dy, eyes: 'happy', left: arm, right: arm, planted: dy === 0 }), ...props] };
  });
  const beats = [[3, 'open', 0], [3.4, 'happy', 1], [3.8, 'closed', 2], [4.2, 'happy', 3], [4.6, 'happy', 4]];
  const snack = beats.map(([time, eyes, bites]) => ({ time, shapes: [
    ...draw({ eyes, right: bites < 4 ? 'half-head' : 'rest' }), ...cookie(124, 70, bites),
  ] }));
  return [...keep, ...snack, frames[frames.length - 1]];
}

// Grogu drawn directly (no Clawd source) for his own stories. Feet stay planted;
// dy lowers the head and robe top for breathing or sinking. Props in `held` sit
// between the sleeves and the hands, so the hands grip them.
export function figure({ dx = 0, dy = 0, eyes = 'open', gazeX = 0, gazeY = 0, ears = ['rest', 'rest'],
  left = 'rest', right = 'rest', mouth = 'rest', held = [] } = {}) {
  const feet = [rect(52 + dx, 149, 18, 7, GROGU.skin), rect(126 + dx, 149, 18, 7, GROGU.skin)];
  const shapes = body({ hx: 55 + dx, hy: 70 + dy, hw: 85, rx: 55 + dx, rw: 85, robeBottom: 150, feet, earPose: ears });
  if (mouth === 'open') shapes.push(rect(93 + dx, 88 + dy, 9, 5, '#3B2A22'), rect(95 + dx, 91 + dy, 5, 2, '#B3646A'));
  else if (mouth === 'wide') shapes.push(rect(91 + dx, 86 + dy, 13, 8, '#3B2A22'), rect(93 + dx, 91 + dy, 9, 2, '#B3646A'));
  else if (mouth === 'chew') shapes.push(rect(91 + dx, 88 + dy, 13, 4, GROGU.skin), rect(94 + dx, 89 + dy, 7, 3, GROGU.shade));
    for (const x of [61, 114]) shapes.push(...eye(x + dx, 72 + dy, eyes, gazeX, gazeY));
  const geo = { rx: 55 + dx, ry: 100 + dy, cx: 97.5 + dx };
  const arms = [arm('left', left, geo), arm('right', right, geo)];
  return [...shapes, ...arms.flatMap(a => a.sleeve), ...held, ...arms.flatMap(a => a.hand)];
}

export function buildGroguStates(reference) {
  setActorFill(TAG); setStoryActorFill(TAG);
  let source;
  try {
    source = buildStates(reference);
    const draw = options => drawMascot(reference, options);
    source = source.map(state => state.name === 'done' ? { ...state, frames: groguDone(state.frames, draw) } : state);
  } finally { setActorFill(); setStoryActorFill(); }
  const native = buildGroguStories({ figure, rect, cookie, GROGU });
  const byName = Object.fromEntries(native.map(s => [s.name, s]));
  const hatOf = source.find(s => s.name === 'thinking-wizard-hat');
  const hat = hatOf ? reskinFrames(hatOf.frames.slice(0, 1))[0].shapes.filter(s => !reskinFrames(source.find(t => t.name === 'thinking').frames.slice(0, 1))[0].shapes
    .some(t => JSON.stringify(t) === JSON.stringify(s)) && s.y < 75 && ![GROGU.skin, GROGU.ear, GROGU.ink, GROGU.shine, GROGU.shade].includes(s.fill)) : [];
  // Grogu's own thinking (raised hand, hovering stone) replaces the reskinned Clawd
  // thinking states; gag-coffee keeps its id but plays the soup story.
  const replaced = source.map(state => {
    const own = state.name === 'using-tool' ? byName['using-tool'] : state.name === 'thinking' ? byName.thinking : state.name === 'thinking-fluid' ? byName['thinking-fluid']
      : state.name === 'gag-coffee' ? { ...byName['gag-soup'], name: 'gag-coffee', title: 'Soup break', label: 'Soup break' }
      : state.name === 'thinking-wizard-hat' ? { ...byName.thinking, name: state.name, title: state.title, label: state.label, accessory: state.accessory, baseState: state.baseState,
        description: state.description, frames: byName.thinking.frames.map(f => ({ ...f, shapes: [...f.shapes, ...hat] })) } : null;
    return own ? { ...state, ...own, number: state.number, native: true } : state;
  });
  const extra = ['gag-force', 'gag-soup', 'gag-cookie', 'gag-force-stone', 'gag-force-cookie', 'react-ears', 'react-happy', 'react-held', 'jump', 'look-r', 'look-ur', 'look-u', 'look-ul', 'look-l', 'look-dl', 'look-d', 'look-dr'].map((name, i) => ({ ...byName[name], number: source.length + i + 1, native: true }));
  return [...replaced, ...extra].map(({ native: own, ...state }) => ({
    ...state,
    id: state.name,
    name: `grogu-${state.name}`,
    character: 'grogu',
    title: `Grogu / ${state.title}`,
    label: `Grogu / ${state.title}`,
    baseState: state.baseState ? state.baseState : state.name,
    frames: own ? state.frames : reskinFrames(state.frames),
  }));
}
