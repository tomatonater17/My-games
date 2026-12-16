// fx.js: puffs (3D), captions, name tags, labels, bubbles, arrows, ticks, marks, time jumps (2D overlay).
const FX = { puffs: [], tags: [], labels: [], bubbles: [], arrows: [], ticks: [], marks: [], jumps: [], mist: [], showCaptions: true, showTags: true };
const FONT = 'Poppins';

// ---------- 3D puffs ----------
const puffPool = []; const puffMat = toon(0xffffff);
for (let i = 0; i < 90; i++) { const m = sph(1, puffMat, 0, 0, 0, scene, 14); m.visible = false; puffPool.push(m); }
function drawPuffs(t) {
  let k = 0; puffPool.forEach(m => m.visible = false);
  for (const P of FX.puffs) {
    const u = (t - P.t) / (P.dur ?? 0.55); if (u < 0 || u > 1) continue;
    const n = P.n ?? 12;
    for (let i = 0; i < n && k < puffPool.length; i++, k++) {
      const a = hash(i * 3.1 + P.t) * Math.PI * 2, e = (hash(i * 7.7 + P.t) - 0.25) * 1.3;
      const dir = V(Math.cos(a) * Math.cos(e), Math.abs(Math.sin(e)) * 0.8 + 0.15, Math.sin(a) * Math.cos(e) * 0.7);
      const d = P.r * (0.35 + 0.65 * easeOut(u)) * (0.7 + hash(i + 11) * 0.5);
      const s = P.size * (0.6 + hash(i * 1.7) * 0.6) * Math.sin(Math.PI * Math.min(1, u * 1.15 + 0.08));
      const m = puffPool[k]; m.visible = s > 0.01;
      m.position.set(P.pos[0] + dir.x * d, P.pos[1] + dir.y * d, P.pos[2] + dir.z * d); m.scale.setScalar(Math.max(0.001, s));
    }
  }
}

// ---------- 2D helpers ----------
function txt(s, x, y, size, fill, opts = {}) {
  ctx.save(); ctx.translate(x, y); if (opts.rot) ctx.rotate(opts.rot); if (opts.scale) ctx.scale(opts.scale, opts.scale);
  ctx.font = `${opts.weight ?? 800} ${size}px ${FONT}`; ctx.textAlign = opts.align ?? 'center'; ctx.textBaseline = 'middle';
  ctx.lineJoin = 'round'; ctx.miterLimit = 2;
  if (opts.stroke !== false) { ctx.strokeStyle = opts.strokeCol ?? '#2a2530'; ctx.lineWidth = opts.lw ?? size * 0.2; ctx.strokeText(s, 0, 0); }
  ctx.fillStyle = fill; ctx.fillText(s, 0, 0); ctx.restore();
}
function rrect(x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
const anchorOf = a => (typeof a === 'function' ? a() : V(a[0], a[1], a[2]));

// ---------- captions ----------
let CHUNKS = null;
function buildChunks() {
  CHUNKS = [];
  VO.forEach((S, si) => {
    let cur = [];
    S.words.forEach((w, wi) => {
      cur.push({ w: w[0].toLowerCase().replace(/[^a-z0-9'%\-]/g, ''), t: Math.max(w[1], S.start) });
      const raw = S.text.split(/\s+/)[wi] || '';
      const brk = /[,.?!:]$/.test(raw) || cur.length >= 3 || (cur.length >= 2 && /^(and|but|so|to|the|a|in|it|of|on|with)$/i.test((S.text.split(/\s+/)[wi + 1] || '')));
      if (brk || wi === S.words.length - 1) { CHUNKS.push({ words: cur, t0: cur[0].t, si }); cur = []; }
    });
  });
  for (let i = 0; i < CHUNKS.length; i++) {
    const nx = CHUNKS[i + 1]; const S = VO[CHUNKS[i].si];
    CHUNKS[i].t1 = nx ? Math.min(nx.t0, (nx.si !== CHUNKS[i].si ? S.end + 0.12 : nx.t0)) : S.end + 0.3;
  }
}
function drawCaptions(t) {
  if (!FX.showCaptions) return; if (!CHUNKS) buildChunks();
  const c = CHUNKS.find(c => t >= c.t0 - 0.02 && t < c.t1); if (!c) return;
  const words = c.words.filter(w => t >= w.t - 0.02);
  ctx.font = `800 74px ${FONT}`;
  const sp = 36, widths = words.map(w => ctx.measureText(w.w).width), total = widths.reduce((a, b) => a + b, 0) + sp * (words.length - 1);
  let x = OUT_W / 2 - total / 2; const y = FX.capY ?? 1180;
  words.forEach((w, i) => {
    const s = popS(t, w.t - 0.02, 0.2);
    txt(w.w, x + widths[i] / 2, y, 74, '#ffffff', { scale: s, lw: 16 }); x += widths[i] + sp;
  });
}

// ---------- name tags: typed letter by letter ----------
function drawTags(t) {
  if (!FX.showTags) return;
  for (const T of FX.tags) {
    if (t < T.t0 || t > T.t1) continue;
    const n = Math.min(T.text.length, Math.floor((t - T.t0) / 0.055) + 1);
    const p = toScreen(anchorOf(T.at)); if (p.behind) continue;
    const fade = 1 - prog(t, T.t1 - 0.2, T.t1);
    ctx.globalAlpha = fade;
    const s = T.size ?? 96; ctx.font = `900 ${s}px ${FONT}`;
    const full = ctx.measureText(T.text).width, part = T.text.slice(0, n);
    const x = clamp(p.x, full / 2 + 40, OUT_W - full / 2 - 40) - full / 2;
    txt(part, x, p.y, s, T.col ?? '#ff5fa2', { align: 'left', weight: 900, lw: s * 0.22, rot: T.rot ?? -0.04 });
    ctx.globalAlpha = 1;
  }
}

// ---------- number labels ----------
function drawLabels(t) {
  for (const L of FX.labels) {
    if (t < L.t0 || t > L.t1) continue;
    const p = toScreen(anchorOf(L.at)); if (p.behind) continue;
    const s = popS(t, L.t0, 0.3) * (1 - prog(t, L.t1 - 0.15, L.t1));
    ctx.save(); ctx.translate(p.x, p.y); ctx.scale(s, s);
    const fs = L.size ?? 64; ctx.font = `800 ${fs}px ${FONT}`; const w = ctx.measureText(L.text).width + fs * 0.9, h = fs * 1.45;
    rrect(-w / 2, -h / 2, w, h, h / 2); ctx.fillStyle = L.bg ?? '#ffffff'; ctx.fill(); ctx.lineWidth = 7; ctx.strokeStyle = '#2a2530'; ctx.stroke();
    ctx.restore(); if (s > 0.05) txt(L.text, p.x, p.y + fs * 0.04, fs, L.col ?? '#2a2530', { stroke: false, scale: s });
    if (L.drop) { ctx.save(); ctx.translate(p.x, p.y + h * 0.5 * s); ctx.scale(s, s); ctx.beginPath(); ctx.moveTo(-14, 0); ctx.lineTo(14, 0); ctx.lineTo(0, 22); ctx.closePath(); ctx.fillStyle = L.bg ?? '#fff'; ctx.fill(); ctx.lineWidth = 6; ctx.stroke(); ctx.restore(); }
  }
}

// ---------- thought bubbles with pictograms ----------
const ICONS = {
  drop(g) { g.fillStyle = '#5bb8e8'; g.beginPath(); g.moveTo(0, -62); g.bezierCurveTo(22, -24, 44, 0, 44, 22); g.arc(0, 22, 44, 0, Math.PI); g.bezierCurveTo(-44, 0, -22, -24, 0, -62); g.fill(); g.stroke(); g.fillStyle = '#fff'; g.beginPath(); g.ellipse(-16, 18, 8, 14, -0.4, 0, 7); g.fill(); },
  sun(g) { g.fillStyle = '#ffc43d'; for (let i = 0; i < 8; i++) { g.save(); g.rotate(i * Math.PI / 4); g.beginPath(); g.moveTo(-9, -46); g.lineTo(0, -68); g.lineTo(9, -46); g.closePath(); g.fill(); g.stroke(); g.restore(); } g.beginPath(); g.arc(0, 0, 36, 0, 7); g.fill(); g.stroke(); },
  burrow(g) { g.fillStyle = '#e4c891'; g.fillRect(-70, -50, 140, 100); g.strokeRect(-70, -50, 140, 100); g.fillStyle = '#7a5434'; g.beginPath(); g.ellipse(0, 18, 38, 20, 0, 0, 7); g.fill(); g.stroke(); g.fillStyle = '#d9573a'; g.beginPath(); g.arc(0, 20, 13, 0, 7); g.fill(); g.stroke(); g.strokeStyle = '#2a2530'; g.beginPath(); g.moveTo(-70, -22); g.lineTo(70, -22); g.stroke(); },
  shell(g) { g.fillStyle = '#eedcb2'; g.beginPath(); g.arc(-6, 6, 44, 0, 7); g.fill(); g.stroke(); g.beginPath(); g.arc(-20, -8, 26, 0, 7); g.fill(); g.stroke(); g.beginPath(); g.arc(-32, -22, 13, 0, 7); g.fill(); g.stroke(); g.fillStyle = '#4a3530'; g.beginPath(); g.ellipse(26, 22, 11, 18, 0, 0, 7); g.fill(); },
  friends(g) { [[-36, 10, '#eedcb2'], [36, 10, '#f4c6d8'], [0, -26, '#cfe0f4']].forEach(c => { g.fillStyle = c[2]; g.beginPath(); g.arc(c[0], c[1], 24, 0, 7); g.fill(); g.stroke(); g.fillStyle = '#d9573a'; g.beginPath(); g.arc(c[0] + 22, c[1] + 12, 9, 0, 7); g.fill(); g.stroke(); }); },
  heart(g) { g.fillStyle = '#ff6b8b'; g.beginPath(); g.moveTo(0, 40); g.bezierCurveTo(-60, 0, -40, -50, 0, -22); g.bezierCurveTo(40, -50, 60, 0, 0, 40); g.fill(); g.stroke(); },
};
function drawBubbles(t) {
  for (const B of FX.bubbles) {
    if (t < B.t0 || t > B.t1) continue;
    const p = toScreen(anchorOf(B.at)); if (p.behind) continue;
    const s = popS(t, B.t0, 0.35) * (1 - prog(t, B.t1 - 0.15, B.t1));
    const dx = B.dx ?? 130, dy = B.dy ?? -260, R = 105;
    const bx = clamp(p.x + dx, R + 30, OUT_W - R - 30), by = clamp(p.y + dy, R + 200, OUT_H);
    ctx.save(); ctx.lineWidth = 7; ctx.strokeStyle = '#2a2530'; ctx.fillStyle = '#fff';
    [[0.25, 14], [0.5, 22]].forEach(([k, r]) => { ctx.beginPath(); ctx.arc(lerp(p.x, bx, k), lerp(p.y - 40, by, k), r * s, 0, 7); ctx.fill(); ctx.stroke(); });
    ctx.translate(bx, by); ctx.scale(s, s); ctx.beginPath(); ctx.arc(0, 0, R, 0, 7); ctx.fill(); ctx.stroke();
    ctx.lineWidth = 5; ICONS[B.icon](ctx); ctx.restore();
  }
}

// ---------- arrows (heat, air) ----------
function drawArrows(t) {
  for (const A of FX.arrows) {
    if (t < A.t0 || t > A.t1) continue;
    const a = toScreen(anchorOf(A.from)), b = toScreen(anchorOf(A.to));
    const s = popS(t, A.t0, 0.3) * (1 - prog(t, A.t1 - 0.15, A.t1));
    const ph = ((t - A.t0) * (A.speed ?? 0.8)) % 1;
    const len = Math.hypot(b.x - a.x, b.y - a.y), ang = Math.atan2(b.y - a.y, b.x - a.x);
    ctx.save(); ctx.translate(lerp(a.x, b.x, ph * 0.3), lerp(a.y, b.y, ph * 0.3)); ctx.rotate(ang); ctx.scale(s, s);
    const L = len * 0.75, w = A.w ?? 26;
    ctx.beginPath(); ctx.moveTo(0, -w / 2); ctx.lineTo(L - w * 1.3, -w / 2); ctx.lineTo(L - w * 1.3, -w * 1.2); ctx.lineTo(L, 0); ctx.lineTo(L - w * 1.3, w * 1.2); ctx.lineTo(L - w * 1.3, w / 2); ctx.lineTo(0, w / 2); ctx.closePath();
    ctx.globalAlpha = 1 - ph * 0.5; ctx.fillStyle = A.col; ctx.fill(); ctx.lineWidth = 6; ctx.strokeStyle = '#2a2530'; ctx.stroke(); ctx.restore(); ctx.globalAlpha = 1;
  }
}

// ---------- green ticks ----------
function drawTicks(t) {
  for (const T of FX.ticks) {
    if (t < T.t0 || t > T.t1) continue;
    const p = toScreen(anchorOf(T.at)); if (p.behind) continue;
    const s = popS(t, T.t0, 0.3) * (1 - prog(t, T.t1 - 0.15, T.t1)); const r = 46;
    ctx.save(); ctx.translate(p.x, p.y); ctx.scale(s, s);
    ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fillStyle = T.cross ? '#e8423a' : '#3fbf5f'; ctx.fill(); ctx.lineWidth = 7; ctx.strokeStyle = '#2a2530'; ctx.stroke();
    ctx.beginPath(); if (T.cross) { ctx.moveTo(-16, -16); ctx.lineTo(16, 16); ctx.moveTo(16, -16); ctx.lineTo(-16, 16); } else { ctx.moveTo(-20, 2); ctx.lineTo(-6, 17); ctx.lineTo(22, -14); } ctx.lineWidth = 11; ctx.strokeStyle = '#fff'; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.stroke();
    ctx.restore();
  }
}

// ---------- marks over the head: ? ! ... zz ----------
function drawMarks(t) {
  for (const M of FX.marks) {
    if (t < M.t0 || t > M.t1) continue;
    const p = toScreen(anchorOf(M.at)); if (p.behind) continue;
    const s = popS(t, M.t0, 0.3) * (1 - prog(t, M.t1 - 0.12, M.t1)), bob = Math.sin(t * 6) * 8;
    if (M.kind === 'anger') {
      ctx.save(); ctx.translate(p.x + 50, p.y - 70 + bob); ctx.scale(s, s); ctx.strokeStyle = '#e8423a'; ctx.lineWidth = 12; ctx.lineCap = 'round';
      for (let i = 0; i < 4; i++) { ctx.save(); ctx.rotate(i * Math.PI / 2); ctx.beginPath(); ctx.moveTo(10, -30); ctx.quadraticCurveTo(10, -10, 30, -10); ctx.stroke(); ctx.restore(); } ctx.restore();
    } else {
      const ch = M.kind === 'q' ? '?' : M.kind === 'bang' ? '!' : M.kind === 'dots' ? '...' : 'z z';
      txt(ch, p.x + (M.dx ?? 40), p.y - 80 + bob, M.kind === 'dots' ? 120 : 110, M.col ?? '#ffd23d', { scale: s, lw: 18 });
    }
  }
}

// ---------- mist dots ----------
function drawMist(t) {
  for (const M of FX.mist) {
    const u = (t - M.t0) / (M.t1 - M.t0); if (u < 0 || u > 1) continue;
    for (let i = 0; i < 70; i++) {
      const st = hash(i * 2.3), life = ((u * 3 + st) % 1);
      const w = V(lerp(M.x0, M.x1, hash(i * 5.1)), lerp(M.y1, M.y0, life) + Math.sin(i + t * 3) * 0.08, lerp(-1.2, 1.2, hash(i * 9.7)));
      const p = toScreen(w); const r = (4 + hash(i) * 6) * Math.sin(Math.PI * life) * Math.min(1, u * 6, (1 - u) * 6);
      if (r <= 0.5) continue;
      ctx.beginPath(); ctx.arc(p.x, p.y, r, 0, 7); ctx.fillStyle = 'rgba(225,245,255,0.85)'; ctx.fill(); ctx.lineWidth = 2; ctx.strokeStyle = 'rgba(80,140,170,0.6)'; ctx.stroke();
    }
  }
}

// ---------- time jumps: top label + tape glitch ----------
function drawJumps(t) {
  for (const J of FX.jumps) {
    if (t < J.t0 || t > J.t1) continue;
    const g = 1 - prog(t, J.t0, J.t0 + 0.45);       // glitch strength
    if (g > 0) glitch(t, g);
    const s = popS(t, J.t0 + 0.05, 0.3) * (1 - prog(t, J.t1 - 0.15, J.t1));
    ctx.save(); ctx.translate(OUT_W / 2, 300); ctx.scale(s, s);
    ctx.font = `800 58px ${FONT}`; const w = ctx.measureText(J.text).width + 70 + (J.icon ? 70 : 0);
    rrect(-w / 2, -50, w, 100, 50); ctx.fillStyle = '#2a2530'; ctx.fill();
    ctx.restore();
    if (J.icon === 'rew') { ctx.save(); ctx.translate(OUT_W / 2 - (ctx.measureText(J.text).width) / 2 - 10, 300); ctx.scale(s, s); ctx.fillStyle = '#ffd23d'; for (const o of [0, 26]) { ctx.beginPath(); ctx.moveTo(o - 22, 0); ctx.lineTo(o + 4, -18); ctx.lineTo(o + 4, 18); ctx.closePath(); ctx.fill(); } ctx.restore(); }
    txt(J.text, OUT_W / 2 + (J.icon ? 30 : 0), 303, 58, '#ffffff', { stroke: false, scale: s });
  }
}
function glitch(t, g) {
  const n = 7; ctx.save();
  for (let i = 0; i < n; i++) {
    const y = Math.floor(hash(i * 3.3 + Math.floor(t * 30)) * OUT_H), h = 20 + hash(i * 7.1 + Math.floor(t * 30)) * 90;
    const dx = (hash(i * 5.7 + Math.floor(t * 30)) - 0.5) * 120 * g;
    ctx.drawImage(outCanvas, 0, y, OUT_W, h, dx, y, OUT_W, h);
  }
  ctx.globalAlpha = 0.25 * g; ctx.fillStyle = '#ffffff';
  for (let i = 0; i < 4; i++) ctx.fillRect(0, hash(i + Math.floor(t * 30)) * OUT_H, OUT_W, 4);
  ctx.globalAlpha = 1; ctx.restore();
}
function rewindLines(t, k) {
  ctx.save(); ctx.globalAlpha = 0.35 * k; ctx.fillStyle = '#ffffff';
  for (let i = 0; i < 9; i++) { const y = ((hash(i) * OUT_H + t * 2600 * (1 + hash(i + 3))) % OUT_H); ctx.fillRect(0, y, OUT_W, 3 + hash(i + 9) * 5); }
  ctx.restore(); glitch(t, 0.35 * k);
}

function drawOverlay(t) {
  drawGrains(t); drawMist(t); drawArrows(t); drawTicks(t); drawMarks(t); drawBubbles(t); drawLabels(t); drawTags(t); drawCaptions(t); drawJumps(t);
}

function drawGrains(t) {
  if (!ROOM.stream.visible) return;
  const top = ROOM.stream.position.y + ROOM.stream.scale.y / 2, bot = ROOM.stream.position.y - ROOM.stream.scale.y / 2, x = ROOM.stream.position.x;
  for (let i = 0; i < 40; i++) {
    const u = (hash(i * 1.3) + t * 1.6) % 1, w = V(x + (hash(i * 4.1) - 0.5) * 0.35 * u, lerp(top, bot, u), (hash(i * 6.7) - 0.5) * 0.3);
    const p = toScreen(w); ctx.beginPath(); ctx.arc(p.x, p.y, 5 + hash(i) * 5, 0, 7); ctx.fillStyle = i % 3 ? '#d7b47a' : '#8a5f3a'; ctx.fill();
  }
  const p = toScreen(V(x, bot, 0));
  for (let i = 0; i < 14; i++) { const a = hash(i + Math.floor(t * 12)) * Math.PI, r = 20 + hash(i * 3 + Math.floor(t * 12)) * 60; ctx.beginPath(); ctx.arc(p.x + Math.cos(a) * r, p.y - Math.sin(a) * r * 0.5, 5, 0, 7); ctx.fillStyle = '#d7b47a'; ctx.fill(); }
}
