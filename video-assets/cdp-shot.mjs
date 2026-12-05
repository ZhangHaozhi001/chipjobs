// Minimal CDP driver: load page, wait until live data renders, screenshot full page.
import { spawn } from 'node:child_process';
import { writeFileSync } from 'node:fs';

const HS = process.env.HOME + '/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell';
const URL = 'http://127.0.0.1:8078/tapekit-site/?escrow=0x1104969465cfEe9d874aCd997D4a4B3E78986dab';
const OUT = process.argv[2] || 'site-live.png';
const WAIT_TEXT = process.argv[3] || 'Lingxi';

const chrome = spawn(HS, ['--no-sandbox', '--disable-gpu', '--hide-scrollbars',
  '--remote-debugging-port=9223', '--window-size=1600,1200', 'about:blank'],
  { stdio: 'ignore' });

const sleep = (ms) => new Promise(r => setTimeout(r, ms));

async function getWsUrl() {
  for (let i = 0; i < 30; i++) {
    try {
      const r = await fetch('http://127.0.0.1:9223/json/version');
      const j = await r.json();
      if (j.webSocketDebuggerUrl) return j.webSocketDebuggerUrl;
    } catch {}
    await sleep(1000);
  }
  throw new Error('no CDP endpoint');
}

let id = 0;
const pending = new Map();
let ws;
function send(method, params = {}) {
  return new Promise((resolve, reject) => {
    const mid = ++id;
    pending.set(mid, { resolve, reject });
    ws.send(JSON.stringify({ id: mid, method, params }));
  });
}

try {
  const wsUrl = await getWsUrl();
  ws = new WebSocket(wsUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  ws.onmessage = (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) {
      const p = pending.get(m.id); pending.delete(m.id);
      if (m.error) p.reject(new Error(JSON.stringify(m.error))); else p.resolve(m.result);
    }
  };
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
  // session-scoped send
  const ssend = (method, params = {}) => new Promise((resolve, reject) => {
    const mid = ++id;
    pending.set(mid, { resolve, reject });
    ws.send(JSON.stringify({ id: mid, sessionId, method, params }));
  });
  await ssend('Page.enable');
  await ssend('Runtime.enable');
  await ssend('Emulation.setDeviceMetricsOverride', { width: 1600, height: 1200, deviceScaleFactor: 1, mobile: false });
  await ssend('Page.navigate', { url: URL });
  // poll DOM text
  let found = false;
  for (let i = 0; i < 170; i++) {
    await sleep(5000);
    const r = await ssend('Runtime.evaluate', { expression: 'document.body ? document.body.innerText.length : 0', returnByValue: true });
    const r2 = await ssend('Runtime.evaluate', { expression: `document.body && document.body.innerText.includes('${WAIT_TEXT}')`, returnByValue: true });
    console.log(`poll ${i}: textLen=${r.result.value} hasWaitText=${r2.result.value}`);
    if (r2.result.value) { found = true; break; }
  }
  console.log('found:', found);
  const metrics = await ssend('Page.getLayoutMetrics');
  const h = Math.min(Math.ceil(metrics.cssContentSize.height), 4200);
  const shot = await ssend('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip: { x: 0, y: 0, width: 1600, height: h, scale: 1 } });
  writeFileSync(OUT, Buffer.from(shot.data, 'base64'));
  console.log('saved', OUT, 'height', h);
} finally {
  try { ws && ws.close(); } catch {}
  chrome.kill('SIGKILL');
}
