import { chromium } from '../tools/browser-check/node_modules/playwright-core/index.mjs';
import { createServer } from 'node:http';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import path from 'node:path';
import assert from 'node:assert/strict';

const root = path.resolve('3d-reconstructions/project-001');
const site = path.join(root, 'dist');
const evidence = path.join(root, 'analysis/webgl-unavailable');
await mkdir(evidence, { recursive: true });
const mime = {'.html':'text/html','.js':'text/javascript','.css':'text/css','.jpg':'image/jpeg','.json':'application/json'};
const server = createServer(async(req,res)=>{
  const name = new URL(req.url, 'http://localhost').pathname;
  const file = path.resolve(site, '.'+(name==='/'?'/index.html':name));
  if(!file.startsWith(site+path.sep)){res.writeHead(403);res.end();return;}
  try{const bytes=await readFile(file);res.setHeader('Content-Type',mime[path.extname(file)]||'application/octet-stream');res.end(bytes);}
  catch{res.writeHead(404);res.end();}
});
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
const url=`http://127.0.0.1:${server.address().port}`;
const browser=await chromium.launch({executablePath:process.env.CHROME_BIN || '/usr/bin/google-chrome',headless:true,args:['--no-sandbox']});
const result={simulatedMissingWebGL:true,embeddedBrowserTested:false,checks:[],errors:[]};
try{
  const page=await browser.newPage({viewport:{width:650,height:950}});
  page.on('pageerror',e=>result.errors.push(String(e)));
  await page.addInitScript(()=>{
    const getContext=HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext=function(kind,...args){
      return /webgl/i.test(kind)?null:getContext.call(this,kind,...args);
    };
    window.restoreWebGL=()=>{HTMLCanvasElement.prototype.getContext=getContext;};
  });
  await page.goto(url);
  await page.waitForFunction(()=>window.interiorStudy?.status==='error');
  assert.match(await page.locator('#message-title').textContent(),/3D indisponible/);
  assert.match(await page.locator('#message-detail').textContent(),/fenêtre indépendante de Chrome ou Firefox/);
  assert.ok(!(await page.locator('#load-status').textContent()).includes('connexion'));
  await page.waitForFunction(()=>{const img=document.querySelector('#source-thumbnail');return img.complete&&img.naturalWidth===1205;});
  for(const id of ['download-glb','download-blend']){
    assert.equal(await page.locator('#'+id).getAttribute('aria-disabled'),'false');
    const href=await page.locator('#'+id).getAttribute('href');
    const response=await page.request.get(url+href);
    assert.equal(response.status(),200);
    assert.deepEqual(await response.body(),await readFile(path.join(site,href)));
  }
  assert.equal(await page.locator('#wireframe').isDisabled(),true);
  assert.equal(await page.locator('#retry-load').isEnabled(),true);
  result.checks.push('specific French browser guidance','no misleading connection diagnosis','reference decoded despite renderer failure','both downloads available with exact bytes','3D controls remain disabled','retry available');
  await page.screenshot({path:path.join(evidence,'blocked-webgl.png'),fullPage:true});
  await page.evaluate(()=>window.restoreWebGL());
  await page.locator('#retry-load').click();
  await page.waitForFunction(()=>interiorStudy.status==='ready',null,{timeout:90000});
  await page.locator('#wireframe').click();
  assert.equal(await page.evaluate(()=>interiorStudy.wireframe),true);
  await page.locator('#reset').click();
  assert.equal(await page.evaluate(()=>interiorStudy.inventory.length),518);
  result.checks.push('renderer retry restores actual 518-mesh scene','wireframe and reset work after startup failure');
  await page.screenshot({path:path.join(evidence,'recovered.png')});
  assert.deepEqual(result.errors,[]);
  result.passed=true;
}catch(error){result.passed=false;result.failure=String(error.stack);process.exitCode=1;}
finally{await browser.close();server.close();await writeFile(path.join(evidence,'checks.json'),JSON.stringify(result,null,2));console.log(JSON.stringify(result));}
