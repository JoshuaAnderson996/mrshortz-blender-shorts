// node export.mjs [facemap.json]  -> glb/<Role>.glb + faces/<Role>/<Face>.png  (uses the three.js kit in ~/roblox-family-shorts)
import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; const puppeteer = createRequire(path.join(process.env.USERPROFILE, 'roblox-family-shorts', 'x.js'))('puppeteer-core');
const here = import.meta.dirname, kitRoot = path.resolve(process.env.USERPROFILE, 'roblox-family-shorts');
const types = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.html': 'text/html' };
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]);
  if (u === '/font.ttf') return r.end(fs.readFileSync('C:/Windows/Fonts/ariblk.ttf'));
  const p = /^\/(export|props)\.html$/.test(u) ? path.join(here, u.slice(1)) : path.join(kitRoot, u);
  if (!fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); }
  r.setHeader('content-type', types[path.extname(p)] || 'application/octet-stream'); r.end(fs.readFileSync(p)); }).listen(0, '127.0.0.1');
await new Promise(r => srv.on('listening', r));
const map = process.argv[2] ? fs.readFileSync(process.argv[2], 'utf8') : '{}';
const b = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, protocolTimeout: 600000 });
const pg = await b.newPage(); pg.on('pageerror', e => console.log('[err]', e.message)); pg.on('console', m => console.log('[page]', m.text().slice(0, 300)));
await pg.exposeFunction('save', (rel, b64) => { const f = path.join(here, rel); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, Buffer.from(b64, 'base64')); });
await pg.evaluateOnNewDocument(m => { window.MAP = JSON.parse(m); }, map); await pg.goto(`http://127.0.0.1:${srv.address().port}/${process.env.PAGE || 'export'}.html`);
await pg.waitForFunction('window.done||window.failed', { timeout: 300000 });
console.log(await pg.evaluate('window.failed||("exported "+window.done)'));
await b.close(); srv.close();
