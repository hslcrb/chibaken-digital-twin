import assert from 'node:assert/strict';
import {chromium} from 'playwright-core';
const base=process.env.TEST_ATLAS_URL??'http://127.0.0.1:5016';
const browser=await chromium.launch({
  executablePath:process.env.CHROMIUM_PATH??'/usr/bin/chromium',
  headless:true,args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'],
});
const roads=['yachiyo','narita'];
for(const width of [390,1280]){
  const page=await browser.newPage({viewport:{width,height:800}});
  const requests=[];
  const failures=[];
  page.on('request',r=>{const u=new URL(r.url());if(/-forest(?:-ground)?\.glb$/.test(u.pathname))requests.push(u.pathname)});
  page.on('console',m=>{if(m.text().includes('OSM woodland failed'))failures.push(m.text())});
  page.on('pageerror',e=>failures.push(e.message));
  await page.addInitScript(()=>{
    window.forestFrameCounts=[];
    let draws=0;
    const proto=WebGL2RenderingContext.prototype;
    const draw=proto.drawElementsInstanced;
    proto.drawElementsInstanced=function(...args){draws++;return draw.apply(this,args)};
    const request=window.requestAnimationFrame.bind(window);
    window.requestAnimationFrame=callback=>request(time=>{
      const before=draws;
      callback(time);
      if(draws>before)window.forestFrameCounts.push(draws-before);
    });
  });
  await page.goto(base+'/');
  await page.locator('#viewport canvas').waitFor();
  assert.deepEqual(requests,[]);
  for(const city of roads){
    await page.evaluate(()=>window.forestFrameCounts.length=0);
    const tree=page.waitForResponse(r=>r.url().endsWith(`/${city}-forest.glb`)&&r.ok());
    const ground=page.waitForResponse(r=>r.url().endsWith(`/${city}-forest-ground.glb`)&&r.ok());
    await page.locator(`a[data-atlas-place="${city}-osm-city"]`).click();
    await Promise.all([tree,ground]);
    await page.waitForFunction(c=>document.querySelector('#viewport').dataset.detail===c+'-osm-city',city);
    await page.waitForFunction(()=>window.forestFrameCounts.length>0);
    const wide=await page.evaluate(()=>window.forestFrameCounts.at(-1));
    const canvas=page.locator('#viewport canvas');
    await canvas.hover({force:true});
    await page.evaluate(()=>window.forestFrameCounts.length=0);
    await page.mouse.wheel(0,-1000);
    await page.waitForFunction(()=>window.forestFrameCounts.length>0);
    const close=await page.evaluate(()=>window.forestFrameCounts.at(-1));
    assert.ok(close<wide, `${city}: visible tile groups must decrease after zoom (${wide}→${close})`);
    console.log(`width=${width} ${city}: ${wide}→${close} indexed instanced draws at tested city/zoom frames`);
  }
  assert.equal(requests.length,4);
  await page.locator('a[data-atlas-place="yachiyo-osm-city"]').click();
  await page.waitForFunction(()=>document.querySelector('#viewport').dataset.detail==='yachiyo-osm-city');
  assert.equal(requests.length,4);
  assert.deepEqual(failures,[]);
  await page.close();
}
await browser.close();
