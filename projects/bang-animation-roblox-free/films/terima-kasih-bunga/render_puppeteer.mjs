// Render film frames via headless Chromium (SwiftShader CPU) + Puppeteer pipe transport.
// The sandboxed browser has no network, so all http://render.local/* requests are
// answered from disk and exported frame PNGs (POST /frame?i=N) are captured here.
let puppeteer;
try { puppeteer = (await import('puppeteer-core')).default; }
catch { puppeteer = (await import(process.env.PUPPETEER_CORE_PATH)).default; } // e.g. ~/workspace/render-tools/node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js
import fs from 'node:fs';
import path from 'node:path';

const args = Object.fromEntries(process.argv.slice(2).map(a => {
  const [k, v] = a.replace(/^--/, '').split('='); return [k, v ?? '1'];
}));
const FILM = args.film;
const W = +(args.w || 450), H = +(args.h || 800), STEP = +(args.step || 3);
const [F0, F1] = (args.frames || '1-1804').split('-').map(Number);
const AO = args.ao ?? '0.55', LOOK = args.look || 'cinematic';
const OUT = args.out || path.join(FILM, 'three', 'frames');
fs.mkdirSync(OUT, { recursive: true });
if (!args.keep) for (const f of fs.readdirSync(OUT)) if (/^f_\d+\.png$/.test(f)) fs.rmSync(path.join(OUT, f));

const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.ttf': 'font/ttf', '.wav': 'audio/wav' };
let frames = 0, status = null, done = null;
const t0 = Date.now();
const browser = await puppeteer.launch({
  executablePath: process.env.PUPPETEER_EXECUTABLE_PATH,
  headless: true, pipe: true, timeout: 120000,
  args: ['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--use-angle=swiftshader',
         '--enable-unsafe-swiftshader', `--window-size=${W},${H}`, '--mute-audio', '--hide-scrollbars'],
});
const page = await browser.newPage();
await page.setViewport({ width: W, height: H });
page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.log('CONSOLE', m.type(), m.text()); });
page.on('pageerror', e => console.log('PAGEERROR', e.message));
await page.setRequestInterception(true);
page.on('request', async (req) => {
  const url = new URL(req.url());
  try {
    if (url.pathname === '/frame') {
      const i = url.searchParams.get('i');
      fs.writeFileSync(path.join(OUT, `f_${String(i).padStart(4, '0')}.png`), await req.content());
      frames++;
      if (frames % 50 === 0) console.log(`  ${frames} frames, ${((Date.now() - t0) / 1000).toFixed(0)}s`);
      return req.respond({ status: 200, body: 'ok' });
    }
    if (url.pathname === '/status' || url.pathname === '/done') {
      const body = JSON.parse(req.postData() || '{}');
      if (url.pathname === '/status') { status = body; console.log('status', JSON.stringify(body)); }
      else done = body;
      return req.respond({ status: 200, body: 'ok' });
    }
    const rel = decodeURIComponent(url.pathname).replace(/^\//, '');
    const file = path.join(FILM, rel);
    if (!file.startsWith(FILM) || !fs.existsSync(file) || fs.statSync(file).isDirectory())
      return req.respond({ status: 404, body: 'not found: ' + rel });
    return req.respond({ status: 200, contentType: MIME[path.extname(file)] || 'application/octet-stream',
                         body: fs.readFileSync(file) });
  } catch (e) { console.log('REQERR', req.url(), e.message); try { await req.abort(); } catch {} }
});
const q = `scene=scene.js&export=${F0}-${F1}&w=${W}&h=${H}&ao=${AO}&mb=1&step=${STEP}` + (LOOK === 'flat' ? '&look=flat' : '') + (args.extra ? '&' + args.extra : '');
console.log('goto', q);
await page.goto(`http://render.local/three/index.html?${q}`, { waitUntil: 'load', timeout: 120000 });
const deadline = Date.now() + (+(args.timeout || 3600)) * 1000;
while (!done && Date.now() < deadline) await new Promise(r => setTimeout(r, 2000));
console.log('done', JSON.stringify(done), 'frames', frames, 'elapsed', ((Date.now() - t0) / 1000).toFixed(1) + 's',
            'per-frame', frames ? ((Date.now() - t0) / frames / 1000).toFixed(2) + 's' : '-');
await browser.close();
if (!done || !String(done.result).startsWith('ok')) process.exit(1);
