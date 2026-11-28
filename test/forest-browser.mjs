// Requires npm install --no-save playwright-core; no runtime dependency.
import assert from 'node:assert/strict';
import {chromium} from 'playwright-core';
const base=process.env.TEST_ATLAS_URL??'http://127.0.0.1:5016';
const browser=await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH??'/usr/bin/chromium',
  headless:true,args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']
});
for(const width of [390,1280]){
  const page=await browser.newPage({viewport:{width,height:800}});
  const requests=[];
  const warnings=[];
  page.on('request',req=>{if(req.url().includes('sakura-forest'))requests.push(new URL(req.url()).pathname)});
  page.on('console',msg=>{if(msg.text().includes('OSM woodland failed'))warnings.push(msg.text())});
  page.on('pageerror',err=>warnings.push(err.message));
  await page.addInitScript(()=>{
    window.forestInstanceDraws=0;
    const proto=WebGL2RenderingContext.prototype;
    const draw=proto.drawElementsInstanced;
    proto.drawElementsInstanced=function(...args){window.forestInstanceDraws++;return draw.apply(this,args);};
  });
  await page.goto(base+'/');
  await page.locator('#viewport canvas').waitFor();
  assert.deepEqual(requests,[]);
  const link=page.locator('a[data-atlas-place="sakura-osm-city"]');
  await link.waitFor();
  const rootWait=page.waitForResponse(res=>res.url().endsWith('sakura-forest.glb')&&res.ok());
  const floorWait=page.waitForResponse(res=>res.url().endsWith('sakura-forest-ground.glb')&&res.ok());
  await link.click();
  await Promise.all([rootWait,floorWait]);
  await page.waitForFunction(()=>document.querySelector('#viewport').dataset.detail==='sakura-osm-city');
  await page.waitForFunction(()=>window.forestInstanceDraws>0);
  const drawCount=await page.evaluate(()=>window.forestInstanceDraws);
  assert.ok(drawCount>=1);
  assert.equal(requests.length,2);
  await page.locator('a[data-atlas-place="sakura-castle-park"]').click();
  await page.waitForFunction(()=>document.querySelector('#viewport').dataset.detail==='sakura-castle-park');
  await page.locator('a[data-atlas-place="sakura-osm-city"]').click();
  await page.waitForFunction(()=>document.querySelector('#viewport').dataset.detail==='sakura-osm-city');
  assert.deepEqual(warnings,[]);
  assert.equal(requests.length,2);
  console.log(`viewport=${width} initial=0 selected=2 revisit=0 extra indexed instanced draws observed=${drawCount}`);
  await page.close();
}
await browser.close();
