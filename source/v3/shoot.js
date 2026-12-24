// node shoot.js outDir f0 f1 [step] | node shoot.js outDir list 12,40,77   -- THREE=path/to/node_modules/three
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..'), TH = path.resolve(process.env.THREE || ROOT + '/node_modules/three');
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), base = u.startsWith('/three/') ? TH : ROOT, p = path.normalize(base + (base === TH ? u.slice(6) : u));
  if (!p.startsWith(base) || !fs.existsSync(p)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': mime[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r);
});
(async () => {
  const [out, a, b, s] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const L = a === 'list' ? b.split(',').map(Number) : []; if (a !== 'list') for (let f = +a; f < +b; f += +(s || 1)) L.push(f);
  await new Promise(k => srv.listen(0, '127.0.0.1', k));
  const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await br.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => { if ((m.type() === 'error' || m.type() === 'warning') && !/ReadPixels/.test(m.text())) console.log(m.type(), m.text().slice(0, 300)); });
  await p.goto(`http://127.0.0.1:${srv.address().port}/v3/index.html`); await p.waitForFunction(() => window.sceneReady, null, { timeout: 60000 });
  await p.evaluate(async () => { for (const w of [600, 700, 800, 900]) await document.fonts.load(`${w} 40px Pop`); await document.fonts.ready; });
  const t0 = Date.now(); for (const f of L) { await p.evaluate(f => window.renderFrame(f), f); await p.screenshot({ path: `${out}/${String(f).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 96 }); }
  console.log(`${out}: ${L.length} frames, ${((Date.now() - t0) / L.length / 1000).toFixed(2)} s/frame`); await br.close(); srv.close();
})();
