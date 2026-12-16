// room.js: the diorama. Everything is built once and switched by cues in timeline.js.
const C = {
  mint: 0xcfe3d6, mint2: 0xbdd6c6, wood: 0xd4a76e, woodDk: 0xb98a55, floor: 0xa9805a, ink: 0x2a2530,
  frame: 0x2b2a30, sand: 0xe4c891, sandDk: 0xc9a46a, white: 0xf7f4ee, sky: 0xbfe0ef, leaf: 0x7fb26a, leafDk: 0x5f9653,
  bowl: 0x9fb0c2, water: 0x8fd0e6, mat: 0xe8743b, pot: 0xc9714a,
};
const TANK = { x0: -3, x1: 3, z0: -1.4, z1: 1.4, h: 3.2 };
const ROOM = {};

// ---------- room shell ----------
(function buildRoom() {
  const g = new THREE.Group(); scene.add(g); ROOM.g = g;
  box(30, 0.3, 14, toon(C.floor), 0, -4.35, 2, g);                     // floor
  // back wall with a window hole (x 0.9..4.5, y 4.4..8.2)
  const wz = -2.6, wm = toon(C.mint);
  [box(13.9, 16, 0.3, wm, -6.05, 4, wz, g), box(9.5, 16, 0.3, wm, 9.25, 4, wz, g),
   box(3.6, 8.8, 0.3, wm, 2.7, -0.0, wz, g), box(3.6, 3.8, 0.3, wm, 2.7, 10.1, wz, g)].forEach(m => m.userData.inkGroup = 210);
  box(0.3, 16, 12, toon(C.mint2), -9.5, 4, 3.4, g);                      // side wall
  box(30, 0.5, 0.12, toon(C.white), 0, -3.95, wz + 0.2, g);              // skirting
  // window frame
  const wf = toon(C.white);
  box(3.9, 0.25, 0.5, wf, 2.7, 4.35, wz + 0.1, g); box(3.9, 0.22, 0.4, wf, 2.7, 8.3, wz + 0.1, g);
  box(0.22, 4.1, 0.4, wf, 0.8, 6.3, wz + 0.1, g); box(0.22, 4.1, 0.4, wf, 4.6, 6.3, wz + 0.1, g);
  box(0.12, 3.8, 0.2, wf, 2.7, 6.3, wz + 0.05, g); box(3.6, 0.12, 0.2, wf, 2.7, 6.3, wz + 0.05, g);
  box(4.3, 0.18, 0.9, wf, 2.7, 4.25, wz + 0.4, g);                       // sill
  // outside: sky + garden
  box(14, 12, 0.1, flat(C.sky), 2.7, 6, -7.5, g);
  const lm = toon(C.leaf), ld = toon(C.leafDk);
  [[1.0, 4.6, -5.2, 1.3], [2.6, 4.9, -5.6, 1.6], [4.2, 4.5, -5.0, 1.2], [5.4, 5.0, -5.8, 1.5], [0.0, 5.2, -6.2, 1.4]].forEach((b, i) => sph(b[3], i % 2 ? lm : ld, b[0], b[1], b[2], g, 16));
  cylY(0.22, 0.28, 4, toon(0x8a6141), 3.8, 6.2, -6.6, g, 10);
  sph(1.7, lm, 3.8, 8.6, -6.6, g, 16); sph(1.2, ld, 2.6, 8.0, -6.3, g, 16);
  box(14, 0.6, 0.3, toon(0xe9e3d6), 2.7, 3.9, -4.2, g);                  // garden fence
  for (let i = 0; i < 9; i++) box(0.3, 1.6, 0.2, toon(0xf1ece2), -1.3 + i * 0.95, 4.3, -4.1, g);
  // picture on the wall: a wave and a sun, my own drawing
  const pc = document.createElement('canvas'); pc.width = 256; pc.height = 192; const p = pc.getContext('2d');
  p.fillStyle = '#f5d8a8'; p.fillRect(0, 0, 256, 192); p.fillStyle = '#f29b4b'; p.beginPath(); p.arc(170, 70, 34, 0, 7); p.fill();
  p.fillStyle = '#4e8fb8'; p.beginPath(); p.moveTo(0, 120); for (let x = 0; x <= 256; x += 8) p.lineTo(x, 120 + Math.sin(x / 22) * 10); p.lineTo(256, 192); p.lineTo(0, 192); p.fill();
  p.fillStyle = '#e8c98e'; p.fillRect(0, 168, 256, 24);
  const pt = new THREE.CanvasTexture(pc);
  box(3.2, 2.5, 0.16, toon(0x3b3036), -3.2, 7.0, wz + 0.2, g);
  const pic = new THREE.Mesh(new THREE.PlaneGeometry(2.8, 2.1), flat(0xffffff, 1, { map: pt, noInk: false })); pic.material.transparent = false; pic.material.depthWrite = true; pic.material.userData.noInk = true;
  pic.position.set(-3.2, 7.0, wz + 0.29); g.add(pic);
})();

// ---------- cabinet ----------
(function buildCabinet() {
  const g = new THREE.Group(); scene.add(g); ROOM.cab = g;
  const w = toon(C.wood), wd = toon(C.woodDk);
  box(8.6, 0.3, 3.9, wd, 0, -0.15, 0, g);                               // top
  box(8.2, 3.6, 3.5, w, 0, -2.1, -0.05, g);                             // body
  box(8.0, 0.35, 3.3, wd, 0, -4.05, 0, g);                              // plinth
  box(3.85, 3.1, 0.12, w, -2.0, -2.1, 1.72, g); box(3.85, 3.1, 0.12, w, 2.0, -2.1, 1.72, g);
  sph(0.11, toon(0x6b5a4a), -0.35, -1.6, 1.82, g, 12); sph(0.11, toon(0x6b5a4a), 0.35, -1.6, 1.82, g, 12);
  blob(9.5, 4.6, 0, -4.18, 0.2, g);
  // plant on the right of the top
  const pot = lathe([[0, 0], [0.42, 0], [0.5, 0.75], [0.55, 0.8], [0.55, 0.9], [0, 0.9]], toon(C.pot), g); pot.position.set(3.8, 0, -1.15);
  const lf = toon(C.leaf), lf2 = toon(C.leafDk);
  for (let i = 0; i < 7; i++) {
    const a = i * 0.9, L = 1.0 + hash(i) * 0.7;
    const leaf = new THREE.Mesh(new THREE.ConeGeometry(0.11, L, 6), i % 2 ? lf : lf2);
    leaf.position.set(3.8 + Math.cos(a) * 0.18, 0.9 + L / 2 - 0.05, -1.15 + Math.sin(a) * 0.18);
    leaf.rotation.set(Math.sin(a) * 0.35, 0, -Math.cos(a) * 0.35); g.add(leaf);
  }
})();

// ---------- tank ----------
(function buildTank() {
  const g = new THREE.Group(); scene.add(g); ROOM.tank = g;
  const fm = toon(C.frame), t = 0.09, { x0, x1, z0, z1, h } = TANK;
  const W = x1 - x0, D = z1 - z0;
  // bottom rim and top rim
  for (const y of [t / 2, h - t / 2]) {
    box(W + t, t * (y < 1 ? 1.6 : 1), t, fm, 0, y, z0, g); box(W + t, t * (y < 1 ? 1.6 : 1), t, fm, 0, y, z1, g);
    box(t, t * (y < 1 ? 1.6 : 1), D + t, fm, x0, y, 0, g); box(t, t * (y < 1 ? 1.6 : 1), D + t, fm, x1, y, 0, g);
  }
  for (const x of [x0, x1]) for (const z of [z0, z1]) box(t * 0.8, h, t * 0.8, fm, x, h / 2, z, g);
  // glass floor (seen through the sides when empty)
  box(W, 0.05, D, toon(0xbcd5d3), 0, 0.03, 0, g);
  const glass = toon(0xa9d6dc, { transparent: true, opacity: 0.16, noInk: true, side: THREE.DoubleSide });
  const pz = (w, hh, x, y, z, ry) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, hh), glass); m.position.set(x, y, z); m.rotation.y = ry; m.renderOrder = 5; g.add(m); return m; };
  ROOM.glassFront = pz(W, h, 0, h / 2, z1, 0); pz(W, h, 0, h / 2, z0, 0); pz(D, h, x0, h / 2, 0, Math.PI / 2); pz(D, h, x1, h / 2, 0, Math.PI / 2);
  // two slanted white streaks on the front glass
  const sm = flat(0xffffff, 0.55);
  [[-1.9, 2.2, 0.16, 1.5], [-1.55, 2.35, 0.08, 1.1], [2.2, 1.4, 0.12, 1.2]].forEach(s => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(s[2], s[3]), sm); m.position.set(s[0], s[1], z1 + 0.02); m.rotation.z = -0.5; m.renderOrder = 6; g.add(m);
  });
})();

// helpers for tank items
function itemGroup(name) { const g = new THREE.Group(); scene.add(g); ROOM[name] = g; return g; }

// thin sand (start) and deep substrate (later). Both are one box whose height is animated.
const sandTex = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  g.fillStyle = '#e4c891'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 700; i++) { const x = hash(i) * 256, y = hash(i + 99) * 256, r = 1 + hash(i + 7) * 2.2; g.fillStyle = i % 3 ? 'rgba(170,125,70,0.45)' : 'rgba(255,240,210,0.6)'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
  for (let i = 0; i < 60; i++) { const x = hash(i + 300) * 256, y = hash(i + 400) * 256, a = hash(i + 500) * 6; g.strokeStyle = 'rgba(110,70,40,0.55)'; g.lineWidth = 1.6; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * 9, y + Math.sin(a) * 9); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 1.4); return t;
})();
(function buildSand() {
  const g = itemGroup('sand');
  const W = TANK.x1 - TANK.x0 - 0.08, D = TANK.z1 - TANK.z0 - 0.08;
  ROOM.sandMat = toon(C.sand, { unique: true });
  ROOM.sandBox = box(W, 1, D, ROOM.sandMat, 0, 0.5, 0, g);
  const top = new THREE.Mesh(new THREE.PlaneGeometry(W, D), flat(0xffffff, 1, { map: sandTex }));
  top.material.transparent = false; top.material.depthWrite = true;
  top.rotation.x = -Math.PI / 2; g.add(top); ROOM.sandTop = top;
  // tunnel pocket for the buried crab, only shown in see-through shots
  ROOM.pocket = sph(0.75, flat(0x6e4f33, 0.75), -0.15, 0.55, 0.45, g, 20); ROOM.pocket.scale.set(1.2, 0.55, 0.9);
})();
function setSandHeight(hgt, seeThrough = 0) {
  const g = ROOM.sand; ROOM.sandBox.scale.y = hgt; ROOM.sandBox.position.y = 0.05 + hgt / 2;
  ROOM.sandTop.position.y = 0.05 + hgt + 0.012;
  ROOM.sandMat.transparent = seeThrough > 0; ROOM.sandMat.uniforms.opacity.value = 1 - seeThrough * 0.62;
  ROOM.sandMat.depthWrite = seeThrough === 0; ROOM.sandMat.userData.noInk = seeThrough > 0;
  ROOM.sandTop.material.opacity = 1 - seeThrough * 0.6; ROOM.sandTop.material.transparent = seeThrough > 0;
  ROOM.sandBox.renderOrder = seeThrough > 0 ? 4 : 0; ROOM.sandTop.renderOrder = seeThrough > 0 ? 4 : 0;
  ROOM.pocket.visible = seeThrough > 0.01; ROOM.pocket.material.opacity = 0.7 * seeThrough;
}

// water dish
(function () {
  const g = itemGroup('dish');
  lathe([[0, 0], [0.55, 0], [0.75, 0.32], [0.8, 0.36], [0.72, 0.36], [0.52, 0.08], [0, 0.08]], toon(C.bowl), g, 36);
  const w = cylY(0.66, 0.66, 0.02, toon(C.water), 0, 0.26, 0, g, 36); w.userData.inkGroup = 200;
  blob(1.9, 1.3, 0, 0.005, 0, g);
  g.position.set(-1.9, 0, 0.55);
})();

// glass lid
(function () {
  const g = itemGroup('lid'), fm = toon(C.frame), t = 0.1, { x0, x1, z0, z1 } = TANK;
  box(x1 - x0 + 0.2, t, t, fm, 0, 0, z0 - 0.05, g); box(x1 - x0 + 0.2, t, t, fm, 0, 0, z1 + 0.05, g);
  box(t, t, z1 - z0 + 0.2, fm, x0 - 0.05, 0, 0, g); box(t, t, z1 - z0 + 0.2, fm, x1 + 0.05, 0, 0, g);
  box(t, t * 0.8, z1 - z0, fm, 0, 0, 0, g);
  const gl = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, z1 - z0), toon(0xa9d6dc, { transparent: true, opacity: 0.22, noInk: true, side: THREE.DoubleSide }));
  gl.rotation.x = -Math.PI / 2; gl.renderOrder = 6; g.add(gl);
  const sm = flat(0xffffff, 0.6); [[-1.5, 0.12], [1.4, 0.1]].forEach(s => { const m = new THREE.Mesh(new THREE.PlaneGeometry(s[1], 2.2), sm); m.rotation.x = -Math.PI / 2; m.rotation.z = 0.6; m.position.set(s[0], 0.03, 0); m.renderOrder = 7; g.add(m); });
  box(0.5, 0.12, 0.2, toon(0x55515c), 0, 0.09, z1 - 0.2, g);           // handle
})();

// spray bottle (on the cabinet, right) and hygrometer (inside, on the back glass)
(function () {
  const g = itemGroup('spray');
  lathe([[0, 0], [0.32, 0], [0.34, 0.9], [0.22, 1.15], [0.14, 1.3], [0, 1.3]], toon(0x7cc6d6), g);
  box(0.36, 0.3, 0.24, toon(0xf0f0f0), 0.1, 1.45, 0, g);
  box(0.34, 0.1, 0.1, toon(0xf0f0f0), 0.38, 1.52, 0, g);
  const tr = box(0.07, 0.32, 0.12, toon(0xe0645a), 0.18, 1.22, 0, g); tr.rotation.z = -0.4;
  blob(0.9, 0.9, 0, 0.005, 0, g);
  g.position.set(3.75, 0, -0.75); g.rotation.y = Math.PI * 0.95;
  const h = itemGroup('hygro');
  const d = cylY(0.42, 0.42, 0.1, toon(0xf4f1e8), 0, 0, 0, h, 32); d.rotation.x = Math.PI / 2;
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.06, 10, 32), toon(0x3a3640)); h.add(rim);
  for (let i = 0; i <= 10; i++) { const a = Math.PI * (1.15 - i * 0.13); const m = box(0.02, 0.07, 0.02, toon(0x3a3640), Math.cos(a) * 0.32, Math.sin(a) * 0.32 - 0.05, 0.06, h); m.rotation.z = a - Math.PI / 2; m.userData.inkGroup = 201; }
  ROOM.needle = new THREE.Group(); ROOM.needle.position.set(0, -0.05, 0.07); h.add(ROOM.needle);
  box(0.035, 0.3, 0.02, toon(0xd8413a), 0, 0.15, 0, ROOM.needle);
  sph(0.045, toon(0x3a3640), 0, -0.05, 0.08, h, 10);
  h.position.set(1.9, 2.45, TANK.z0 + 0.12);
})();

// heat mat on the back glass (outside) + thermostat on the cabinet
(function () {
  const g = itemGroup('mat');
  box(2.5, 1.45, 0.05, toon(C.mat), 0, 0, 0, g);
  for (let i = 0; i < 5; i++) box(2.2, 0.05, 0.03, toon(0xc95a2a), 0, -0.5 + i * 0.25, 0.04, g).userData.inkGroup = 202;
  g.position.set(-1.6, 2.15, TANK.z0 - 0.06);
  const th = itemGroup('thermo');
  box(0.55, 0.32, 0.4, toon(0xeceae4), 0, 0.16, 0, th);
  const dial = cylY(0.11, 0.11, 0.06, toon(0xe8743b), 0, 0.34, 0, th, 16);
  box(0.2, 0.08, 0.02, toon(0x2f2b33), 0, 0.2, 0.21, th);
  blob(0.9, 0.7, 0, 0.005, 0, th);
  th.position.set(-3.75, 0, 0.6);
  const cord = itemGroup('cord'); const cm = toon(0x2f2b33);
  ROOM.cordPts = [V(-3.6, 0.12, 0.45), V(-3.4, 0.1, -0.6), V(-3.2, 0.4, -1.5), V(-2.9, 1.6, -1.5)];
  for (let i = 0; i < 3; i++) rod(ROOM.cordPts[i], ROOM.cordPts[i + 1], 0.035, cm, cord, 6);
})();

// coconut-fibre bag that pours the substrate
(function () {
  const g = itemGroup('bag');
  box(1.1, 1.5, 0.6, toon(0xc79a62), 0, 0, 0, g);
  box(1.1, 0.2, 0.62, toon(0xa97d48), 0, 0.85, 0, g);
  const lc = document.createElement('canvas'); lc.width = 128; lc.height = 128; const l = lc.getContext('2d');
  l.fillStyle = '#f3ead8'; l.fillRect(0, 0, 128, 128); l.fillStyle = '#6a4a2e'; l.font = 'bold 30px sans-serif'; l.textAlign = 'center'; l.fillText('SAND', 64, 50); l.fillText('+COCO', 64, 90);
  const lab = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.8), flat(0xffffff, 1, { map: new THREE.CanvasTexture(lc) })); lab.material.transparent = false; lab.position.set(0, 0, 0.31); g.add(lab);
  ROOM.stream = cylY(0.07, 0.11, 1, toon(C.sand), 0, 0, 0, scene, 10);
})();

// spare shells: three sizes
function makeShell(parent, size, col1, col2) {
  const s = new THREE.Group(); parent.add(s);
  const m1 = toon(col1), m2 = toon(col2);
  const parts = [[0, 0.29, 0, 0.3, m1], [-0.24, 0.4, 0.02, 0.21, m2], [-0.4, 0.5, 0.03, 0.14, m1], [-0.51, 0.57, 0.035, 0.085, m2]];
  parts.forEach(p => sph(p[3], p[4], p[0], p[1], p[2], s, 18));
  const tip = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.16, 10), m1); tip.position.set(-0.6, 0.62, 0.04); tip.rotation.z = Math.PI / 2 + 0.5; s.add(tip);
  // dark opening
  const op = sph(0.17, toon(0x4a3530), 0.2, 0.22, 0, s, 14); op.scale.set(0.5, 1, 1.1);
  s.scale.setScalar(size); return s;
}
(function () {
  const g = itemGroup('shells');
  const a = new THREE.Group(); a.position.set(1.4, 0, -0.5); a.rotation.y = 2.4; g.add(a); makeShell(a, 1.25, 0xf1e3c4, 0xd9a06a); blob(0.9, 0.7, 0, 0.005, 0, a);
  const b = new THREE.Group(); b.position.set(2.1, 0, 0.35); b.rotation.y = -2.6; g.add(b); makeShell(b, 1.45, 0xf4d0c8, 0xd48a7f); blob(1.0, 0.8, 0, 0.005, 0, b);
  const c = new THREE.Group(); c.position.set(2.45, 0, -0.75); c.rotation.y = 2.9; g.add(c); makeShell(c, 1.7, 0xe8e4f2, 0x9a8fc4); blob(1.2, 0.9, 0, 0.005, 0, c);
  ROOM.shellB = b;
})();

// cartoon hand with a scoop (for the twist)
(function () {
  const g = itemGroup('hand');
  const skin = toon(0xf0c29b), sleeve = toon(0x5a7bc0);
  box(0.75, 3.2, 0.7, sleeve, 0, 2.2, 0, g);
  box(0.72, 0.6, 0.5, skin, 0, 0.35, 0, g);
  const th = box(0.2, 0.42, 0.2, skin, 0.42, 0.42, 0, g); th.rotation.z = -0.5;
  const handle = rod(V(0, 0.2, 0), V(0, -0.8, 0.0), 0.07, toon(0xe0645a), g);
  const cup = lathe([[0, 0], [0.42, 0.02], [0.5, 0.25], [0.46, 0.27], [0.38, 0.06], [0, 0.04]], toon(0xe0645a), g, 24); cup.position.set(0, -1.05, 0);
  ROOM.scoopCup = cup;
})();

// item cue state
function showItem(name, t, tIn, tOut = 1e9, base = 1) {
  const g = ROOM[name]; let s = popS(t, tIn) * base;
  if (t > tOut) s *= 1 - clamp((t - tOut) / 0.25);
  g.visible = s > 0.001; g.scale.setScalar(Math.max(0.001, s));
  return s;
}
