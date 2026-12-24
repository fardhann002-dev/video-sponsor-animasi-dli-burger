// node ov.js page.html outDir f0 f1 [step]: transparent overlay frames; identical frames are hard-linked.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => {
  const [html, out, f0, f1, step] = [process.argv[2], process.argv[3], +process.argv[4], +process.argv[5], +(process.argv[6] || 1)];
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('file://' + path.resolve(html));
  const n = await p.evaluate(() => window.ready);
  let last = null, lastFile = null, shots = 0;
  for (let f = f0; f < f1; f += step) {
    const sig = await p.evaluate(t => window.render(t), f / 30), file = `${out}/${String(f).padStart(5, '0')}.png`;
    if (fs.existsSync(file)) fs.unlinkSync(file);
    if (sig === last) fs.linkSync(lastFile, file);
    else { await p.screenshot({ path: file, omitBackground: true }); last = sig; lastFile = file; shots++; }
  }
  console.log(out, f0, f1, 'fonts', n, 'shots', shots); await b.close();
})();
