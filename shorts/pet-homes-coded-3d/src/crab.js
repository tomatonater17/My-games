// crab.js: a hermit crab built from primitives. Pose = {pos, yaw, pitch, walk, walkAmt, retract, bury, wiggle}.
const CR = 1.25; // crab scale
class Crab {
  constructor(o = {}) {
    this.root = new THREE.Group(); scene.add(this.root);
    this.tilt = new THREE.Group(); this.root.add(this.tilt);
    this.mats = {
      body: toon(o.body ?? 0xd9573a, { unique: true }), claw: toon(o.claw ?? 0x7d4fa0, { unique: true }),
      eye: toon(0x1f1b22), leg: toon(o.leg ?? 0xc9482f, { unique: true }),
    };
    this.shellG = new THREE.Group(); this.tilt.add(this.shellG);
    if (o.shell !== false) { this.shell = makeShell(this.shellG, 1, o.s1 ?? 0xeedcb2, o.s2 ?? 0xc98a55); }
    this.bodyG = new THREE.Group(); this.tilt.add(this.bodyG);
    this.blob = blob(0.95, 0.7, 0.05, 0.004, 0, this.root);
    this.build();
    this.root.scale.setScalar(o.scale ?? CR);
  }
  build() {
    const b = this.bodyG, M = this.mats;
    b.position.set(0.24, 0.2, 0);
    this.cara = sph(0.13, M.body, 0.04, 0.04, 0, b, 18); this.cara.scale.set(1.15, 0.85, 1.05);
    this.eyes = [];
    for (const s of [1, -1]) {
      rod(V(0.1, 0.1, s * 0.045), V(0.19, 0.28, s * 0.065), 0.02, M.body, b, 8);
      this.eyes.push(sph(0.042, M.eye, 0.195, 0.3, s * 0.066, b, 12));
      const a1 = V(0.15, 0.07, s * 0.035), a2 = V(0.4, 0.27, s * 0.13), a3 = V(0.6, 0.2, s * 0.22);
      rod(a1, a2, 0.009, M.leg, b, 5); rod(a2, a3, 0.008, M.leg, b, 5);
    }
    // big left claw (purple) and small right claw
    const claw = (s, k, mat) => {
      const g = new THREE.Group(); g.position.set(0.1, -0.02, s * 0.08); b.add(g);
      rod(V(0, 0, 0), V(0.12 * k, -0.02, s * 0.06 * k), 0.035 * k, M.body, g, 8);
      const palm = sph(0.1 * k, mat, 0.2 * k, -0.03, s * 0.07 * k, g, 14); palm.scale.set(1.35, 0.95, 0.7);
      const f = new THREE.Mesh(new THREE.ConeGeometry(0.045 * k, 0.16 * k, 8), mat); f.position.set(0.33 * k, -0.04, s * 0.07 * k); f.rotation.z = -Math.PI / 2; g.add(f);
      return g;
    };
    this.bigClaw = claw(1, 1.25, M.claw); this.smallClaw = claw(-1, 0.75, M.body);
    // walking legs: 2 per side, 2 segments each
    this.legs = [];
    for (const s of [1, -1]) for (const k of [0, 1]) {
      const th = rod(V(0, 0, 0), V(0, 1, 0), 0.028, M.leg, b, 7), sh = rod(V(0, 0, 0), V(0, 1, 0), 0.024, M.leg, b, 7);
      const tipM = sph(0.028, M.claw, 0, 0, 0, b, 8);
      this.legs.push({ s, k, th, sh, tip: tipM });
    }
  }
  pose(p) {
    const r = this.root, sc = p.scale ?? CR;
    r.visible = p.visible !== false; if (!r.visible) return;
    r.scale.setScalar(sc);
    r.position.set(p.pos[0], p.pos[1] - (p.bury ?? 0), p.pos[2]);
    r.rotation.set(0, p.yaw ?? 0, 0);
    this.tilt.rotation.set(p.roll ?? 0, 0, p.pitch ?? 0);   // pitch: climbing (rotate about z)
    const ret = clamp(p.retract ?? 0), walk = p.walk ?? 0, wa = p.walkAmt ?? 0, wig = p.wiggle ?? 0;
    // shell bob while walking
    this.shellG.position.y = Math.abs(Math.sin(walk * 2)) * 0.03 * wa;
    this.shellG.rotation.z = Math.sin(walk * 2) * 0.04 * wa + Math.sin(wig * 9) * 0.08 * (wig > 0 ? 1 : 0);
    this.shellG.scale.setScalar(p.shellScale ?? 1);
    // body retracts into the opening
    const bs = (p.bodyScale ?? 1) * lerp(1, 0.35, ret);
    this.bodyG.scale.setScalar(bs);
    this.bodyG.position.set(lerp(0.24, 0.16, ret) * (p.shellScale ?? 1) + (p.bodyFwd ?? 0), lerp(0.2, 0.24, ret), 0);
    this.bodyG.rotation.z = (p.lookUp ?? 0);
    this.bigClaw.rotation.y = Math.sin((p.clawT ?? 0) * 14) * 0.3 * (p.clawAmt ?? 0);
    this.bigClaw.rotation.z = -(p.clawLift ?? 0);
    // legs: hips on the body, feet on the ground (body-local y = -0.2 / bs)
    const groundY = -0.2 / Math.max(0.3, bs) * (1 - ret) + (-0.02) * ret;
    for (const L of this.legs) {
      const ph = walk + (L.k ? Math.PI : 0) + (L.s > 0 ? Math.PI / 2 : 0);
      const hip = V(L.k ? -0.02 : 0.06, -0.03, L.s * 0.08);
      const swing = Math.sin(ph) * 0.08 * wa, lift = Math.max(0, Math.cos(ph)) * 0.06 * wa;
      let foot = V((L.k ? 0.06 : 0.3) + swing, groundY + lift, L.s * (L.k ? 0.34 : 0.3));
      if (p.scrape) foot = V(0.32 + Math.sin(p.scrape * 18 + L.k * 2) * 0.06, groundY + Math.abs(Math.sin(p.scrape * 18 + L.k)) * 0.05, L.s * (0.2 + L.k * 0.06));
      if (p.splay) foot = V(L.k ? -0.05 : 0.32, groundY + 0.02, L.s * (L.k ? 0.42 : 0.38));
      foot.lerp(V(0.05, -0.02, L.s * 0.08), ret);
      const knee = hip.clone().lerp(foot, 0.45).add(V(0.02, p.splay ? 0.04 : lerp(0.14, 0.02, ret), L.s * 0.05));
      setRod(L.th, hip, knee); setRod(L.sh, knee, foot); L.tip.position.copy(foot);
    }
    this.blob.visible = !p.noBlob && (p.pitch ?? 0) === 0;
  }
  headWorld() { const v = V(0.2, 0.45, 0); this.bodyG.localToWorld(v.set(0.2, 0.42, 0)); return v; }
  worldAt(x, y, z) { return this.tilt.localToWorld(V(x, y, z)); }
}

// the molt: a pale crab body with no shell, lying flat
function makeMolt() {
  const c = new Crab({ shell: false, body: 0xf3dcc8, claw: 0xe6cbe0, leg: 0xeed2bd, scale: CR });
  c.bodyG.scale.setScalar(1);
  // a soft pale abdomen curl where the shell was
  const ab = sph(0.16, c.mats.body, -0.02, 0.14, 0, c.tilt, 14); ab.scale.set(1.5, 0.6, 0.9);
  const ab2 = sph(0.1, c.mats.body, -0.22, 0.16, 0.02, c.tilt, 12); ab2.scale.set(1.3, 0.6, 0.8);
  return c;
}
