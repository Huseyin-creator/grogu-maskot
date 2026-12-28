// Grogu's own stories, drawn with his native figure instead of a reskinned Clawd
// pose: thinking (raised hand, hovering stone), and three one-shot gags (force,
// soup, cookie). Coordinates share the Clawd canvas (-20,-40,240,220); feet stand
// on y=156 and the props never leave the hands except the force stone.
const VIEW = [-20, -40, 240, 220];

export function buildGroguStories({ figure, rect, cookie }) {
  // Right-hand target in absolute canvas coordinates -> left-side arm spec.
  const FLIP = { up: 'up', right: 'left', left: 'right', 'open-right': 'open-left', 'open-left': 'open-right' };
  const R = (x, y, dir) => ({ hand: [195 - x - (dir === 'up' ? 12 : 15), y], dir: FLIP[dir] });
  const L = (x, y, dir) => ({ hand: [x, y], dir });

  const stone = (x, y) => [rect(x + 3, y, 8, 3, '#A9A49B'), rect(x, y + 3, 14, 6, '#8E8A84'),
    rect(x + 2, y + 9, 10, 2, '#6E6A64'), rect(x + 4, y + 1, 3, 2, '#CBC6BC')];
  const shadow = (x, lift) => { const w = Math.max(4, 14 - Math.round(lift / 6)); return [rect(x + 7 - w / 2, 156, w, 2, '#4A4640')]; };
  const sparks = (x, y, n) => [[-6, 2], [16, -2], [6, -7], [17, 9]].filter((_, i) => (i + n) % 2 === 0)
    .map(([a, b]) => rect(x + a, y + b, 3, 3, '#BFE6E3'));
  const sweat = (x, y) => [rect(x, y, 3, 4, '#9FD3F0'), rect(x + 1, y - 2, 1, 2, '#9FD3F0')];
  // A 42px bowl: broth surface (only while held low), rim, body, foot.
  const bowl = (x, y, surface = true) => [...(surface ? [rect(x + 4, y - 3, 34, 3, '#E0B566')] : []),
    rect(x, y, 42, 4, '#B07A4F'), rect(x + 2, y + 4, 38, 8, '#8A5A3C'), rect(x + 6, y + 12, 30, 3, '#6E4630'), rect(x + 14, y + 15, 14, 2, '#5A3826')];
  // Three soft wisps that rise 15px from the broth and start over.
  const steam = (x, y, phase) => [0, 1, 2].map(j => {
    const rise = (phase * 5 + j * 5) % 15;
    return rect(x + 9 + j * 9 + ((phase + j) % 2) * 2, y - 9 - rise, 4, 6, '#F2EFE8');
  });

  function story(name, title, description, author, { loop = false, reducedStage } = {}) {
    const frames = []; let elapsed = 0;
    const beat = (ms, stage, options = {}, front = [], back = []) => {
      const { lift = 0, ...pose } = options;
      const shapes = [...back, ...figure(pose).map(s => lift ? (s.points ? { ...s, points: s.points.map(([x, y]) => [x, y - lift]) } : { ...s, y: s.y - lift }) : s), ...front].flatMap(s => {
        if (s.points) return [s];
        const x = Math.max(VIEW[0], s.x), y = Math.max(VIEW[1], s.y);
        const r = Math.min(VIEW[0] + VIEW[2], s.x + s.w), b = Math.min(VIEW[1] + VIEW[3], s.y + s.h);
        return r > x && b > y ? [{ ...s, x, y, w: r - x, h: b - y }] : [];
      });
      frames.push({ time: elapsed / 1000, stage, shapes }); elapsed += ms;
    };
    author(beat);
    return { name, title, label: title, description, frames, duration: elapsed / 1000, loop,
      reducedFrame: Math.max(0, frames.findIndex(f => f.stage === reducedStage)), storyVersion: 2,
      viewBox: VIEW, style: 'original-block-pixel', ...(name.startsWith('gag-') ? { collection: 'gags', extended: true } : {}) };
  }
  const states = [];

  // Thinking: a quiet loop. The raised palm holds a small stone that bobs in the air.
  states.push(story('thinking', 'Thinking', 'Working out an answer; one hand raised, a small stone hovering above the palm.', b => {
    const bob = [0, -2, -4, -5, -4, -2, 0, 1];
    bob.forEach((d, i) => b(400, i === 2 ? 'Hover' : 'Think', {
      eyes: i < 6 ? 'closed' : 'open', gazeX: i < 6 ? 0 : 5, gazeY: i < 6 ? 0 : -5,
      ears: i === 3 || i === 4 ? ['rest', 'up'] : ['rest', 'rest'], right: R(165, 110, 'up'),
    }, [...stone(164, 90 + d), ...(i % 4 === 1 ? sparks(164, 90 + d, i) : [])]));
  }, { loop: true, reducedStage: 'Hover' }));

  // Using a tool: a short workout loop. Headband on, a small dumbbell in each fist;
  // both press overhead twice, then one arm at a time, a drop of sweat, a proud breath.
  // Replaces the reskinned Clawd gym pose, whose leaning body broke the Grogu reskin.
  states.push(story('using-tool', 'Using a tool', 'Doing work: wears a headband and presses two small dumbbells overhead, both together and then one at a time.', b => {
    // Bar across the fist, a heavy plate on each side of the hand.
    const dumbbell = (x, y) => [rect(x - 3, y + 7, 18, 3, '#B8BCC6'),
      rect(x - 8, y + 2, 6, 14, '#565B67'), rect(x + 14, y + 2, 6, 14, '#565B67'),
      rect(x - 7, y + 3, 2, 5, '#8A90A0'), rect(x + 15, y + 3, 2, 5, '#8A90A0')];
    const band = dy => [rect(59, 62 + dy, 77, 3, '#1A4C81'), rect(68, 62 + dy, 22, 1, '#2D6AAE'),
      rect(136, 62 + dy, 4, 2, '#1A4C81'), rect(139, 64 + dy, 4, 4, '#1A4C81')];
    const LOW = 116, MID = 88, HIGH = 56;
    const pose = (ly, ry, extra = {}, front = []) => {
      const dy = extra.dy || 0;
      return [{ left: L(38, ly, 'up'), right: R(145, ry, 'up'), ...extra }, [...band(dy), ...dumbbell(38, ly), ...dumbbell(145, ry), ...front]];
    };
    const beat = (ms, stage, ly, ry, extra, front) => b(ms, stage, ...pose(ly, ry, extra, front));
    beat(500, 'Grip', LOW, LOW, { gazeY: 3 });
    beat(150, 'Crouch', LOW + 2, LOW + 2, { dy: 3, ears: ['down', 'down'] });
    for (let rep = 0; rep < 2; rep++) {
      beat(130, 'Press', MID, MID, { eyes: 'squint', ears: ['down', 'down'] });
      beat(320, 'Lockout', HIGH, HIGH, { eyes: rep ? 'squint' : 'open', ears: ['up', 'up'], gazeY: -3 });
      beat(130, 'Lower', MID, MID, { eyes: 'squint' });
      beat(240, 'Rest at the bottom', LOW, LOW, { dy: 3, ears: ['rest', 'rest'] });
    }
    for (const side of ['left', 'right', 'left', 'right']) {
      const up = side === 'left';
      beat(130, 'One arm', up ? MID : LOW, up ? LOW : MID, { eyes: 'squint', ears: up ? ['up', 'down'] : ['down', 'up'] });
      beat(230, 'One arm', up ? HIGH : LOW, up ? LOW : HIGH, { eyes: 'squint', ears: up ? ['up', 'rest'] : ['rest', 'up'] });
      beat(130, 'One arm', up ? MID : LOW, up ? LOW : MID, { eyes: 'squint' });
    }
    beat(250, 'Sweat', LOW, LOW, { eyes: 'closed', dy: 3, ears: ['down', 'down'] }, sweat(131, 52));
    beat(250, 'Sweat', LOW, LOW, { eyes: 'closed', dy: 3, ears: ['down', 'down'] }, sweat(132, 57));
    beat(600, 'Proud', LOW, LOW, { eyes: 'happy', ears: ['up', 'up'] });
  }, { loop: true, reducedStage: 'Lockout' }));

  // Extended thinking: the pebble rests in the hand, is lifted, circles, and settles back.
  states.push(story('thinking-fluid', 'Thinking / extended pixel', 'Lifts a pebble from the palm with a raised hand, lets it circle in the air, then sets it back down.', b => {
    const pebble = () => stone(104, 106);
    b(700, 'Calm', {}, pebble());
    b(150, 'Raise hand', { right: R(150, 112, 'up') }, stone(149, 101));
    b(150, 'Raise hand', { right: R(165, 110, 'up') }, stone(164, 99));
    b(350, 'Close eyes', { eyes: 'closed', ears: ['down', 'down'], right: R(165, 110, 'up') }, stone(164, 99));
    for (const y of [96, 93, 90]) b(200, 'Lift', { eyes: 'closed', right: R(165, 110, 'up') }, stone(164, y));
    [[0, 0], [1, -2], [2, -3], [1, -2], [0, 0], [-1, 1], [-2, 2], [-1, 1]].forEach(([x, y], i) =>
      b(300, 'Hover', { eyes: 'closed', ears: i === 2 || i === 3 ? ['rest', 'up'] : ['rest', 'rest'], right: R(165, 110, 'up') },
        [...stone(164 + x, 89 + y), ...(i % 3 === 1 ? sparks(164 + x, 89 + y, i) : [])]));
    b(650, 'Peek', { gazeX: 5, gazeY: -5, right: R(165, 110, 'up') }, stone(164, 89));
    for (const y of [93, 97, 99]) b(150, 'Settle', { right: R(165, 110, 'up') }, stone(164, y));
    b(200, 'Lower hand', { right: R(150, 112, 'up') }, stone(149, 101));
    b(500, 'Calm', { eyes: 'happy' }, pebble());
  }, { loop: true, reducedStage: 'Hover' }));

  // Force: eyes close, a hand reaches out, the stone shivers, rises, hovers; the
  // effort shows, the stone comes down and Grogu catches his breath.
  states.push(story('gag-force', 'Force practice', 'Closes his eyes, reaches toward a small stone, lifts it into the air, holds it as long as he can, sets it down and catches his breath.', b => {
    const sx = 185, floor = 145;
    const at = (x, y) => [...stone(x, y), ...shadow(x, floor - y)];
    b(700, 'Notice the stone', { gazeX: 5, gazeY: 5 }, at(sx, floor));
    b(500, 'Look closer', { gazeX: 5, gazeY: 5, ears: ['rest', 'up'] }, at(sx, floor));
    b(500, 'Close eyes', { eyes: 'closed', ears: ['down', 'down'] }, at(sx, floor));
    b(200, 'Reach', { eyes: 'closed', ears: ['down', 'down'], right: R(150, 112, 'right') }, at(sx, floor));
    b(400, 'Reach out', { eyes: 'closed', right: R(160, 108, 'right') }, at(sx, floor));
    for (let i = 0; i < 6; i++) b(120, 'Tremble', { eyes: 'closed', right: R(160, 108, 'right') }, at(sx + (i % 2 ? 2 : -2), floor - (i % 3 === 2 ? 1 : 0)));
    for (const y of [140, 132, 123, 114, 106, 99]) b(150, 'Lift', { eyes: 'closed', ears: ['up', 'up'], right: R(162, 104, 'right') }, [...at(sx, y), ...sparks(sx, y, y)]);
    [0, -3, -4, -3, 0, 2, 3].forEach((d, i) => b(250, 'Hover', { eyes: 'closed', ears: i % 3 === 1 ? ['up', 'rest'] : ['up', 'up'], right: R(162, 102, 'right') },
      [...at(sx, 96 + d), ...(i % 2 ? sparks(sx, 96 + d, i) : [])]));
    b(250, 'Strain', { eyes: 'closed', dy: 5, ears: ['down', 'down'], right: R(162, 106, 'right') }, [...at(sx, 99), ...sweat(146, 62)]);
    b(250, 'Strain', { eyes: 'closed', dy: 5, ears: ['down', 'down'], right: R(162, 108, 'right') }, [...at(sx, 102), ...sweat(146, 66)]);
    for (const y of [108, 117, 126, 136, floor]) b(170, 'Lower', { eyes: 'closed', dy: 5, ears: ['down', 'down'], right: R(158, 112, 'right') }, at(sx, y));
    b(200, 'Land', { eyes: 'closed', dy: 5, ears: ['down', 'down'], right: R(150, 114, 'right') }, at(sx, floor));
    for (let i = 0; i < 4; i++) b(350, 'Catch breath', { eyes: 'closed', dy: i % 2 ? 0 : 5, ears: ['down', 'down'] }, [...at(sx, floor), ...(i < 2 ? sweat(146, 70 + i * 6) : [])]);
    b(500, 'Proud', { eyes: 'happy', ears: ['up', 'up'] }, at(sx, floor));
    b(800, 'Rest', { gazeX: 5, gazeY: 5 }, at(sx, floor));
  }, { reducedStage: 'Hover' }));

  // Soup: both hands hold the bowl at the chest; lift, sip behind the rim, lower, content blink.
  states.push(story('gag-soup', 'Soup break', 'Holds a warm bowl in both hands, lifts it to sip behind the rim, lowers it and blinks happily while steam rises.', b => {
    const hold = (y, extra = {}) => ({ left: L(68, y + 1, 'right'), right: R(112, y + 1, 'left'), ...extra,
      held: [...bowl(77, y, y > 100), ...(extra.held || [])] });
    for (let i = 0; i < 6; i++) b(250, 'Warm bowl', hold(113, { gazeY: 5, held: steam(77, 113, i) }));
    for (const y of [107, 99, 92]) b(150, 'Lift', hold(y));
    b(450, 'Sip', hold(87, { eyes: 'closed', ears: ['down', 'down'] }));
    for (let i = 0; i < 4; i++) b(300, 'Sip', hold(i % 2 ? 87 : 85, { eyes: 'closed', ears: i % 2 ? ['down', 'down'] : ['rest', 'rest'] }));
    for (const y of [92, 99, 107]) b(150, 'Lower', hold(y, { eyes: 'closed' }));
    b(300, 'Sigh', hold(113, { eyes: 'closed', dy: 5 }));
    b(600, 'Content', hold(113, { eyes: 'happy', ears: ['up', 'up'] }));
    b(150, 'Blink', hold(113, { eyes: 'closed', ears: ['up', 'up'] }));
    b(500, 'Content', hold(113, { eyes: 'happy', ears: ['up', 'up'] }));
    for (let i = 0; i < 4; i++) b(250, 'Warm bowl', hold(113, { gazeY: 5, held: steam(77, 113, i + 6) }));
    b(800, 'Hold the bowl', hold(113, { gazeY: 5 }));
  }, { reducedStage: 'Content' }));

  // Cookie: turquoise cookie from the hand to the mouth in three bites; ears bounce with each chew.
  states.push(story('gag-cookie', 'Cookie', 'Lifts a round turquoise cookie to his mouth, takes three bites, chews with bouncing ears and lets the last crumb fall.', b => {
    const atMouth = (bites, extra = {}) => ({ right: R(100, 100, 'up'), held: cookie(95, 83, bites), ...extra });
    const lowered = (bites, extra = {}) => ({ right: R(106, 116, 'up'), held: cookie(101, 99, bites), ...extra });
    const chew = (n, bites, crumbs = []) => { for (let i = 0; i < n; i++) b(220, 'Chew', lowered(bites, {
      mouth: i % 2 ? 'rest' : 'chew', eyes: i % 2 ? 'closed' : 'happy', ears: i % 2 ? ['down', 'up'] : ['up', 'down'],
      held: [...cookie(101, 99, bites), ...(crumbs[i] !== undefined ? [rect(99 + i * 3, crumbs[i], 3, 3, '#5EC4C0')] : [])] })); };
    b(1100, 'Look at the cookie', { right: R(104, 116, 'left'), held: cookie(99, 99, 0), gazeY: 5 });
    b(150, 'Raise', { right: R(104, 112, 'up'), held: cookie(99, 95, 0) });
    b(150, 'Raise', atMouth(0));
    b(250, 'Bite', atMouth(0, { eyes: 'closed', mouth: 'open' }));
    b(200, 'Bite', lowered(1, { eyes: 'closed' }));
    chew(5, 1);
    b(250, 'Bite again', atMouth(1, { eyes: 'closed', mouth: 'open' }));
    b(200, 'Bite again', lowered(2, { eyes: 'closed' }));
    chew(5, 2);
    b(250, 'Last bite', atMouth(2, { eyes: 'closed', mouth: 'open' }));
    b(200, 'Last bite', lowered(4, { eyes: 'closed' }));
    chew(5, 4, [108, 120, 132, 144]);
    b(1000, 'Satisfied', { eyes: 'happy', ears: ['up', 'up'] }, [rect(108, 151, 3, 3, '#5EC4C0')]);
    b(700, 'Rest', {}, [rect(108, 151, 3, 3, '#5EC4C0')]);
  }, { reducedStage: 'Look at the cookie' }));

  // A faint ripple between the open palm and what the Force is holding.
  const wave = (x1, y1, x2, y2, n) => [0, 1, 2].map(j => {
    const t = ((n + j * 2) % 6 + 1) / 7;
    return rect(Math.round(x1 + (x2 - x1) * t), Math.round(y1 + (y2 - y1) * t) + (j % 2 ? -2 : 2), 2, 4, '#CFEFEA');
  });
  const glow = (x, y, n) => [[-5, -3], [16, -4], [-4, 10], [17, 9], [6, -7], [6, 14]].filter((_, i) => (i + n) % 3 !== 0)
    .map(([a, b]) => rect(x + a, y + b, 2, 2, '#BFE6E3'));

  // Long Force: a stone lies far away on the ground. Grogu squints, reaches out with
  // an open palm, pulls it across through the air and keeps it hanging in front of him.
  states.push(story('gag-force-stone', 'Force pull', 'Spots a stone far away, squints, reaches out with an open palm and pulls it through the air until it hangs in front of him.', b => {
    const dx = -20, floor = 145, far = 202;
    const big = (x, y) => [rect(x + 4, y, 10, 3, '#A9A49B'), rect(x + 1, y + 3, 16, 7, '#8E8A84'), rect(x, y + 5, 18, 4, '#8E8A84'),
      rect(x + 2, y + 10, 14, 2, '#6E6A64'), rect(x + 5, y + 1, 4, 2, '#CBC6BC')];
    const at = (x, y) => [...big(x, y), ...shadow(x + 2, floor - y)];
    const reach = (y = 102) => R(158, y, 'open-right');
    const palm = [dx + 158 + 16, 108];
    b(900, 'Notice the stone', { dx, gazeX: 5 }, at(far, floor));
    b(400, 'Ears up', { dx, gazeX: 5, ears: ['rest', 'up'] }, at(far, floor));
    b(500, 'Squint', { dx, eyes: 'squint', gazeX: 5, ears: ['down', 'down'] }, at(far, floor));
    b(200, 'Reach', { dx, eyes: 'squint', gazeX: 5, ears: ['down', 'down'], right: R(148, 110, 'open-right') }, at(far, floor));
    b(500, 'Reach out', { dx, eyes: 'squint', gazeX: 5, right: reach() }, at(far, floor));
    for (let i = 0; i < 8; i++) b(110, 'Tremble', { dx, eyes: 'squint', gazeX: 5, right: reach() },
      [...at(far + (i % 2 ? 2 : -2), floor - (i % 3 === 2 ? 1 : 0)), ...wave(...palm, far, floor + 4, i)]);
    for (const [k, y] of [128, 116, 106, 100].entries()) b(150, 'Rise', { dx, eyes: 'squint', gazeX: 5, ears: ['up', 'up'], right: reach() },
      [...at(far, y), ...glow(far, y, k), ...wave(...palm, far, y + 4, k)]);
    // Pull across: fast at first, easing in as it arrives in front of the palm.
    const path = [[194, 99], [184, 98], [174, 98], [166, 99], [160, 100], [157, 100]];
    path.forEach(([x, y], k) => b(110, 'Pull', { dx, eyes: 'squint', ears: ['up', 'up'], right: reach() },
      [...at(x, y), ...(k < 4 ? [rect(x + 20, y + 3, 6, 2, '#CFEFEA'), rect(x + 28, y + 6, 4, 2, '#CFEFEA')] : []), ...glow(x, y, k)]));
    const sx = 157;
    [0, -2, -3, -2, 0, 2, 3, 2, 0, -2, -3, -2, 0, 2].forEach((d, i) => b(230, 'Hang in the air', {
      dx, eyes: 'squint', ears: i % 4 === 1 ? ['up', 'rest'] : ['up', 'up'], right: reach(102 + Math.round(d / 2)),
    }, [...at(sx, 100 + d), ...glow(sx, 100 + d, i), ...wave(...palm, sx, 104 + d, i)]));
    [0, -2, -3, -2, 0, 2, 3, 2].forEach((d, i) => b(240, 'Proud, it keeps hanging', {
      dx, eyes: i < 4 ? 'happy' : 'open', gazeX: 5, ears: ['up', 'up'],
    }, [...at(sx, 100 + d), ...(i % 2 ? glow(sx, 100 + d, i) : [])]));
    for (const y of [110, 122, 134, floor]) b(150, 'Set down', { dx, eyes: 'squint', right: reach(108) }, at(sx, y));
    b(900, 'Rest', { dx, eyes: 'happy', ears: ['up', 'up'] }, at(sx, floor));
  }, { reducedStage: 'Hang in the air' }));

  // Force cookie: tosses the cookie up, catches it with the Force, steers it into his mouth.
  states.push(story('gag-force-cookie', 'Force cookie', 'Tosses a cookie into the air, catches it with the Force, floats it down into his open mouth and munches happily.', b => {
    const reach = (y = 96) => R(150, y, 'open-right');
    b(800, 'Look at the cookie', { right: R(104, 116, 'left'), held: cookie(99, 99, 0), gazeY: 5 });
    b(150, 'Wind up', { right: R(104, 120, 'left'), held: cookie(99, 103, 0), dy: 3, gazeY: 5 });
    b(120, 'Toss', { right: R(106, 104, 'up'), held: cookie(100, 86, 0), gazeY: -5 });
    for (const [x, y] of [[104, 62], [110, 42], [116, 28], [120, 20]]) b(110, 'Fly up', { right: R(110, 96, 'up'), gazeY: -5, gazeX: 5, ears: ['up', 'up'] }, cookie(x, y, 0));
    b(200, 'Catch with the Force', { eyes: 'squint', gazeX: 5, gazeY: -5, right: reach(90) }, [...cookie(122, 17, 0), ...glow(124, 19, 0)]);
    [0, -2, -3, -2, 0, 2].forEach((d, i) => b(170, 'Float', { eyes: 'squint', gazeX: 5, gazeY: -5, ears: ['up', i % 2 ? 'rest' : 'up'], right: reach(90) },
      [...cookie(122, 17 + d, 0), ...glow(124, 19 + d, i), ...wave(171, 94, 128, 30 + d, i)]));
    const path = [[130, 30], [140, 46], [138, 64], [126, 80], [110, 84], [92, 83]];
    path.forEach(([x, y], i) => b(130, 'Steer to the mouth', { eyes: i < 3 ? 'squint' : 'open', gazeY: i < 3 ? 0 : 5, mouth: i < 3 ? 'rest' : 'wide', right: reach(96 + i * 2) },
      [...cookie(x, y, 0), ...glow(x + 2, y + 2, i)]));
    b(180, 'Chomp', { eyes: 'closed', mouth: 'wide', right: reach(108) }, cookie(87, 84, 2));
    b(150, 'Chomp', { eyes: 'closed', ears: ['up', 'up'] }, [rect(101, 102, 3, 3, '#5EC4C0')]);
    for (let i = 0; i < 6; i++) b(200, 'Munch', { mouth: i % 2 ? 'rest' : 'chew', eyes: i % 2 ? 'closed' : 'happy', ears: i % 2 ? ['down', 'up'] : ['up', 'down'] },
      i < 3 ? [rect(104 + i * 2, 112 + i * 14, 3, 3, '#5EC4C0')] : [rect(108, 151, 3, 3, '#5EC4C0')]);
    b(1000, 'Satisfied', { eyes: 'happy', ears: ['up', 'up'], dy: 3 }, [rect(108, 151, 3, 3, '#5EC4C0')]);
    b(600, 'Rest', {}, [rect(108, 151, 3, 3, '#5EC4C0')]);
  }, { reducedStage: 'Float' }));

  // Mouse reactions for the overlay: ear wiggle on hover, a happy hop on click,
  // dangling while dragged, and a jump pose between surfaces.
  states.push(story('react-ears', 'Ear wiggle', 'Wiggles his ears when the pointer comes close.', b => {
    [['up', 'down'], ['down', 'up'], ['up', 'down'], ['down', 'up'], ['up', 'up']].forEach((ears, i) =>
      b(140, 'Wiggle', { ears, eyes: i === 2 ? 'closed' : 'open', gazeY: -3 }));
    b(400, 'Look', { ears: ['up', 'up'], eyes: 'happy' });
  }, { reducedStage: 'Look' }));
  states.push(story('react-happy', 'Happy hop', 'Hops with both hands up when clicked.', b => {
    const up = { left: L(38, 76, 'up'), right: R(145, 76, 'up') };
    b(120, 'Crouch', { dy: 5, eyes: 'happy', ears: ['down', 'down'] });
    for (const lift of [10, 18, 22, 22, 18, 10]) b(70, 'Hop', { ...up, lift, eyes: 'happy', ears: ['up', 'up'] });
    b(140, 'Land', { dy: 5, eyes: 'happy', ears: ['down', 'down'] });
    b(500, 'Giggle', { eyes: 'happy', ears: ['up', 'up'], mouth: 'open' });
    b(250, 'Giggle', { eyes: 'happy', ears: ['up', 'up'] });
  }, { reducedStage: 'Giggle' }));
  states.push(story('react-held', 'Held up', 'Dangles with hands up while being carried.', b => {
    const up = { left: L(38, 72, 'up'), right: R(145, 72, 'up') };
    b(300, 'Dangle', { ...up, gazeY: 5, ears: ['down', 'down'], mouth: 'open' });
    b(300, 'Dangle', { ...up, gazeY: 5, ears: ['rest', 'rest'], dx: 1 });
  }, { loop: true, reducedStage: 'Dangle' }));
  states.push(story('jump', 'Jump', 'Leaps between surfaces with hands up.', b => {
    const up = { left: L(38, 76, 'up'), right: R(145, 76, 'up') };
    b(180, 'Leap', { ...up, eyes: 'happy', ears: ['up', 'up'] });
    b(180, 'Leap', { ...up, eyes: 'open', ears: ['rest', 'rest'], gazeY: 5 });
  }, { loop: true, reducedStage: 'Leap' }));

  // Eyes following the pointer: one still pose per direction (screen y grows downward).
  const looks = { r: [5, 0], ur: [4, -4], u: [0, -5], ul: [-4, -4], l: [-5, 0], dl: [-4, 4], d: [0, 5], dr: [4, 4] };
  for (const [k, [gazeX, gazeY]] of Object.entries(looks)) states.push(story(`look-${k}`, `Look ${k}`, 'Watches the pointer.', b => {
    b(1000, 'Look', { gazeX, gazeY, ears: gazeY < 0 ? ['up', 'up'] : ['rest', 'rest'] });
  }, { loop: true, reducedStage: 'Look' }));

  return states;
}
