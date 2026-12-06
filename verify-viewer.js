const path=require('path');const {chromium}=require('playwright');
(async()=>{let browser;try{browser=await chromium.launch({channel:'msedge',headless:true})}catch{browser=await chromium.launch({headless:true})}
const page=await browser.newPage({viewport:{width:1600,height:1000}});
await page.goto('file:///'+path.resolve('viewer.html').replace(/\\/g,'/'));
if(await page.locator('article.card').count()!==3)throw Error('triplet missing');
await page.locator('#group').selectOption({label:'finance-completed-010'});
if(!(await page.locator('#question').textContent()).includes('payout'))throw Error('group switch failed');
await page.locator('#reveal').click();if(!(await page.locator('.truth').first().isVisible()))throw Error('answers hidden');
if(await page.locator('option').filter({hasText:'gui-cloud-selection'}).count()){
  await page.locator('#group').selectOption({label:'gui-cloud-selection'});
  if(!(await page.locator('#question').textContent()).includes('marked row'))throw Error('GUI viewer switch failed');
}
await page.waitForFunction(()=>[...document.images].every(x=>x.complete&&x.naturalWidth===1280));
for(const img of await page.locator('img').all()){if(!await img.evaluate(x=>x.complete&&x.naturalWidth===1280))throw Error('image broken')}
await page.screenshot({path:'viewer-preview.png',fullPage:true});await browser.close();console.log('Viewer group, images and answer toggle passed');
})().catch(e=>{console.error(e);process.exit(1)});
