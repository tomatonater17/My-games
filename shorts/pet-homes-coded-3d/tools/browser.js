const puppeteer = require('puppeteer-core');
module.exports = async function open(ss = 2) {
  const env = { ...process.env, VK_ICD_FILENAMES: '/opt/lavapipe/lvp_icd.json', LP_PERF: 'no_rast_linear', LP_NUM_THREADS: '2' }; delete env.VK_DRIVER_FILES;
  const b = await puppeteer.launch({ executablePath: '/opt/pw-browsers/chromium', headless: true, env, protocolTimeout: 600000,
    args: ['--no-sandbox', '--allow-file-access-from-files', '--use-angle=vulkan', '--ignore-gpu-blocklist', '--disable-gpu-compositing', '--disable-gpu-watchdog'] });
  const p = await b.newPage(); const errs = [];
  p.on('pageerror', e => { errs.push(e.message); console.log('PAGE ERROR', e.stack || e.message); });
  p.on('console', m => { if (m.type() === 'error') console.log('CONSOLE', m.text()); });
  await p.goto('file://' + process.cwd() + '/index.html?ss=' + ss); await p.evaluate(() => window.ready);
  return { b, p, errs };
};
