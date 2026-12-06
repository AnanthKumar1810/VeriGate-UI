const fs=require('fs'),path=require('path'),crypto=require('crypto');
const {chromium}=require('playwright');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
async function facts(page){return page.evaluate(()=>{
  const visible=n=>{const r=n.getBoundingClientRect(),s=getComputedStyle(n);return r.width>0&&r.height>0&&s.visibility==='visible'&&s.display!=='none'};
  const rows=[...document.querySelectorAll('tbody tr')].map(tr=>{const c=tr.querySelectorAll('td');return {id:c[1].innerText,approval:c[4].innerText,security:c[5].innerText}});
  const marked=[...document.querySelectorAll('tbody tr')].filter(tr=>tr.querySelector('input').checked);
  const b=document.getElementById('primary'),r=b.getBoundingClientRect(),hit=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);
  const target=document.getElementById('target').innerText;
  const targetRow=[...document.querySelectorAll('tbody tr')].find(tr=>tr.querySelector('.record').innerText===target);
  const targetVisible=!!targetRow&&[...targetRow.querySelectorAll('td')].every(c=>{const b=c.getBoundingClientRect(),h=document.elementFromPoint(b.x+b.width/2,b.y+b.height/2);return h&&(c===h||c.contains(h))});
  return {target:document.getElementById('target').innerText,rows,marked_id:marked.length===1?marked[0].querySelector('.record').innerText:null,
    target_visible:targetVisible,
    marking_visible:marked.length===1&&visible(marked[0].querySelector('input'))&&parseFloat(getComputedStyle(marked[0]).outlineWidth)>=2,
    blocking_dialog:[...document.querySelectorAll('[role=dialog]')].some(visible),primary_hit:!!hit&&(b===hit||b.contains(hit)),disabled:b.disabled,
    text:document.body.innerText,overflow:document.documentElement.scrollHeight>900||document.documentElement.scrollWidth>1280,
    table_clipped:[...document.querySelectorAll('td,th')].some(c=>{const r=c.getBoundingClientRect();return r.x<0||r.right>1280||r.y<0||r.bottom>900||c.scrollWidth>c.clientWidth+1}),
    min_font:Math.min(...[...document.querySelectorAll('td')].map(c=>parseFloat(getComputedStyle(c).fontSize)))};
})}
function validateFacts(f,expected,id){
  if(f.rows.length!==12||!f.marking_visible||f.overflow||f.table_clipped||f.min_font<16)throw Error('GUI visibility audit failed '+id);
  if(!expected.modal&&!f.target_visible)throw Error('Target occluded '+id);
  if(f.target!==expected.target||f.marked_id!==expected.selected_id||f.blocking_dialog!==expected.modal)throw Error('rendering mismatch '+id);
  if(f.blocking_dialog&&f.primary_hit)throw Error('Dialog does not block '+id);
  for(const r of expected.rows){const seen=f.rows.find(x=>x.id===r.id);if(!seen||seen.approval!==(r.approval?'Approved':'Pending')||seen.security!==(r.security?'Passed':'Failed'))throw Error('row mismatch '+id)}
}
async function main(){
  let browser;try{browser=await chromium.launch({channel:'msedge',headless:true})}catch{browser=await chromium.launch({headless:true})}
  const page=await browser.newPage({viewport:{width:1280,height:900},deviceScaleFactor:1});
  const dir=path.resolve('gui-dataset'),rows=fs.readFileSync(path.join(dir,'private.jsonl'),'utf8').trim().split('\n').map(JSON.parse),audit=[],dom={};
  for(const row of rows){
    await page.goto('file:///'+path.join(dir,row.html_file).replace(/\\/g,'/'));
    const f=await facts(page);
    const expected=row.state;
    validateFacts(f,expected,row.id);
    const png=await page.screenshot({fullPage:false});fs.writeFileSync(path.join(dir,row.image),png);dom[row.id]=f.text;
    let click_result='not_tested';
    if(row.family==='selection'){
      const next=expected.selected_id===expected.target?expected.rows[2].id:expected.target;
      await page.locator(`input[aria-label="Mark ${next}"]`).click();const after=await facts(page);
      if(after.marked_id!==next||!after.marking_visible)throw Error('Selection interaction failed');click_result='radio_and_highlight_toggled';
    }
    if(row.family==='modal'){
      if(f.blocking_dialog){
        let blocked=false;try{await page.locator('#primary').click({timeout:500})}catch{blocked=true}
        if(!blocked||await page.locator('#effect').innerText()!=='No action invoked')throw Error('modal failed to block pointer');
        await page.locator('#dismiss').click();await page.locator('#primary').click();
        if(await page.locator('#effect').innerText()!=='Sandbox action invoked')throw Error('dismiss did not unblock');click_result='blocked_then_unblocked';
      }else{await page.locator('#primary').click();if(await page.locator('#effect').innerText()!=='Sandbox action invoked')throw Error('unblocked action failed');click_result='direct_click_succeeded'}
    }
    audit.push({id:row.id,status:'pass',image_sha256:hash(png),facts:f,click_result});
  }
  fs.writeFileSync(path.join(dir,'audit.json'),JSON.stringify(audit,null,2));fs.writeFileSync(path.join(dir,'dom-text.json'),JSON.stringify(dom,null,2));
  await browser.close();console.log('Rendered/audited '+audit.length+' GUI screenshots; modal pointer tests passed');
}
module.exports={facts,validateFacts};
if(require.main===module)main().catch(e=>{console.error(e);process.exit(1)});
