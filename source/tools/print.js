// usage: node print.js <siteDir> <page.html> <outBase> <dsf>
const {chromium} = require('playwright'); const http = require('http'); const fs = require('fs'); const path = require('path');
const [site, file, outBase, dsf] = process.argv.slice(2);
const types = {'.html':'text/html','.css':'text/css','.js':'application/javascript','.png':'image/png','.jpg':'image/jpeg','.woff2':'font/woff2','.svg':'image/svg+xml'};
const srv = http.createServer((req, res) => {
  const p = path.join(site, decodeURIComponent(req.url.split('?')[0]));
  fs.readFile(p, (e, d) => { if (e) { res.writeHead(404); res.end(); return; } res.writeHead(200, {'Content-Type': types[path.extname(p)] || 'application/octet-stream'}); res.end(d); });
});
(async () => {
  await new Promise(r => srv.listen(0, r)); const port = srv.address().port;
  const b = await chromium.launch({args: ['--force-color-profile=srgb']});
  const ctx = await b.newContext({viewport: {width: 1200, height: 1200}, deviceScaleFactor: +dsf});
  const p = await ctx.newPage();
  p.on('console', m => { if (m.type() === 'error') console.log('console:', m.text()); });
  p.on('pageerror', e => console.log('pageerror:', e.message));
  await p.goto(`http://127.0.0.1:${port}/${file}`); await p.evaluate(() => window.ready);
  const pages = await p.$$('.page');
  for (let i = 0; i < pages.length; i++) { const o = `${outBase}_${i + 1}.png`; await pages[i].screenshot({path: o}); console.log('wrote', o); }
  await b.close(); srv.close();
})();
