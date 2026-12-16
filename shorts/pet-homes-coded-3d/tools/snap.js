// node tools/snap.js out_prefix t1 t2 ... | node tools/snap.js out_prefix mids   (mid of every shot)
const open = require('./browser'), fs = require('fs');
(async () => {
  const [pre, ...rest] = process.argv.slice(2);
  const { b, p } = await open(+(process.env.SS || 1.5));
  if (process.env.DEBUG) await p.evaluate(() => FX.debug = true);
  let ts = rest.map(Number);
  if (rest[0] === 'mids') { const I = await p.evaluate(() => INFO); const s = [...I.SHOTS, I.END]; ts = s.slice(0, -1).map((a, i) => +(((a + s[i + 1]) / 2)).toFixed(2)); }
  const out = [];
  for (const t of ts) { const d = await p.evaluate(t => { renderOut(t); return grab(0.85); }, t); const f = `${pre}_${t.toFixed(2)}.jpg`; fs.writeFileSync(f, Buffer.from(d.split(',')[1], 'base64')); out.push(f); }
  console.log(JSON.stringify(out)); await b.close();
})();
