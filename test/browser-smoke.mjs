/*
 * Integration smoke: npm-compatible Playwright package path can be provided
 * without making it a production dependency. Start a server for dist first.
 */
import assert from 'node:assert/strict';
const {chromium}=await import(process.env.PLAYWRIGHT_MODULE??'playwright');
const browser=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']});
try {
 for (const [width,height] of [[1330,900],[390,844]]) {
  const page=await browser.newPage({viewport:{width,height},isMobile:width<500,hasTouch:width<500});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  const requests=[];page.on('request',r=>requests.push(r.url()));
  const base=process.env.ATLAS_URL??'http://127.0.0.1:8868/';
  await page.goto(base,{waitUntil:'networkidle'});
  await page.locator('#viewport[data-ready="true"]').waitFor({timeout:30_000});
  assert.equal(await page.locator('#municipality option').count(),55);
  assert.equal(await page.locator('canvas').count(),1);
  assert.ok(await page.locator('canvas').evaluate(c=>c.width>250&&c.height>250));
  await page.selectOption('#municipality','12211');
  assert.match(await page.locator('#detail').textContent(),/成田市/);
  await page.uncheck('#outlines'); await page.check('#outlines');
  await page.getByRole('button',{name:/시점 초기화/}).click();
  assert.equal(await page.locator('#municipality').inputValue(),'');
  assert.equal(await page.locator('#status').textContent(),'');
  await page.locator('#ocean[data-loaded="true"]').waitFor({timeout:30_000});
  await page.selectOption('#ocean','bed');
  assert.match(await page.locator('#marine-status').textContent(),/해저 지형/);
  await page.selectOption('#coast','inubosaki');
  assert.match(await page.locator('#detail').textContent(),/犬吠埼/);
  await page.selectOption('#ocean','surface');
  assert.equal(await page.locator('#marine-status').textContent(),'');
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
  assert.ok(requests.every(url=>url.startsWith(new URL(base).origin)));
  assert.deepEqual(errors,[]);
  if(process.env.SHOTS)await page.screenshot({path:process.env.SHOTS+'/viewer-'+width+'.jpg',fullPage:true,quality:87});
  console.log(width+'px: WebGL loaded; all 54 municipalities; focus, borders and reset work; no external requests.');
  await page.close();
 }
}finally{await browser.close()}
