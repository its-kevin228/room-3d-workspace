import { chromium } from '../tools/browser-check/node_modules/playwright-core/index.mjs';
import { createServer } from 'node:http';
import { readFile,writeFile } from 'node:fs/promises';
import path from 'node:path';
const project=path.resolve('3d-reconstructions/project-001');
const evidence=path.join(project,'.img2/artifacts/interior/production/calibration-r01');
const site=path.join(evidence,'calibration-viewer/dist');
const types={'.js':'text/javascript','.html':'text/html','.css':'text/css','.json':'application/json','.png':'image/png','.glb':'model/gltf-binary'};
const server=createServer(async(req,res)=>{try{const file=path.join(site,req.url==='/'?'index.html':req.url);res.setHeader('Content-Type',types[path.extname(file)]??'application/octet-stream');res.end(await readFile(file));}catch{res.writeHead(404);res.end();}});
await new Promise(r=>server.listen(0,'127.0.0.1',r));
const browser=await chromium.launch({executablePath:process.env.CHROME_BIN || '/usr/bin/google-chrome',headless:true,args:['--no-sandbox']});
try{
 const page=await browser.newPage({viewport:{width:1200,height:900},deviceScaleFactor:1});
 await page.goto(`http://127.0.0.1:${server.address().port}`);
 await page.waitForFunction(()=>window.interiorStudy?.status==='ready');
 await page.addStyleTag({content:'#viewport { position:fixed!important; left:0!important; top:0!important; width:256px!important; height:192px!important; min-height:0!important; border:0!important; aspect-ratio:4/3!important; z-index:100; }'});
 await page.waitForFunction(()=>{const c=document.querySelector('canvas');return c.width===256&&c.height===192;});
 await page.screenshot({path:path.join(evidence,'calibration-browser.png'),clip:{x:0,y:0,width:256,height:192}});
 const result=await page.evaluate(()=>({status:interiorStudy.status,camera:interiorStudy.camera,canvas:[document.querySelector('canvas').width,document.querySelector('canvas').height],devicePixelRatio,lighting:interiorStudy.lighting}));
 await writeFile(path.join(evidence,'calibration-browser.json'),JSON.stringify(result,null,2));
 console.log(JSON.stringify(result));
}finally{await browser.close();server.close();}
