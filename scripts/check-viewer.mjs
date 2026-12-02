import { chromium } from '../tools/browser-check/node_modules/playwright-core/index.mjs';
import { createServer } from 'node:http';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const site = path.join(root, 'validation/photo-smoke/dist');
const evidence = path.join(root, 'reports/browser');
await mkdir(evidence, { recursive: true });
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.glb': 'model/gltf-binary' };
const server = createServer(async (req, res) => {
  const file = path.resolve(site, '.' + (req.url === '/' ? '/index.html' : new URL(req.url, 'http://localhost').pathname));
  if (!file.startsWith(site + path.sep)) { res.writeHead(403); res.end(); return; }
  try { const bytes = await readFile(file); res.setHeader('Content-Type', mime[path.extname(file)] || 'application/octet-stream'); res.end(bytes); }
  catch { res.writeHead(404); res.end('Not found'); }
});
await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
const url = `http://127.0.0.1:${server.address().port}`;
let browser;
const results = { url, physicalMobileTest: false, fixtureOnly: true, checks: [], errors: [] };
try {
  browser = await chromium.launch({ executablePath: process.env.CHROME_BIN || '/usr/bin/google-chrome', headless: true, args: ['--no-sandbox'] });
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
  page.on('pageerror', e => results.errors.push(String(e)));
  await page.goto(url);
  const ready = () => page.waitForFunction(() => window.interiorStudy?.status === 'ready', { timeout: 60000 });
  await ready();
  results.initial = await page.evaluate(() => ({ status: interiorStudy.status, meshes: interiorStudy.inventory.length, camera: interiorStudy.camera, stats: interiorStudy.stats }));
  assert.ok(results.initial.meshes > 10);
  results.webgl = await page.evaluate(() => {
    const gl = document.querySelector('canvas').getContext('webgl2');
    const debug = gl.getExtension('WEBGL_debug_renderer_info');
    return { version: gl.getParameter(gl.VERSION), renderer: debug ? gl.getParameter(debug.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER) };
  });
  await page.screenshot({ path: path.join(evidence, 'desktop.png') });
  await page.locator('#mode-source').click();
  assert.equal(await page.evaluate(() => interiorStudy.mode), 'source');
  await page.locator('#mode-3d').click();
  await page.locator('#wireframe').click();
  assert.equal(await page.evaluate(() => interiorStudy.wireframe), true);
  await page.locator('#wireframe').click();
  const canvas = page.locator('#canvas-host canvas');
  const bounds = await canvas.boundingBox();
  const before = await page.evaluate(() => interiorStudy.camera);
  await page.mouse.move(bounds.x + bounds.width/2, bounds.y + bounds.height/2);
  await page.mouse.down();
  await page.mouse.move(bounds.x + bounds.width/2 + 80, bounds.y + bounds.height/2 + 20, { steps: 8 });
  await page.mouse.up();
  await page.waitForFunction(old => JSON.stringify(interiorStudy.camera.position) !== JSON.stringify(old), before.position);
  const beforeZoom = await page.evaluate(() => interiorStudy.camera.position);
  await page.mouse.wheel(0, -200);
  await page.waitForFunction(old => JSON.stringify(interiorStudy.camera.position) !== JSON.stringify(old), beforeZoom);
  await page.locator('#reset').click();
  assert.equal(await page.evaluate(() => interiorStudy.camera.view), 'source');
  for (const view of ['desk', 'reverse']) {
    await page.locator(`[data-view="${view}"]`).click();
    assert.equal(await page.evaluate(() => interiorStudy.camera.view), view);
  }
  await page.locator('#reset').click();
  const finish = page.locator('#finish-swatches button');
  if (await finish.count() > 1) {
    await finish.nth(1).click();
    assert.equal(await page.evaluate(() => interiorStudy.finish), 'ochre');
    await page.locator('#reset').click();
  }
  results.checks.push('actual mesh load', 'source/3D', 'wireframe', 'mouse orbit', 'wheel zoom', 'reset', 'view presets', 'material variant');
  results.downloads = [];
  for (const id of ['download-glb', 'download-blend']) {
    const href = await page.locator('#' + id).getAttribute('href');
    const response = await page.request.get(url + href);
    assert.equal(response.status(), 200);
    const downloaded = await response.body();
    const local = await readFile(path.join(site, href));
    assert.deepEqual(downloaded, local);
    results.downloads.push({ href, bytes: local.length, sha256: createHash('sha256').update(local).digest('hex') });
  }
  await page.setViewportSize({ width: 390, height: 844 });
  await page.screenshot({ path: path.join(evidence, 'mobile.png') });
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
  assert.equal(await page.evaluate(() => interiorStudy.status), 'ready');
  results.checks.push('download bytes', 'narrow viewport without horizontal overflow');
  await page.route('**/assets/interior/manifest.json', route => route.fulfill({ status: 503, body: 'Intentional test failure' }), { times: 1 });
  await page.reload();
  await page.waitForFunction(() => interiorStudy.status === 'error');
  await page.locator('#retry-load').click();
  await ready();
  results.checks.push('failed manifest load and successful retry');
  assert.deepEqual(results.errors, []);
  results.passed = true;
} catch (e) {
  results.passed = false;
  results.failure = String(e.stack || e);
  process.exitCode = 1;
} finally {
  await browser?.close();
  server.close();
  await writeFile(path.join(evidence, 'checks.json'), JSON.stringify(results, null, 2));
  console.log(JSON.stringify(results, null, 2));
}
