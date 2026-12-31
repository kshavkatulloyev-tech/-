// node shot.js <outdir> <w> <h> <dpr> t1 t2 ...   (or: from:to:fps for a range) - needs $THREE_DIR = folder holding three.module.js
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const [out, w, h, dpr, ...ts] = process.argv.slice(2);
(async () => {
  const srv = http.createServer((q, r) => { const f = path.join(__dirname, q.url.split(/[?#]/)[0].slice(1) || 'index.html'); r.setHeader('content-type', /json$/.test(f) ? 'application/json' : /js$/.test(f) ? 'text/javascript' : 'text/html; charset=utf-8'); fs.createReadStream(f).on('error', () => { r.statusCode = 404; r.end(); }).pipe(r); }).listen(0);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: +dpr });
  p.on('console', m => ['error', 'warning'].includes(m.type()) && console.log(m.text().slice(0, 900))); p.on('pageerror', e => console.log('ERR', e.message));
  await p.route('https://cdn.jsdelivr.net/npm/three@0.180.0/build/*', r => r.fulfill({ path: path.join(process.env.THREE_DIR, path.basename(r.request().url())), contentType: 'text/javascript' }));
  await p.goto(`http://localhost:${srv.address().port}/index.html${process.env.UI ? '' : '#' + (process.env.MODE || 'render')}`); await p.waitForFunction('window.READY', null, { timeout: 60000 }); await p.evaluate('document.fonts.ready');
  fs.mkdirSync(out, { recursive: true });
  if (process.env.UI) { await p.waitForTimeout(3000); await p.screenshot({ path: out + '/ui.png' }); }
  else for (const t of ts.flatMap(t => { if (!t.includes(':')) return [[+t, 't' + t]]; const [a, z, f] = t.split(':').map(Number); return Array.from({ length: z - a }, (_, i) => [(a + i) / f, String(a + i).padStart(5, '0')]); })) {
    await p.evaluate(t => frameAt(t), t[0]); await p.screenshot({ path: `${out}/${t[1]}.jpg`, type: 'jpeg', quality: 95 }); }
  await b.close(); srv.close();
})();
