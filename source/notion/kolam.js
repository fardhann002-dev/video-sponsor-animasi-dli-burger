// node kolam.js outDir : banner frames, moving headers and icon frames, plus the one-file pond widget for a Notion HTML block
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), url = require('url'), D = __dirname, out = process.argv[2];
const deco = fs.readFileSync(D + '/deco.html', 'utf8'), pad = n => String(n).padStart(2, '0');
// the frog, fish, lotus and lily pad drawings live in deco.html; each becomes a symbol so it can be scaled anywhere
const defs = '<svg width="0" height="0" style="position:absolute"><defs>' + deco.match(/<defs>([\s\S]*?)<\/defs>/)[1].replace(/<g id="(\w+)">/g, (m, i) => `<g id="${i}_">`).replace(/href="#(\w+)"/g, 'href="#$1_"') + ['pad', 'frog', 'hat', 'fish', 'lotus'].map(i => `<symbol id="${i}" viewBox="0 0 100 100" overflow="visible"><use href="#${i}_"/></symbol>`).join('') + '</defs></svg>';
const font = `@font-face{font-family:MQ;src:url(data:font/woff2;base64,${fs.readFileSync(D + '/font/mystery-quest.woff2').toString('base64')})}`;
(async () => {
  fs.mkdirSync(out, { recursive: true }); const w = `${out}/kolam_kodok_obara.html`; fs.writeFileSync(w, fs.readFileSync(D + '/kolam.html', 'utf8').replace('/*FONT*/', () => font).replace('<!--DEFS-->', () => defs));
  const br = await chromium.launch(), p = await br.newPage({ viewport: { width: 1500, height: 500 } }); p.on('pageerror', e => console.log('ERR', e.message)); const only = process.argv[3];
  if (!only || only === 'banner') { await p.goto(url.pathToFileURL(w) + '?render=1'); await p.waitForFunction(() => window.ready); fs.mkdirSync(`${out}/banner`, { recursive: true }); const N = 46; for (let k = 0; k < N; k++) { await p.evaluate(v => pose(v), k / N); await p.screenshot({ path: `${out}/banner/${pad(k)}.png` }); } }
  if (!only || only === 'judul') for (const [n, q, N] of [['judul_kalender', 't=Kalender Konten&i=frog&j=lotus', 16], ['judul_jadwal', 't=Jadwal Posting', 16], ['judul_kategori', 't=Kategori&i=lotus&j=frog', 16], ['judul_musik', 't=Musik Santai&i=frog&j=fish', 16], ['ikon_kodok', 'icon=1', 14]]) {
    await p.goto(url.pathToFileURL(D + '/deco.html') + '?' + q); await p.waitForFunction(() => window.ready); fs.mkdirSync(`${out}/${n}`, { recursive: true }); const x = await p.$('#x'); for (let k = 0; k < N; k++) { await p.evaluate(v => pose(v), k / N); await x.screenshot({ path: `${out}/${n}/${pad(k)}.png`, omitBackground: true }); } }
  await br.close();
})();
