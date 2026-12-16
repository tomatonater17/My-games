// node render.js : renders out/chunk_XXX.mp4 (4 s each, resumable), then joins and adds the sound.
const open = require('./tools/browser'), fs = require('fs'), { spawn, execSync } = require('child_process');
const FPS = 30, CH = 120;
(async () => {
  const { b, p } = await open(2);
  const END = await p.evaluate(() => INFO.END); const N = Math.round(END * FPS);
  const chunks = Math.ceil(N / CH);
  for (let c = 0; c < chunks; c++) {
    const fn = `out/chunk_${String(c).padStart(3, '0')}.mp4`; if (fs.existsSync(fn)) continue;
    const tmp = fn.replace('.mp4', '.part.mp4');
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', String(FPS), tmp]);
    const t0 = Date.now();
    for (let f = c * CH; f < Math.min(N, (c + 1) * CH); f++) {
      const d = await p.evaluate(t => { renderOut(t); return grab(0.93); }, f / FPS);
      if (!ff.stdin.write(Buffer.from(d.split(',')[1], 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r)); fs.renameSync(tmp, fn);
    console.log(`chunk ${c + 1}/${chunks} ${((Date.now() - t0) / CH).toFixed(0)} ms/frame`);
  }
  await b.close();
  const list = fs.readdirSync('out').filter(f => /^chunk_\d+\.mp4$/.test(f)).sort().map(f => `file '${f}'`).join('\n');
  fs.writeFileSync('out/list.txt', list);
  execSync(`ffmpeg -y -loglevel error -f concat -safe 0 -i out/list.txt -c copy out/video.mp4`);
  execSync(`ffmpeg -y -loglevel error -i out/video.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "out/final.mp4"`);
  console.log('done');
})();
