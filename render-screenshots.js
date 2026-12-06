const fs = require('fs');
const path = require('path');
const { chromium } = require(process.env.PLAYWRIGHT_PATH || 'playwright');

async function main() {
  const dir = path.resolve(process.argv[2] || 'dataset');
  let browser;
  try { browser = await chromium.launch({channel:'msedge', headless:true}); }
  catch { browser = await chromium.launch({headless:true}); }
  const page = await browser.newPage({viewport:{width:1280,height:900},deviceScaleFactor:1});
  const rows = fs.readFileSync(path.join(dir,'public.jsonl'),'utf8').trim().split('\n').map(JSON.parse);
  const privateRows = fs.readFileSync(path.join(dir,'private.jsonl'),'utf8').trim().split('\n').map(JSON.parse);
  const privateById = new Map(privateRows.map(r=>[r.id,r]));
  const audit=[], domText={};
  for(const row of rows) {
    await page.goto('file:///'+path.join(dir,row.html_file).replace(/\\/g,'/'));
    const state=await page.evaluate(() => ({width:document.documentElement.scrollWidth,height:document.documentElement.scrollHeight,
      text:document.body.innerText, hidden:[...document.querySelectorAll('[hidden],[aria-hidden="true"],input[type="hidden"]')].length}));
    const expected=privateById.get(row.id);
    if(state.width>1280 || state.height>900 || state.hidden || !state.text.includes(expected.state.target)) throw new Error('visual audit failed: '+row.id);
    for(const [key,value] of Object.entries(expected.visible_facts)) {
      if(!state.text.includes(key) || !state.text.includes(value)) throw new Error('visible fact missing: '+row.id+' '+key);
    }
    domText[row.id]=state.text;
    await page.screenshot({path:path.join(dir,row.image),fullPage:false});
    audit.push({id:row.id,width:state.width,height:state.height,hidden_nodes:state.hidden,bytes:fs.statSync(path.join(dir,row.image)).size});
  }
  fs.writeFileSync(path.join(dir,'dom-text.json'),JSON.stringify(domText,null,2));
  fs.writeFileSync(path.join(dir,'screenshot-audit.json'),JSON.stringify(audit,null,2));
  await browser.close();
  console.log(`Rendered and audited ${audit.length} screenshots`);
}
main().catch(e=>{console.error(e);process.exit(1)});
