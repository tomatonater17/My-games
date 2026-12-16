// timeline.js: the world as a function of time, then one shot per sentence.
const crab = new Crab();
const crab2 = new Crab({ s1: 0xf4d0dc, s2: 0xb46a8c, body: 0xe0683e, claw: 0x6b52b0 });
const molt = makeMolt();
// the crab's second, bigger shell after it moves up a size
const bigShell = makeShell(crab.shellG, 1.45, 0xf4d0c8, 0xd48a7f); bigShell.visible = false;
const oldShell = new THREE.Group(); scene.add(oldShell); makeShell(oldShell, 1, 0xeedcb2, 0xc98a55); blob(0.8, 0.6, 0, 0.004, 0, oldShell);
const mound = sph(0.5, toon(C.sandDk), 0, 0, 0, scene, 16); mound.scale.set(1.2, 0.35, 0.9);

// ---------- sand height ----------
const POUR0 = CUE.pour + 0.25, POUR1 = CUE.six - 0.1, DEEP = 1.3, THIN = 0.12;
function sandH(t) {
  if (t < CUE.sandIn) return 0;
  const thin = THIN * popS(t, CUE.sandIn, 0.3);
  return lerp(thin, DEEP, easeIO(prog(t, POUR0, POUR1)));
}
const surf = t => 0.05 + sandH(t);

// ---------- crab helpers ----------
function walkSeg(a, b, u, ex = {}) {
  const e = easeIO(u), dx = b[0] - a[0], dz = b[1] - a[1], d = Math.hypot(dx, dz);
  return Object.assign({ pos: [lerp(a[0], b[0], e), 0, lerp(a[1], b[1], e)], yaw: d > 0.01 ? Math.atan2(-dz, dx) : (ex.yaw ?? 0), walk: d * e * 13, walkAmt: Math.pow(Math.sin(Math.PI * clamp(u)), 0.4) }, ex);
}
function track(t, segs) { // segs: [t0, t1, fn(u, t)] ; holds the last started one
  let cur = null; for (const s of segs) if (t >= s[0]) cur = s;
  if (!cur) cur = segs[0];
  return cur[2](clamp((t - cur[0]) / Math.max(1e-3, cur[1] - cur[0])), t);
}
const FACE = -1.15; // a three-quarter turn towards the camera
const idle = (x, z, yaw = FACE, ex = {}) => (u, t) => Object.assign({ pos: [x, 0, z], yaw, walk: 0, walkAmt: 0, clawT: t, clawAmt: 0.15 }, ex);

function crab1Pose(t) {
  const p = track(t, [
    [0, 1, idle(0.3, 0.15)],
    [S0(1), SE(1), idle(0.3, 0.15, FACE, { lookUp: 0.15 })],
    [CUE.night1 - 0.1, CUE.climb + 0.1, u => walkSeg([0.3, 0.15], [2.45, 0.85], u)],
    // climb the right wall near the front corner
    [CUE.climb + 0.1, CUE.walksOut, (u) => { const e = easeIO(u); return { pos: [lerp(2.62, 2.86, prog(u, 0, 0.15)), lerp(0.05, 2.55, ease(prog(u, 0.08, 1))), 0.85], yaw: 0, pitch: Math.PI / 2 * ease(prog(u, 0, 0.18)), walk: e * 22, walkAmt: 1 }; }],
    // over the rim and down the outside
    [CUE.walksOut, SE(2) + 0.2, (u) => {
      const a = ease(prog(u, 0, 0.45)), b = ease(prog(u, 0.45, 1));
      return { pos: [lerp(2.86, 3.14, a), lerp(2.55, 3.32, Math.sin(a * Math.PI / 2)) - b * 0.6, 0.85], yaw: 0, pitch: lerp(Math.PI / 2, -Math.PI / 2, ease(u)), walk: u * 10, walkAmt: 1 };
    }],
    [SE(2) + 0.2, S0(3) + 1.6, (u) => ({ pos: [3.14, lerp(2.72, 0.42, ease(u)), 0.85], yaw: 0, pitch: -Math.PI / 2, walk: u * 18, walkAmt: 1 })],
    [S0(3) + 1.6, S0(3) + 2.4, (u) => ({ pos: [lerp(3.14, 3.5, ease(u)), lerp(0.42, 0, ease(u)), lerp(0.85, 1.0, u)], yaw: lerp(0, -1.2, ease(u)), pitch: lerp(-Math.PI / 2, 0, ease(u)), walk: u * 6, walkAmt: 1 })],
    [S0(3) + 2.4, SE(3) + 0.2, u => walkSeg([3.5, 1.0], [3.4, 1.65], u, { lookUp: 0.2 })],
    // back inside, lid
    [CUE.dayBack, SE(6), (u, t) => ({ pos: [-0.2, 0, 0.2], yaw: FACE + 0.3, retract: 0.9 * clamp(1 - Math.abs(t - CUE.lid - 0.25) / 0.6), clawT: t, clawAmt: 0.2 })],
    // slow and barely moving
    [CUE.later1, CUE.mist + 0.8, (u, t) => ({ pos: [-0.4, 0, 0.35], yaw: FACE, retract: 0.55, walk: t * 0.8, walkAmt: 0.15 })],
    [CUE.mist + 0.8, SE(10), (u, t) => ({ pos: [-0.4, 0, 0.35], yaw: FACE, retract: 0.55 * (1 - ease(u)), clawT: t, clawAmt: 0.2 * u })],
    [S0(11), SE(11) + 0.3, u => walkSeg([-0.4, 0.35], [0.6, 0.5], u, { lookUp: 0.15 })],
    // cold corner
    [S0(12), SE(15), (u, t) => ({ pos: [2.3, 0, -0.85], yaw: -2.2, retract: 0.75 })],
    [S0(16), SE(16) + 0.6, u => walkSeg([2.3, -0.85], [-0.9, 0.25], u, { retract: 0.75 * (1 - ease(u * 3)) })],
    // scraping on thin sand, hits glass
    [S0(17), SE(18), (u, t) => ({ pos: [-0.9, 0, 0.25], yaw: FACE, scrape: t < CUE.glass ? t : 0, wiggle: t > CUE.glass && t < CUE.glass + 0.3 ? t : 0, lookUp: t > CUE.glass ? 0.25 : 0 })],
    [S0(19), SE(22), (u, t) => ({ pos: [1.3, 0, 0.55], yaw: FACE - 0.3, lookUp: 0.1, clawT: t, clawAmt: 0.15 })],
    // grown, shell too tight
    [CUE.months, SE(25), (u, t) => ({ pos: [-0.6, 0, 0.3], yaw: FACE, bodyScale: 1.4, retract: 0.35 + 0.35 * Math.abs(Math.sin(t * 3.2)), wiggle: t > CUE.tight ? t : 0 })],
    [S0(26), CUE.moves - 0.1, u => walkSeg([-0.6, 0.3], [1.35, 0.5], u, { bodyScale: 1.4 })],
    [CUE.moves - 0.1, SE(27), (u, t) => ({ pos: [lerp(1.35, 1.55, ease(prog(u, 0.3, 0.8))), 0, 0.5], yaw: FACE + 0.4, bodyScale: 1.4, walk: u * 4, walkAmt: prog(u, 0.3, 0.6) })],
    [S0(28), SE(28), idle(1.55, 0.5, FACE + 0.4, { bodyScale: 1.4 })],
    // all night, wandering alone
    [S0(29), SE(29) + 0.2, u => { const pts = [[-1.8, 0.4], [-0.2, -0.6], [1.2, 0.3], [0.2, 0.6]]; const k = Math.min(2.999, u * 3), i = Math.floor(k); return walkSeg(pts[i], pts[i + 1], k - i, { bodyScale: 1.4 }); }],
    [S0(30), SE(31), idle(0.2, 0.6, FACE, { bodyScale: 1.4, lookUp: 0.15 })],
    [S0(32), CUE.sleep, u => walkSeg([0.2, 0.6], [-2.0, -0.55], u, { bodyScale: 1.4 })],
    [CUE.sleep, SE(33), (u, t) => ({ pos: [-2.0, 0, -0.55], yaw: -0.4, bodyScale: 1.4, retract: 0.4 })],
  ]);
  if (t >= S0(34)) {
    // buried: hidden except in the see-through and the surfacing
    const x = 0.25, z = 0.55;
    if (t < CUE.surfaces - 0.3) return { pos: [x - 0.3, -1.05, z - 0.1], yaw: FACE, bodyScale: 1.4, retract: 0.5, visible: t >= S0(40), noBlob: true, under: true };
    if (t < SE(41) + 0.3) { const u = prog(t, CUE.surfaces - 0.3, CUE.surfaces + 0.6); return { pos: [lerp(x - 0.3, x - 0.55, u), lerp(-1.05, 0, easeOut(u)), z - 0.1], yaw: 0.05, bodyScale: 1.4, clawT: t, clawAmt: t > CUE.eats ? 1 : 0, clawLift: t > CUE.eats ? 0.3 + 0.2 * Math.sin(t * 12) : 0, under: u < 1 }; }
    const u = prog(t, CUE.vanishes - 0.2, CUE.vanishes + 1.0);
    return { pos: [x - 0.55, -1.0 * easeIO(u), z - 0.1], yaw: 0.05, bodyScale: 1.4, retract: u, visible: u < 0.98, under: u > 0.05 };
  }
  return p;
}
function crab2Pose(t) {
  if (t < CUE.second) return { visible: false };
  return track(t, [
    [CUE.second, S0(32), idle(1.2, 0.2, FACE - 0.4)],
    [S0(32), CUE.sleep, u => walkSeg([1.2, 0.2], [-1.35, -0.2], u)],
    [CUE.sleep, CUE.sleep + 0.7, (u) => ({ pos: [lerp(-1.35, -1.85, ease(u)), Math.sin(u * Math.PI) * 0.6 + ease(u) * 0.62, lerp(-0.2, -0.5, ease(u))], yaw: -0.4, roll: ease(u) * 0.25, retract: 0.4 * u, noBlob: true })],
    [CUE.sleep + 0.7, SE(33), (u) => ({ pos: [-1.85, 0.62, -0.5], yaw: -0.4, roll: 0.25, retract: 0.4, noBlob: true })],
    [S0(34), SE(36), (u, t) => ({ pos: [2.2, 0, -0.55], yaw: -2.3, lookUp: 0.2 })],
    [S0(39), SE(42), (u, t) => ({ pos: [2.3, 0, -0.6], yaw: -2.3, clawT: t, clawAmt: 0.2 })],
  ]);
}

// world time: the rewind runs the scoop backwards
function worldT(t) {
  if (t >= CUE.stop && t < CUE.rewind) return CUE.stop;
  if (t >= CUE.rewind && t < CUE.rewind + 0.75) return lerp(CUE.stop, S0(37) - 0.05, easeIO(prog(t, CUE.rewind, CUE.rewind + 0.75)));
  return t;
}
const RW_END = CUE.rewind + 0.75;
const HAND_DOWN = CUE.scoop - 0.35, HAND_UP = CUE.scoop + 0.35;
function handPos(t) {
  // scoop: comes down, scoops, lifts. Only between S0(37) and the rewind.
  if (t >= S0(37) && t < CUE.stop + 0.001 && !(tGlobal >= RW_END)) {
    const d = ease(prog(t, S0(37) + 0.2, HAND_DOWN)), up = ease(prog(t, HAND_UP, CUE.stop));
    return { vis: true, x: lerp(1.6, 0.75, d), y: lerp(7.5, surf(t) + 1.0, d) + up * 2.6, z: 0.5, rz: lerp(0.4, 0, d) };
  }
  if (tGlobal >= S0(42) && tGlobal < SE(42) + 0.3) { // the "don't" hand, hovering
    const d = ease(prog(tGlobal, CUE.dont - 0.6, CUE.dont)), back = ease(prog(tGlobal, SE(42) - 0.1, SE(42) + 0.3));
    return { vis: d > 0, x: -0.4, y: lerp(8, surf(t) + 1.7, d) + back * 6, z: 0.6, rz: 0 };
  }
  return { vis: false };
}
let tGlobal = 0;

// ---------- items: in, out ----------
const FINAL = CUE.wait - 0.05;   // the big puff clears the set
function world(t) {
  tGlobal = t; const tw = worldT(t); const T = tw;
  const sy = surf(T);
  // night/day colour wash
  const night = Math.max(
    prog(t, CUE.night1 - 0.15, CUE.night1 + 0.25) * (1 - prog(t, CUE.dayBack - 0.05, CUE.dayBack)),
    prog(t, CUE.night2 - 0.3, CUE.night2) * (1 - prog(t, S0(30) - 0.05, S0(30))),
    prog(t, CUE.sleep - 0.2, CUE.sleep + 0.2) * (1 - prog(t, S0(33) - 0.05, S0(33))));
  postMat.uniforms.wash.value.setRGB(0.55, 0.62, 0.95); postMat.uniforms.washAmt.value = night * 0.75;

  setSandHeight(Math.max(0.0001, sandH(T)) * (t > FINAL ? 1 - prog(t, FINAL, FINAL + 0.25) : 1), (t >= S0(40) && t < CUE.surfaces + 0.6) || (t >= CUE.vanishes - 0.2 && t < SE(42)) ? 1 : 0);
  ROOM.sand.visible = T >= CUE.sandIn && !(t > FINAL + 0.25);
  // dish rides the sand
  showItem('dish', T, CUE.dishIn, FINAL); ROOM.dish.position.y = sy - 0.02;
  // lid: drops on "snap"; slides open for the pour and the scoop
  const lidS = T >= CUE.snap - 0.6 && t < FINAL + 0.25; ROOM.lid.visible = lidS;
  const drop = prog(T, CUE.snap - 0.35, CUE.lid - 0.05);
  const open = Math.max(prog(T, CUE.pour - 0.45, CUE.pour) * (1 - prog(T, SE(20), SE(20) + 0.5)), prog(T, S0(37), S0(37) + 0.3) * (T < CUE.stop + 0.01 && t < RW_END ? 1 : 0));
  ROOM.lid.position.set(-open * 3.4, TANK.h + 0.05 + (1 - easeIO(drop)) * 4 + Math.abs(Math.sin(prog(T, CUE.lid - 0.05, CUE.lid + 0.3) * Math.PI)) * 0.15 * (T < CUE.lid + 0.3 ? 1 : 0), 0);
  ROOM.lid.scale.setScalar(t > FINAL ? Math.max(0.001, 1 - prog(t, FINAL, FINAL + 0.25)) : 1);
  // spray + hygrometer
  showItem('spray', T, CUE.spray, FINAL);
  ROOM.spray.position.set(3.65, 0, 0.45); ROOM.spray.rotation.set(0, Math.PI * 0.95, 0);
  showItem('hygro', T, CUE.gauge, FINAL);
  ROOM.needle.rotation.z = lerp(1.1, -0.15, ease(prog(T, CUE.mist, CUE.seventy + 0.4)));
  showItem('mat', T, CUE.heat, FINAL); showItem('thermo', T, CUE.mat, FINAL); ROOM.cord.visible = T >= CUE.mat + 0.2 && t < FINAL + 0.1;
  // bag pours
  const bagS = popS(T, CUE.pour - 0.1, 0.35) * (1 - prog(T, POUR1 + 0.1, POUR1 + 0.45));
  ROOM.bag.visible = bagS > 0.01; ROOM.bag.scale.setScalar(Math.max(0.001, bagS));
  ROOM.bag.position.set(0.6, 4.6, 0); ROOM.bag.rotation.z = -2.2 * ease(prog(T, CUE.pour, POUR0 + 0.1));
  const st = (T > POUR0 && T < POUR1) ? 1 : 0; ROOM.stream.visible = st > 0;
  if (st) { const top = 4.0, bot = sy; ROOM.stream.position.set(-0.15, (top + bot) / 2, 0); ROOM.stream.scale.set(1, top - bot, 1); }
  // spare shells pop one by one; shell B is taken
  const sh = ROOM.shells; sh.visible = T >= CUE.few && t < FINAL + 0.25; sh.position.y = sy - 0.02;
  sh.children.forEach((c, i) => { let s = popS(T, [CUE.few, CUE.sparesW, CUE.shellsW][i]); if (t > FINAL) s *= 1 - prog(t, FINAL, FINAL + 0.25); if (i === 1 && T > CUE.moves + 0.1) s = 0; c.visible = s > 0.001; c.scale.setScalar(Math.max(0.001, s)); });
  const swapped = T > CUE.moves + 0.1;
  oldShell.visible = swapped && t < FINAL + 0.1; oldShell.position.set(1.1, sy - 0.02, 0.5); oldShell.rotation.y = 2.8; oldShell.scale.setScalar(CR * (t > FINAL ? Math.max(0.001, 1 - prog(t, FINAL, FINAL + 0.25)) : 1));
  crab.shell.visible = !swapped; bigShell.visible = swapped;
  // crabs
  const p1 = crab1Pose(T); if (t > FINAL) p1.visible = false; if (T < CUE.crabIn) p1.visible = false;
  if (p1.visible !== false) { p1.scale = CR * popS(T, CUE.crabIn, 0.4); if (!p1.under && !(p1.pitch) && !(p1.pos[0] > 3.05)) p1.pos[1] += sy - 0.02; else if (p1.under) p1.pos[1] += sy; }
  crab.pose(p1);
  // soft new colour after the molt
  const pale = t >= S0(40);
  crab.mats.body.uniforms.col.value.set(pale ? 0xf2a88a : 0xd9573a); crab.mats.leg.uniforms.col.value.set(pale ? 0xeb9d80 : 0xc9482f);
  const p2 = crab2Pose(T); if (t > FINAL) p2.visible = false;
  if (p2.visible !== false) { p2.scale = CR * popS(T, CUE.second, 0.4); p2.pos[1] += sy - 0.02; }
  crab2.pose(p2);
  // mound where crab 1 dug in
  mound.visible = T >= S0(34) && T < CUE.surfaces && !(t > FINAL); mound.position.set(-0.2, sy - 0.08, 0.45);
  // the molt: lies on the sand, scooped (then rewound), eaten a little
  const mv = T >= S0(35) && t < FINAL;
  const inScoop = T > CUE.scoop + 0.05 && T < CUE.stop + 0.01 && t < RW_END;
  const hp = handPos(T);
  let mp = { pos: [0.75, sy - 0.01, 0.5], yaw: FACE + 0.5, noBlob: true, splay: 1, scale: CR * (1 - 0.35 * ease(prog(T, CUE.eats, SE(41)))), visible: mv };
  if (inScoop && hp.vis) mp.pos = [hp.x, hp.y - 1.08, hp.z];
  molt.pose(mp);
  // hand
  ROOM.hand.visible = hp.vis; if (hp.vis) { ROOM.hand.position.set(hp.x, hp.y, hp.z); ROOM.hand.rotation.z = hp.rz; }
}

// ---------- puffs, tags, labels, bubbles (all cue-tied) ----------
const headOf = c => () => c.bodyG.localToWorld(V(0.2, 0.35, 0));
const P = (t, pos, r = 0.9, size = 0.22, n = 12) => FX.puffs.push({ t, pos, r, size, n });
P(CUE.crabIn, [0.3, 0.6, 0.15]); P(CUE.sandIn, [0, 0.3, 0.5], 1.6, 0.26, 14); P(CUE.dishIn, [-1.9, 0.4, 0.55]);
P(CUE.lid, [0, 3.3, 1.3], 2.0, 0.26, 16); P(CUE.spray, [3.65, 0.8, 0.45]); P(CUE.gauge, [1.9, 2.45, -1.1], 0.7, 0.18);
P(CUE.heat, [-1.6, 2.15, -1.6], 1.4, 0.24, 14); P(CUE.mat, [-3.75, 0.3, 0.6], 0.6, 0.18); P(CUE.pour - 0.1, [0.6, 4.6, 0], 0.8, 0.2);
P(CUE.few, [1.4, 1.65, -0.5], 0.6, 0.18); P(CUE.sparesW, [2.1, 1.7, 0.35], 0.6, 0.18); P(CUE.shellsW, [2.45, 1.75, -0.75], 0.7, 0.2);
P(CUE.moves + 0.05, [1.35, 1.9, 0.5], 0.8, 0.22, 14); P(CUE.second, [1.2, 1.9, 0.2], 0.8, 0.22);
P(FINAL, [0, 1.6, 0.3], 3.2, 0.55, 40); P(FINAL + 0.1, [0, 1.0, 0.8], 2.6, 0.45, 30);

const tagEnd = si => SE(si) + 0.35;
FX.tags.push(
  { t0: CUE.tagLid, t1: tagEnd(6), text: 'glass lid', at: [0, 3.55, 1.4], col: '#ff5fa2' },
  { t0: CUE.tagHygro, t1: tagEnd(11), text: 'hygrometer', at: [1.9, 3.2, -1.1], col: '#5ec8ff' },
  { t0: CUE.tagMat, t1: tagEnd(16), text: 'heat mat', at: [-1.6, 3.05, -1.4], col: '#ff8a3d' },
  { t0: CUE.tagSub, t1: tagEnd(22), text: 'substrate', at: [-0.6, 2.05, 1.45], col: '#ffd23d' },
  { t0: CUE.tagShells, t1: tagEnd(27), text: 'spare shells', at: [2.0, 2.65, 0.2], col: '#c58bff', size: 84 },
  { t0: CUE.tagRoom, t1: tagEnd(33), text: 'roommate', at: () => crab2.bodyG.localToWorld(V(0, 0.75, 0)), col: '#ff6b8b' },
  { t0: CUE.skin, t1: tagEnd(39), text: 'old skin', at: () => molt.bodyG.localToWorld(V(0, 0.45, 0)), col: '#ffffff' },
);
FX.labels.push(
  { t0: CUE.seventy, t1: SE(11) + 0.2, text: '70-80%', at: [1.9, 1.75, -1.1], bg: '#dff3ff' },
  { t0: CUE.eighty, t1: SE(15) + 0.1, text: '80°F', at: [-1.6, 1.2, -0.5], bg: '#ffd9c2' },
  { t0: CUE.cooler, t1: SE(15) + 0.1, text: '72°F', at: [1.8, 1.2, -0.5], bg: '#d6ebff' },
  { t0: CUE.six, t1: SE(20) + 0.1, text: '6 in', at: [-2.4, 0.75, 1.45], bg: '#fff1c9' },
);
FX.bubbles.push(
  { t0: CUE.gills - 0.3, t1: SE(8) + 0.1, icon: 'drop', at: headOf(crab) },
  { t0: CUE.tropics - 0.2, t1: SE(13) + 0.1, icon: 'sun', at: headOf(crab), dx: -140 },
  { t0: CUE.bury - 0.2, t1: SE(18) + 0.1, icon: 'burrow', at: headOf(crab) },
  { t0: CUE.borrow - 0.5, t1: SE(24) + 0.1, icon: 'shell', at: headOf(crab) },
  { t0: CUE.groups - 0.9, t1: SE(30) + 0.1, icon: 'friends', at: headOf(crab) },
);
FX.arrows.push(
  { t0: CUE.damp - 0.2, t1: SE(5) + 0.1, from: [-1.2, 0.8, 0.5], to: [-1.2, 3.0, 0.5], col: '#8fd7f2' },
  { t0: CUE.damp - 0.1, t1: SE(5) + 0.1, from: [0.9, 0.8, 0.5], to: [0.9, 3.0, 0.5], col: '#8fd7f2' },
  { t0: CUE.warms, t1: SE(15) + 0.1, from: [-2.3, 0.6, -0.6], to: [-2.3, 2.6, -0.6], col: '#ff7a3d' },
  { t0: CUE.warms + 0.15, t1: SE(15) + 0.1, from: [-1.0, 0.6, -0.6], to: [-1.0, 2.6, -0.6], col: '#ff7a3d' },
  { t0: CUE.six - 0.05, t1: SE(20) + 0.1, from: [-2.85, 0.75, 1.45], to: [-2.85, 1.45, 1.45], col: '#fff1c9', speed: 0.01, w: 30 },
  { t0: CUE.six - 0.05, t1: SE(20) + 0.1, from: [-2.85, 0.75, 1.45], to: [-2.85, 0.05, 1.45], col: '#fff1c9', speed: 0.01, w: 30 },
);
FX.ticks.push(
  { t0: CUE.everything - 0.25, t1: SE(28) + 0.3, at: [0, 3.55, 1.0] },
  { t0: CUE.everything - 0.1, t1: SE(28) + 0.3, at: [1.9, 3.0, -1.1] },
  { t0: CUE.everything + 0.05, t1: SE(28) + 0.3, at: [-1.6, 2.9, -1.4] },
  { t0: CUE.everything + 0.2, t1: SE(28) + 0.3, at: [-2.2, 1.0, 1.2] },
  { t0: CUE.everything + 0.35, t1: SE(28) + 0.3, at: [2.3, 2.3, 0.0] },
  { t0: CUE.everything + 0.5, t1: SE(28) + 0.3, at: [-1.9, 1.9, 0.55] },
  { t0: CUE.wall - 0.1, t1: SE(21) + 0.2, at: [-1.6, 3.0, -1.4] },
  { t0: CUE.under, t1: SE(21) + 0.2, at: [-1.6, -0.6, 1.5], cross: true },
  { t0: CUE.dont, t1: SE(42) + 0.1, at: () => ROOM.hand.localToWorld(V(0.9, 0.3, 0)), cross: true },
);
FX.marks.push(
  { t0: CUE.climb + 0.6, t1: SE(3), kind: 'bang', at: headOf(crab) },
  { t0: CUE.slow, t1: SE(8), kind: 'dots', at: headOf(crab) },
  { t0: CUE.frozen, t1: SE(13), kind: 'dots', at: headOf(crab) },
  { t0: CUE.glass, t1: SE(17), kind: 'bang', at: headOf(crab) },
  { t0: CUE.tight, t1: SE(23), kind: 'anger', at: headOf(crab) },
  { t0: CUE.alone - 0.1, t1: SE(29), kind: 'q', at: headOf(crab) },
  { t0: CUE.sleep + 0.5, t1: SE(32), kind: 'z', at: headOf(crab2), col: '#bfe3ff' },
  { t0: CUE.gone - 0.1, t1: SE(34), kind: 'q', at: headOf(crab2) },
);
FX.mist.push({ t0: CUE.mist - 0.1, t1: SE(10) + 0.2, x0: -2.7, x1: 2.7, y0: 0.4, y1: 3.0 });
FX.jumps.push(
  { t0: CUE.night1 - 0.15, t1: SE(2), text: 'that night' },
  { t0: S0(7), t1: CUE.slow, text: '3 days later' },
  { t0: CUE.months, t1: CUE.tight, text: '3 months later' },
  { t0: CUE.night2 - 0.25, t1: SE(29), text: 'that night' },
  { t0: S0(34), t1: CUE.gone + 0.2, text: '2 weeks later' },
  { t0: S0(35), t1: CUE.find, text: '4 days later' },
  { t0: CUE.rewind - 0.05, t1: RW_END + 0.1, text: 'rewind', icon: 'rew' },
);

// ---------- shots: one per sentence (a few split at a word) ----------
// [start, camStart pos, look, camEnd pos, look, fov]
const crabAt = (dy = 0.4, dx = 0, dz = 0) => () => { const v = crab.root.position; return [v.x + dx, v.y + dy, v.z + dz]; };
const WIDE0 = [[0.4, 1.6, 17.2], [0, 0.0, 0]], WIDE1 = [[-0.4, 2.0, 15.8], [0, 0.3, 0]];
const SHOTS = [
  [0, ...WIDE0, ...WIDE1, 40],
  [S0(1), [2.2, 2.4, 7.2], crabAt(0.4), [1.6, 2.0, 6.0], crabAt(0.4), 36],
  [S0(2), [-1.5, 2.4, 9.5], [1.0, 1.0, 0.3], [1.0, 3.2, 8.2], [2.6, 1.7, 0.6], 40],
  [CUE.walksOut, [5.6, 3.4, 7.4], [3.0, 2.6, 0.8], [6.2, 2.4, 7.2], [3.2, 1.5, 0.9], 38],
  [S0(3) + 1.5, [5.8, 1.6, 6.6], crabAt(0.4), [5.0, 1.1, 5.8], crabAt(0.35), 38],
  [S0(4), [1.2, 7.0, 10.5], [0, 3.0, 0], [0.5, 6.4, 9.6], [0, 3.0, 0], 40],
  [S0(5), [-2.5, 2.2, 8.5], [-0.2, 1.8, 0.2], [-1.5, 2.6, 8.0], [0.2, 2.2, 0.2], 40],
  [S0(6), [1.5, 4.6, 8.0], [0, 3.1, 0.6], [0.6, 4.2, 7.0], [0, 3.1, 0.8], 40],
  [S0(7), [-1.2, 1.6, 5.6], crabAt(0.35), [-0.6, 1.3, 4.8], crabAt(0.35), 38],
  [S0(8), [1.0, 1.5, 4.4], crabAt(0.4), [0.4, 1.4, 4.0], crabAt(0.45), 36],
  [S0(9), [4.6, 2.4, 8.8], [2.6, 1.4, -0.2], [5.4, 2.6, 8.2], [2.8, 1.6, -0.4], 40],
  [S0(10), [0.6, 2.4, 9.6], [0.6, 1.8, -0.4], [1.2, 2.4, 8.2], [1.4, 2.0, -0.6], 40],
  [S0(11), [2.6, 2.8, 5.6], [1.9, 2.4, -1.1], [2.2, 2.6, 4.8], [1.9, 2.4, -1.1], 38],
  [S0(12), [3.4, 2.0, 4.6], crabAt(0.4), [2.9, 1.7, 3.8], crabAt(0.4), 38],
  [S0(13), [1.4, 1.4, 3.6], crabAt(0.45), [1.6, 1.3, 3.2], crabAt(0.5), 36],
  [S0(14), [-0.8, 3.2, 9.0], [-1.6, 2.0, -1.4], [-0.2, 2.8, 8.0], [-1.6, 2.1, -1.4], 40],
  [S0(15), [0.2, 2.6, 12.0], [0.1, 1.4, -0.4], [-0.2, 2.4, 11.2], [0.1, 1.5, -0.4], 40],
  [S0(16), [-3.4, 3.4, 8.0], [-1.6, 2.2, -1.4], [-2.4, 3.0, 7.4], [-1.4, 2.0, -1.2], 40],
  [S0(17), [-0.4, 1.0, 4.4], crabAt(0.35), [-0.7, 0.8, 3.8], crabAt(0.3), 36],
  [S0(18), [0.4, 1.3, 4.0], crabAt(0.45), [-0.2, 1.4, 3.6], crabAt(0.5), 36],
  [S0(19), [2.6, 5.5, 10.0], [0.3, 2.2, 0], [1.6, 4.4, 9.4], [0.2, 1.8, 0], 40],
  [S0(20), [-1.6, 1.4, 7.0], [-1.8, 0.8, 1.2], [-1.0, 1.2, 6.2], [-1.8, 0.8, 1.2], 40],
  [S0(21), [-0.6, 1.8, 11.5], [-1.4, 1.2, -0.5], [-1.2, 1.4, 10.4], [-1.5, 1.0, -0.5], 40],
  [S0(22), [1.6, 2.2, 8.5], [0, 1.0, 0.8], [0.6, 1.8, 7.6], [0, 1.0, 0.8], 40],
  [S0(23), [-1.6, 2.4, 5.0], crabAt(0.4), [-1.0, 2.2, 4.4], crabAt(0.45), 38],
  [S0(24), [0.6, 2.2, 4.0], crabAt(0.5), [0.0, 2.0, 3.6], crabAt(0.55), 36],
  [S0(25), [3.6, 3.4, 7.0], [1.9, 1.6, -0.2], [3.0, 3.0, 6.2], [1.9, 1.6, -0.2], 40],
  [S0(26), [-0.4, 2.8, 7.4], crabAt(0.45), [1.6, 2.6, 6.4], crabAt(0.45), 40],
  [S0(27), [3.4, 2.8, 5.8], [1.8, 1.8, 0], [2.8, 2.6, 5.2], [1.8, 1.8, 0], 40],
  [S0(28), [0.6, 2.6, 16.0], [0, 1.4, 0], [0, 2.4, 14.4], [0, 1.6, 0], 40],
  [S0(29), [0.8, 4.0, 9.6], crabAt(0.4), [-0.6, 3.6, 9.0], crabAt(0.4), 40],
  [S0(30), [1.2, 2.2, 5.8], crabAt(0.6), [0.6, 2.1, 5.2], crabAt(0.65), 38],
  [S0(31), [2.6, 2.8, 6.4], [1.2, 1.9, 0.2], [2.0, 2.6, 5.6], [1.2, 1.9, 0.2], 40],
  [S0(32), [0.6, 3.0, 9.6], [-0.4, 1.6, 0], [-1.6, 2.6, 7.4], [-1.8, 1.8, -0.4], 40],
  [S0(33), [-0.4, 3.0, 5.6], [-1.85, 2.6, -0.5], [-0.8, 2.8, 5.0], [-1.85, 2.6, -0.5], 38],
  [S0(34), [3.2, 2.6, 8.4], [0.6, 1.6, 0], [2.4, 2.4, 7.4], [0.6, 1.7, 0], 40],
  [S0(35), [1.5, 3.4, 8.0], [0.75, 1.4, 0.5], [0.9, 2.8, 5.6], [0.75, 1.4, 0.5], 40],
  [S0(36), [1.5, 2.4, 3.8], [0.75, 1.4, 0.5], [1.0, 2.2, 3.4], [0.75, 1.4, 0.5], 36],
  [S0(37), [2.0, 4.2, 11.0], [0.75, 2.6, 0.4], [1.8, 4.8, 12.0], [0.75, 3.3, 0.4], 40],
  [S0(39), [1.4, 2.4, 4.0], [0.75, 1.45, 0.5], [1.0, 2.2, 3.6], [0.75, 1.45, 0.5], 36],
  [S0(40), [0.6, 1.0, 6.6], [0.1, 0.8, 0.3], [0.3, 0.9, 6.0], [0.0, 0.8, 0.3], 40],
  [S0(41), [1.2, 2.6, 7.0], [0.2, 1.2, 0.5], [0.8, 2.4, 6.4], [0.2, 1.2, 0.5], 38],
  [S0(42), [0.8, 3.4, 9.2], [-0.2, 1.6, 0.4], [0.4, 3.6, 10.2], [-0.1, 2.0, 0.4], 40],
  [S0(43), ...WIDE1, ...WIDE0, 40],
];
function shotAt(t) { let k = 0; for (let i = 0; i < SHOTS.length; i++) if (t >= SHOTS[i][0]) k = i; return k; }
function camera_(t) {
  const k = shotAt(t), s = SHOTS[k], t0 = s[0], t1 = k + 1 < SHOTS.length ? SHOTS[k + 1][0] : END;
  const u = easeIO(prog(t, t0, t1)); const f = x => (typeof x === 'function' ? x() : x);
  const p = vlerp(f(s[1]), f(s[3]), u), l = vlerp(f(s[2]), f(s[4]), u);
  let shake = 0;
  for (const h of [CUE.lid, CUE.glass, CUE.stop]) if (t > h && t < h + 0.25) shake = 0.06 * (1 - (t - h) / 0.25);
  setCam([p.x, p.y, p.z], [l.x, l.y, l.z], s[5], shake, t);
  return k;
}
