import { chromium } from '../tools/browser-check/node_modules/playwright-core/index.mjs';
import { createServer } from 'node:http';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const site = path.join(root, '3d-reconstructions/project-002/dist');
const externalUrl = process.env.CONCERT_BASE_URL?.replace(/\/$/, '');
const evidence = process.env.CONCERT_EVIDENCE_DIR || process.env.KITCHEN_EVIDENCE_DIR || path.join(root, `3d-reconstructions/project-002/analysis/${externalUrl ? 'docker-browser' : 'browser'}`);
await mkdir(evidence, { recursive: true });
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.glb': 'model/gltf-binary', '.exr': 'image/x-exr' };
const server = createServer(async (req, res) => {
  const file = path.resolve(site, '.' + (req.url === '/' ? '/index.html' : new URL(req.url, 'http://localhost').pathname));
  if (!file.startsWith(site + path.sep)) { res.writeHead(403); res.end(); return; }
  try { const bytes = await readFile(file); res.setHeader('Content-Type', mime[path.extname(file)] || 'application/octet-stream'); res.end(bytes); }
  catch { res.writeHead(404); res.end('Not found'); }
});
if (!externalUrl) await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
const url = externalUrl || `http://127.0.0.1:${server.address().port}`;
let browser;
const results = { url, physicalMobileTest: false, fixtureOnly: false, checks: [], errors: [] };
try {
  browser = await chromium.launch({ executablePath: process.env.CHROME_BIN || '/usr/bin/google-chrome', headless: true, args: ['--no-sandbox'] });
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
  page.on('pageerror', e => results.errors.push(String(e)));
  await page.goto(url);
  const ready = () => page.waitForFunction(() => window.interiorStudy?.status === 'ready', null, { timeout: 90000 });
  await ready();
  results.initial = await page.evaluate(() => ({ status: interiorStudy.status, meshes: interiorStudy.inventory.length, camera: interiorStudy.camera, stats: interiorStudy.stats }));
  assert.ok(results.initial.meshes > 480);
  assert.equal(await page.evaluate(()=>new Set(interiorStudy.inventory.filter(entry=>entry.component === 'seating').map(entry=>entry.seatId)).size),480);
  results.initialRequests = await page.evaluate(() => performance.getEntriesByType('resource').map(entry => ({ url: new URL(entry.name).pathname, transferSize: entry.transferSize, decodedBodySize: entry.decodedBodySize, durationMs: entry.duration })));
  assert.ok(!results.initialRequests.some(entry => /room-master\.blend|room-portable\.glb/.test(entry.url)));
  results.checks.push('optional downloads absent from initial requests');
  results.webgl = await page.evaluate(() => {
    const gl = document.querySelector('canvas').getContext('webgl2');
    const debug = gl.getExtension('WEBGL_debug_renderer_info');
    return { version: gl.getParameter(gl.VERSION), renderer: debug ? gl.getParameter(debug.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER) };
  });
  await page.screenshot({ path: path.join(evidence, 'desktop.png') });
  await page.locator('#mode-source').click();
  assert.equal(await page.evaluate(() => interiorStudy.mode), 'source');
  assert.equal(await page.locator('#wireframe').isDisabled(), true);
  assert.equal(await page.locator('#canvas-host').isVisible(), false);
  assert.equal(await page.locator('#source-panel img').evaluate(image => image.complete && image.naturalWidth === 739), true);
  results.checks.push('source image decoded and 3D input disabled in comparison mode');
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
  const beforePan = await page.evaluate(() => interiorStudy.camera.target);
  await page.mouse.move(bounds.x + bounds.width/2, bounds.y + bounds.height/2);
  await page.mouse.down({button:'right'});
  await page.mouse.move(bounds.x + bounds.width/2 + 35, bounds.y + bounds.height/2 + 15,{steps:6});
  await page.mouse.up({button:'right'});
  await page.waitForFunction(old => JSON.stringify(interiorStudy.camera.target) !== JSON.stringify(old),beforePan);
  await canvas.focus();
  const beforeKey = await page.evaluate(() => interiorStudy.camera.position);
  await page.keyboard.press('ArrowLeft');
  await page.waitForFunction(old => JSON.stringify(interiorStudy.camera.position) !== JSON.stringify(old),beforeKey);
  await page.keyboard.press('Home');
  results.checks.push('right-drag pan','keyboard rotation and Home');
  await page.locator('#reset').click();
  assert.equal(await page.evaluate(() => interiorStudy.camera.view), 'source');
  for (const view of ['stage', 'audience', 'layout', 'chairs']) {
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
  results.checks.push('actual mesh load', 'source/3D', 'wireframe', 'mouse orbit', 'wheel zoom', 'reset', 'view presets', 'no finish variants requested');
  results.downloads = [];
  for (const id of ['download-glb', 'download-blend']) {
    const href = await page.locator('#' + id).getAttribute('href');
    const response = await page.request.get(url + href);
    assert.equal(response.status(), 200);
    const downloaded = await response.body();
    const local = await readFile(path.join(root, '3d-reconstructions/project-002/public', href));
    assert.deepEqual(downloaded, local);
    const downloadEvent = page.waitForEvent('download');
    await page.locator('#'+id).click();
    const download = await downloadEvent;
    assert.equal(await download.failure(),null);
    results.downloads.push({ suggestedFilename:download.suggestedFilename(), href, bytes: local.length, sha256: createHash('sha256').update(local).digest('hex') });
  }
  await page.setViewportSize({ width: 390, height: 844 });
  await page.evaluate(()=>window.scrollTo(0,0));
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
  await page.evaluate(()=>{const gl=document.querySelector('canvas').getContext('webgl2');gl.getExtension('WEBGL_lose_context').loseContext();});
  await page.waitForFunction(()=>interiorStudy.status==='error');
  await page.locator('#retry-load').click();
  await ready();
  await page.locator('#wireframe').click();
  assert.equal(await page.evaluate(()=>interiorStudy.wireframe),true);
  await page.locator('#reset').click();
  results.checks.push('actual WebGL context loss, rebuild and resumed interaction');
  await page.evaluate(()=>window.scrollTo(0,0));
  await page.locator('#canvas-host canvas').scrollIntoViewIfNeeded();
  await page.screenshot({ path:path.join(evidence,'mobile-viewer.png') });
  const frameBeforeResize = await page.evaluate(()=>interiorStudy.frames);
  await page.setViewportSize({width:1440,height:1000});
  await page.evaluate(()=>window.scrollTo(0,0));
  // ResizeObserver and a software-rendered frame may finish after setViewportSize.
  // Wait for that actual redraw, then flush layout frames before testing inactivity.
  await page.waitForFunction(previous => interiorStudy.frames > previous, frameBeforeResize, {timeout:30000});
  await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
  const frame1=await page.evaluate(()=>interiorStudy.frames);
  await new Promise(r=>setTimeout(r,2000));
  const frame2=await page.evaluate(()=>interiorStudy.frames);
  results.staticRenderFrames = {beforeResize:frameBeforeResize, afterResize:frame1, afterTwoSeconds:frame2};
  assert.equal(frame1,frame2);
  results.checks.push('on-demand rendering sleeps when static');
  await page.locator('#canvas-host canvas').screenshot({path:path.join(evidence,'viewer-source.png')});
  await page.screenshot({path:path.join(evidence,'desktop-final.png')});
  assert.deepEqual(results.errors, []);
  results.passed = true;
} catch (e) {
  results.passed = false;
  results.failure = String(e.stack || e);
  process.exitCode = 1;
} finally {
  await browser?.close();
  if (server.listening) server.close();
  await writeFile(path.join(evidence, 'checks.json'), JSON.stringify(results, null, 2));
  console.log(JSON.stringify(results, null, 2));
}
