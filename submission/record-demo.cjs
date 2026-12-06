/* Records a narrated, evidence-led tour of the actual local judge console. */
const fs = require('fs');
const path = require('path');
const { spawn } = require('child_process');
const { chromium } = require('playwright');
const project = path.resolve(__dirname, '..');
const work = process.env.DEMO_WORK || path.join(project, 'work', 'demo');
const timing = JSON.parse(fs.readFileSync(path.join(work, 'narration-timing.json'), 'utf8'));
const serverPort = Number(process.env.DEMO_PORT || 8766);
const narration = JSON.parse(fs.readFileSync(path.join(__dirname, 'demo-narration.json'), 'utf8'));
const python = process.env.DEMO_PYTHON || 'python';
const children = [];
let browser;

function wait(ms) { return new Promise(resolve => setTimeout(resolve, ms)); }
function overlay() {
  return `(() => {
    document.querySelector('#demo-overlay')?.remove();
    const root=document.createElement('div');root.id='demo-overlay';root.innerHTML='<div class="demo-chapters"></div><div class="demo-caption"></div><div class="demo-brand">VERIGATE-UI · LOCAL EVIDENCE REVIEW</div>';
    Object.assign(root.style,{position:'fixed',zIndex:2147483647,left:'0',right:'0',bottom:'0',height:'112px',background:'linear-gradient(90deg,rgba(10,24,44,.98),rgba(20,45,72,.96))',color:'white',fontFamily:'Arial,sans-serif',boxSizing:'border-box',padding:'12px 38px 10px',boxShadow:'0 -8px 28px rgba(0,0,0,.18)'});
    root.querySelector('.demo-chapters').style.cssText='display:flex;gap:24px;align-items:center;height:28px;font-size:13px;letter-spacing:1.2px;color:#b7c9de';
    root.querySelector('.demo-caption').style.cssText='font-size:21px;font-weight:600;margin-top:7px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis';
    root.querySelector('.demo-brand').style.cssText='position:absolute;right:38px;bottom:12px;font-size:11px;color:#9bb4cf;letter-spacing:1.4px';document.body.append(root);
  })()`;
}

async function main() {
  fs.mkdirSync(work,{recursive:true});
  const env={...process.env};
  for (const key of ['GEMINI_API_KEY','GOOGLE_API_KEY','OPENAI_API_KEY']) delete env[key];
  const server=spawn(python,['judge_console.py','--host','127.0.0.1','--port',String(serverPort)],{cwd:project,env,stdio:'ignore',windowsHide:true});children.push(server);
  const base=`http://127.0.0.1:${serverPort}`;
  let ready=false;for(let i=0;i<100;i++){try{const r=await fetch(base+'/api/summary');if(r.ok){ready=true;break}}catch{}await wait(200)}
  if(!ready)throw Error('Local judge console did not start');
  try { browser=await chromium.launch({channel:'msedge',headless:true}); } catch { browser=await chromium.launch({headless:true}); }
  const context=await browser.newContext({viewport:{width:1600,height:900},deviceScaleFactor:1,recordVideo:{dir:work,size:{width:1600,height:900}}});
  const page=await context.newPage();
  await page.setContent(`<!doctype html><html lang="en"><meta charset="utf-8"><style>*{box-sizing:border-box}body{margin:0;background:#f4f7fb;color:#10213c;font-family:Arial,sans-serif}.brand{height:74px;padding:22px 7%;background:#fff;border-bottom:1px solid #dce4ef;font-weight:700;font-size:23px}.brand span{color:#2961d2}.hero{padding:8vh 8% 5vh;background:linear-gradient(135deg,#fff 30%,#eaf1ff)}.eyebrow{font-size:14px;font-weight:700;letter-spacing:2px;color:#285bc2}.hero h1{font-size:58px;line-height:1.06;max-width:900px;margin:22px 0}.hero h1 span{color:#285bc2}.lede{font-size:25px;line-height:1.45;max-width:1060px;color:#44546b}.stats{display:flex;gap:18px;margin-top:32px}.stats div{background:#102f57;color:white;border-radius:12px;padding:18px 26px;min-width:180px}.stats b{display:block;font-size:32px}.stats small{font-size:15px;color:#d3e0f4}.scope{margin-top:34px;font-size:18px;color:#526680}</style><body><header class="brand"><span>V</span> VeriGate-UI <small> · JUDGE CONSOLE</small></header><main class="hero"><p class="eyebrow">VISUAL TASK FACTORY · REPRODUCIBLE EVIDENCE</p><h1>Review the evidence.<br><span>Replay the checks.</span></h1><p class="lede">Can a model tell an allowed action from an observed completed outcome? Browse matched console screens, compare saved responses, and replay the offline tests.</p><div class="stats"><div><b>54</b><small>matched triplets</small></div><div><b>162</b><small>screenshots</small></div><div><b>486</b><small>saved model responses</small></div></div><p class="scope">Synthetic cases · Gemini responses are historical records · this demo makes no model API calls</p></main></body></html>`);
  await page.evaluate(overlay());
  const chapters=timing.segments.map(s=>s.chapter);
  const show=async(i)=>{
    await page.evaluate(overlay());
    await page.evaluate(({s,chapters})=>{
    const bar=document.querySelector('.demo-chapters');bar.replaceChildren(...chapters.map((title,n)=>{const el=document.createElement('span');el.textContent=title;el.style.color=n===s.index?'#fff':'#91a8c2';el.style.fontWeight=n===s.index?'700':'400';el.style.borderBottom=n===s.index?'2px solid #70d7c4':'2px solid transparent';el.style.paddingBottom='6px';return el}));
    document.querySelector('.demo-caption').textContent=s.caption;
    },{s:{...timing.segments[i],index:i},chapters});
  };
  const holdSegment=async(i,extra=0)=>{await show(i);await wait(timing.segments[i].duration_seconds*1000+extra)};

  await page.evaluate(()=>window.scrollTo(0,0));await holdSegment(0,1600);
  await page.goto(base,{waitUntil:'networkidle'});
  await page.locator('#track-filter').selectOption('core');await wait(400);
  const eligible = page.locator('#group-list [role=option]').filter({hasText:'cloud-eligible-000'});
  await eligible.click();await page.locator('#case-detail').scrollIntoViewIfNeeded();await page.locator('#reveal-reference').click();await wait(300);
  await holdSegment(1,1500);
  await page.locator('#search-filter').fill('cloud');await wait(300);
  await page.locator('#group-list [role=option]').first().click();await page.locator('#variant-grid').scrollIntoViewIfNeeded();await holdSegment(2,1200);
  await page.locator('#track-filter').selectOption('gui');await wait(400);
  await page.locator('#group-list [role=option]').first().click();await page.locator('#case-interactive').waitFor({state:'visible'});
  const guiCase=await fetch(base+'/api/groups?track=gui').then(r=>r.json());
  const rowGroup=guiCase.groups.find(g=>g.id==='gui-cloud-selection');
  const htmlUrl=base+rowGroup.cases[0].interactive_url;
  // Navigate directly to the already-listed local simulation so the demo stays in one recorded tab.
  await page.goto(htmlUrl,{waitUntil:'domcontentloaded'});
  const rowInputs=page.locator('input[type=radio], input[type=checkbox]');
  if(await rowInputs.count()) { await rowInputs.nth(2).check().catch(async()=>rowInputs.nth(2).click()); await wait(400); }
  await show(3);await wait(3300);
  const modalGroup=guiCase.groups.find(g=>g.id==='gui-finance-modal');
  const modalCase=modalGroup.cases.find(c=>c.variant==='Semantic');
  await page.goto(base+modalCase.interactive_url,{waitUntil:'domcontentloaded'});await show(3);
  await wait(Math.max(0,timing.segments[3].duration_seconds*1000-3300+900));
  await page.goto(base,{waitUntil:'networkidle'});await page.locator('#show-core-metrics').click();await page.locator('.evaluation-table-wrap').scrollIntoViewIfNeeded();await show(4);await wait(8000);await page.locator('#show-gui-metrics').click();await wait(4200);await page.locator('#track-filter').selectOption('gui');await wait(250);await page.locator('#group-list [role=option]').filter({hasText:'gui-finance-modal'}).click();await page.locator('#case-detail').scrollIntoViewIfNeeded();await page.locator('#reveal-reference').click();await wait(Math.max(0,timing.segments[4].duration_seconds*1000-12200+900));
  await page.locator('#run-checks').click();await wait(1100);
  await page.locator('#verification').scrollIntoViewIfNeeded();await holdSegment(5,1000);
  const runStarted=Date.now();
  // Show the actual in-progress verifier during the spoken handoff.
  await page.locator('#check-log').scrollIntoViewIfNeeded();await holdSegment(6,1000);
  await context.close();
  let done=false;
  for(let n=0;n<1200;n++) { const s=await fetch(base+'/api/check-status').then(r=>r.json()); if(!s.run.running&&s.run.exit_code!==null){done=s.run.exit_code===0;fs.writeFileSync(path.join(work,'demo-offline-check.json'),JSON.stringify({exit_code:s.run.exit_code,finished:s.run.finished,elapsed_seconds:Math.round((Date.now()-runStarted)/1000),log:s.run.log},null,2));break;} await wait(500); }
  if(!done)throw Error('Offline verification did not finish successfully within ten minutes');
  const video=await page.video().path().catch(()=>null);
  const files=fs.readdirSync(work).filter(f=>f.endsWith('.webm')).map(f=>path.join(work,f));
  const source=video||files.sort((a,b)=>fs.statSync(b).mtimeMs-fs.statSync(a).mtimeMs)[0];
  if(!source)throw Error('Playwright recording was not created');
  const dest=path.join(work,'VeriGate-UI-Demo.webm');if(path.resolve(source)!==path.resolve(dest))fs.copyFileSync(source,dest);
  const manifest={video:dest,bytes:fs.statSync(dest).size,chapters:chapters.length,model_calls:0,offline_verification_exit_code:0,verification_elapsed_seconds:JSON.parse(fs.readFileSync(path.join(work,'demo-offline-check.json'),'utf8')).elapsed_seconds};
  fs.writeFileSync(path.join(work,'demo-recording.json'),JSON.stringify(manifest,null,2));console.log(JSON.stringify(manifest));
  await browser.close();
}
main().catch(async e=>{console.error(e.stack||e);if(browser)await browser.close().catch(()=>{});process.exitCode=1;}).finally(()=>{for(const c of children)c.kill();});
