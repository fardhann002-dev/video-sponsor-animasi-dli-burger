// node type_shoot.js list.json outDir [part parts] [font]   list.json: {"frame":[items]}   THREE=path/to/node_modules/three
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..'), TH = path.resolve(process.env.THREE || ROOT + '/node_modules/three'), mime = { '.html': 'text/html', '.js': 'text/javascript' };
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), b = u.startsWith('/three/') ? TH : ROOT, p = path.normalize(b + (b === TH ? u.slice(6) : u)); if (!p.startsWith(b) || !fs.existsSync(p)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': mime[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); });
(async () => {
  const [list, out, a = 0, n = 1, font = ''] = process.argv.slice(2), J = JSON.parse(fs.readFileSync(list)), K = Object.keys(J).sort().filter((_, i) => i % n == a); fs.mkdirSync(out, { recursive: true }); await new Promise(k => srv.listen(0, '127.0.0.1', k));
  const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await br.newPage({ viewport: { width: 1080, height: 1920 } }); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => { if (m.type() === 'error') console.log(m.text().slice(0, 300)); });
  await p.goto(`http://127.0.0.1:${srv.address().port}/v5/type.html?font=${font}`); await p.waitForFunction(() => window.ready, null, { timeout: 60000 }); if (a == 0) console.log(font, JSON.stringify(await p.evaluate(() => window.widths())));
  const t0 = Date.now(); let m = 0; for (const k of K) { const f = `${out}/${k}.png`; if (fs.existsSync(f)) continue; const I = J[k], fast = I.some(i => i.t < 1.9 || i.q < .6 || Math.abs(i.flip ?? 9) < 1.2); await p.evaluate(([i, n]) => window.draw(i, n), [I, fast ? 5 : 1]); await p.screenshot({ path: f, omitBackground: true }); m++; }
  console.log(`${m} pictures, ${((Date.now() - t0) / Math.max(m, 1) / 1000).toFixed(2)} s each`); await br.close(); srv.close();
})();
