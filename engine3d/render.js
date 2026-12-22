// Renderiza una escena three.js cuadro por cuadro en Chromium headless y guarda PNGs.
//   node engine3d/render.js <escena.html relativa a la raíz del repo> <dir_salida> [--fps 30] [--dur 10]
//                           [--from 0] [--to N] [--w 1080] [--h 1920] [--only i,j,k] [--ranges a-b,c-d] [--skip-existing] [--warm 2]
// La escena debe exponer: window.sceneReady (Promise) y window.renderFrame(t) -> Promise<dataURL PNG>.
// Opcional: window.frameInfo() -> {charH, charShot, ...} por cuadro; se guarda en <dir_salida>/qa.json para engine3d/qa.py.
const { chromium } = require('playwright');
const http = require('http');
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
const scene = args[0], out = path.resolve(args[1]);
const fps = +opt('fps', 30), dur = +opt('dur', 10), W = +opt('w', 1080), H = +opt('h', 1920);
const n = Math.round(fps * dur);
const from = +opt('from', 0), to = +opt('to', n);
const only = opt('only', null), ranges = opt('ranges', null), skip = args.includes('--skip-existing');
fs.mkdirSync(out, { recursive: true });

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.json': 'application/json',
  '.jpg': 'image/jpeg', '.ttf': 'font/ttf' };
const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});

(async () => {
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const port = server.address().port;
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader',
    '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  page.on('console', m => { if (m.type() === 'error' || m.text().startsWith('[esc]')) console.log('[page]', m.text()); });
  page.on('pageerror', e => console.log('[pageerror]', e.message));
  await page.goto(`http://127.0.0.1:${port}/${scene}?w=${W}&h=${H}&fps=${fps}`);
  await page.waitForFunction(() => window.sceneReady !== undefined, null, { timeout: 120000 });
  await page.evaluate(() => window.sceneReady);
  let list = only ? only.split(',').map(Number) : [...Array(to - from).keys()].map(i => i + from);
  if (ranges) { list = []; for (const r of ranges.split(',')) { const [a, b] = r.split('-').map(Number); for (let i = a; i < b; i++) list.push(i); } }
  if (skip) list = list.filter(i => !fs.existsSync(path.join(out, `${String(i).padStart(4, '0')}.png`)));
  const t0 = Date.now();
  const qaPath = path.join(out, 'qa.json');
  const qa = fs.existsSync(qaPath) ? JSON.parse(fs.readFileSync(qaPath, 'utf8')) : {};
  // REGLA "CERO PANTALLAS NEGRAS": al empezar cada tramo continuo (cada toma) se renderizan WARM cuadros de
  // calentamiento que NO se graban, para que modelos, texturas, sombras, entornos y luces ya estén cargados.
  const WARM = +opt('warm', 2);
  await page.evaluate(() => document.fonts && document.fonts.ready);
  let prev = null;
  for (const i of list) {
    if (prev === null || i !== prev + 1) for (let w = 0; w < WARM; w++) await page.evaluate(t => window.renderFrame(t), i / fps);
    prev = i;
    const url = await page.evaluate(t => window.renderFrame(t), i / fps);
    const info = await page.evaluate(() => (window.frameInfo ? window.frameInfo() : null));
    if (info) qa[i] = info;
    fs.writeFileSync(path.join(out, `${String(i).padStart(4, '0')}.png`), Buffer.from(url.split(',')[1], 'base64'));
    if (i % 15 === 0) console.log(`cuadro ${i}/${list.length}  ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  }
  if (Object.keys(qa).length) fs.writeFileSync(qaPath, JSON.stringify(qa));
  console.log(`listo: ${list.length} cuadros en ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  await browser.close(); server.close();
})().catch(e => { console.error(e); process.exit(1); });
