// main.js: renderOut(t) draws second t. Pure function of t.
window.renderOut = function (t) {
  world(t); drawPuffs(worldT(t)); const k = camera_(t);
  renderScene(); drawOverlay(t);
  if (FX.debug) { ctx.fillStyle = '#ff0'; ctx.fillRect(0, 0, 220, 70); ctx.fillStyle = '#000'; ctx.font = '700 44px sans-serif'; ctx.textAlign = 'left'; ctx.fillText(t.toFixed(1) + ' #' + k, 12, 50); }
  if (t >= CUE.rewind && t < RW_END) rewindLines(t, 1 - prog(t, RW_END - 0.15, RW_END));
};
window.grab = q => outCanvas.toDataURL('image/jpeg', q || 0.92);
window.ready = (async () => { await document.fonts.load('800 74px Poppins'); await document.fonts.load('900 96px Poppins'); return true; })();
window.INFO = { END, SHOTS: SHOTS.map(s => s[0]), CUE };

// sound cues for make_audio.py
window.SFX = (() => {
  const L = [];
  FX.puffs.forEach(p => L.push([p.t, p.n >= 30 ? 'bigpuff' : 'pop']));
  FX.tags.forEach(T => { for (let i = 0; i < T.text.length; i++) if (T.text[i] !== ' ') L.push([T.t0 + i * 0.055, 'tick']); });
  FX.ticks.forEach(T => L.push([T.t0, T.cross ? 'buzz' : 'ding']));
  FX.bubbles.forEach(B => L.push([B.t0, 'bubble']));
  FX.labels.forEach(B => L.push([B.t0, 'pop2']));
  FX.jumps.forEach(J => L.push([J.t0, J.icon ? 'rewind' : 'glitch']));
  SHOTS.forEach((s, i) => { if (i) L.push([s[0], 'whoosh']); });
  L.push([CUE.lid, 'thump'], [CUE.glass, 'clink'], [CUE.stop, 'scratch'], [CUE.mist, 'spray'], [CUE.mist + 0.6, 'spray'], [POUR0, 'pour'], [CUE.scoop, 'scoop'], [CUE.scraping, 'scrape'], [CUE.eats, 'nibble'], [CUE.climb + 0.2, 'skitter'], [CUE.moves, 'skitter'], [CUE.explore, 'skitter']);
  return { list: L.sort((a, b) => a[0] - b[0]), pourEnd: POUR1, end: END };
})();
