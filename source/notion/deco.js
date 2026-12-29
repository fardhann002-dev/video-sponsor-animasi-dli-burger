// node deco.js outDir : renders the headers and the frog strip as transparent PNG
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const srv = http.createServer((q, r) => { const p = path.join(__dirname, path.normalize(decodeURIComponent(q.url.split('?')[0]))); if (!p.startsWith(__dirname) || !fs.existsSync(p)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': p.endsWith('.html') ? 'text/html' : 'font/woff2' }); fs.createReadStream(p).pipe(r); });
(async () => {
  const out = process.argv[2]; fs.mkdirSync(out, { recursive: true }); await new Promise(k => srv.listen(0, '127.0.0.1', k)); const br = await chromium.launch(), p = await br.newPage({ viewport: { width: 1500, height: 300 } });
  for (const [n, q] of [['judul_jadwal', 't=Jadwal Posting'], ['judul_kategori', 't=Kategori'], ['judul_mingguan', 't=Minggu Ini'], ['ikon_kodok', 'icon=1'], ['strip_kolam', '']]) { await p.goto(`http://127.0.0.1:${srv.address().port}/deco.html?${q}`); await p.waitForFunction(() => window.ready); await (await p.$('#x')).screenshot({ path: `${out}/${n}.png`, omitBackground: true }); }
  // frames of the moving strip, made into a GIF by gif.py
  fs.mkdirSync(`${out}/f`, { recursive: true }); for (let k = 0; k < 14; k++) { await p.evaluate(k => window.pose(k / 14), k); await (await p.$('#x')).screenshot({ path: `${out}/f/${String(k).padStart(2, '0')}.png`, omitBackground: true }); }
  await br.close(); srv.close();
})();
