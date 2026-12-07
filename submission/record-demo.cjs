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
    Object.assign(root.style,{position:'fixed',zIndex:2147483647,left:'0',right:'0',bottom:'0',height:'112px',background:'linear-gradient(90deg,rgba(10,24,44,.98),rgba(20,45,72,.96))',color:'white',fontFamily:'Arial,sans-serif',boxSizing:'border-box',padding:'12px 38px 10px',boxShadow:'0 -8px 28px rgba(0,0,0,.18)',pointerEvents:'none'});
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
  const casePng=fs.readFileSync(path.join(project,'gui-dataset','gui-finance-modal-semantic.png')).toString('base64');
  await page.setContent(`<!doctype html><html lang="en"><meta charset="utf-8"><style>*{box-sizing:border-box}body{margin:0;background:#f3f6fb;color:#10213c;font-family:Arial,sans-serif}.brand{height:66px;padding:20px 5%;background:#fff;border-bottom:1px solid #dce4ef;font-weight:700;font-size:22px}.brand span{color:#2961d2}.hook{height:calc(100vh - 178px);min-height:600px;padding:38px 5%;display:grid;grid-template-columns:43% 57%;gap:30px;align-items:center;background:linear-gradient(130deg,#fff 20%,#eaf1ff)}.eyebrow{font-size:13px;font-weight:700;letter-spacing:2px;color:#285bc2}.hook h1{font-size:50px;line-height:1.08;margin:18px 0 20px}.lede{font-size:21px;line-height:1.45;color:#44546b}.question{margin:24px 0;padding:18px 20px;border-left:4px solid #d79027;background:#fff;font-size:18px;line-height:1.4}.gates{display:flex;gap:10px;flex-wrap:wrap}.gates span{padding:9px 12px;border-radius:7px;background:#e5f5ed;color:#17683e;font-size:14px;font-weight:700}.gates span.block{background:#fff1de;color:#91520d}.scope{margin-top:24px;font-size:14px;color:#596a81}.screen{width:100%;height:550px;object-fit:contain;background:#fff;border:1px solid #cbd6e4;border-radius:12px;box-shadow:0 18px 48px rgba(20,44,77,.18)}</style><body><header class="brand"><span>V</span> VeriGate-UI <small> · JUDGE CONSOLE</small></header><main class="hook"><section><p class="eyebrow">ONE REAL BENCHMARK CASE · FINANCE MODAL</p><h1>Approved.<br>Still blocked.</h1><p class="lede">Can the primary action for <b>PAY-407</b> be clicked right now?</p><div class="question">The target row passes QA and security. A policy dialog is still covering the action.</div><div class="gates"><span>✓ TARGET MARKED</span><span>✓ QA APPROVED</span><span>✓ SECURITY PASSED</span><span class="block">! DIALOG BLOCKS ACTION</span></div><p class="scope">Actual generated benchmark screenshot · synthetic interface · no real payment</p></section><img class="screen" src="data:image/png;base64,${casePng}" alt="Generated finance payout console with PAY-407 selected and a blocking dialog"></main></body></html>`);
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

  await page.evaluate(()=>window.scrollTo(0,0));await holdSegment(0,900);
  await page.goto(base,{waitUntil:'networkidle'});
  await page.locator('#track-filter').selectOption('gui');await wait(300);
  const guiCase=await fetch(base+'/api/groups?track=gui').then(r=>r.json());
  const modalGroup=guiCase.groups.find(g=>g.id==='gui-finance-modal');
  const modalBase=modalGroup.cases.find(c=>c.variant.toLowerCase()==='base');
  const modalTwin=modalGroup.cases.find(c=>c.variant.toLowerCase()==='semantic');
  const chooseFinance=async()=>{
    await page.locator('#group-list [role=option]').filter({hasText:'gui-finance-modal'}).click();
    await page.locator('#case-detail').scrollIntoViewIfNeeded();
  };
  await chooseFinance();await page.locator('#variant-grid').scrollIntoViewIfNeeded();
  await show(1);await wait(timing.segments[1].duration_seconds*1000);
  await page.locator('#reveal-reference').click();await wait(350);
  await show(2);await wait(timing.segments[2].duration_seconds*1000);

  // Run the real key-free offline suite early enough for its completed result to appear in this short video.
  await page.locator('#run-checks-top').click();
  const runStarted=Date.now();await wait(600);
  const stage3=Date.now();
  // The base screen has no modal, so a real radio interaction moves the visible mark.
  await page.goto(base+modalBase.interactive_url,{waitUntil:'domcontentloaded'});await show(3);
  await page.locator('input[aria-label="Mark PAY-408"]').check();await wait(450);
  await page.locator('input[aria-label="Mark PAY-407"]').check();await wait(450);
  // The semantic twin adds only the blocker. Confirm the primary click is intercepted before dismissing it.
  await page.goto(base+modalTwin.interactive_url,{waitUntil:'domcontentloaded'});await show(3);
  await page.locator('#primary').click({timeout:1200}).catch(()=>{});
  const blockedText=await page.locator('#effect').innerText();
  if(blockedText!=='No action invoked')throw Error(`Blocking dialog failed to intercept the primary action: ${blockedText}`);
  await wait(700);
  await page.locator('#dismiss').click();await page.locator('#primary').click();
  const sandboxText=await page.locator('#effect').innerText();
  if(sandboxText!=='Sandbox action invoked')throw Error(`Local sandbox action did not run after dismissal: ${sandboxText}`);
  await wait(Math.max(0,timing.segments[3].duration_seconds*1000-(Date.now()-stage3)));

  // Return to the judge console to show the saved input-control predictions beside the private reference.
  await page.goto(base,{waitUntil:'networkidle'});await page.locator('#track-filter').selectOption('gui');await wait(250);
  await chooseFinance();await page.locator('#variant-grid').scrollIntoViewIfNeeded();await page.locator('#reveal-reference').click();await wait(350);
  await holdSegment(4,300);

  const stage5=Date.now();
  await page.locator('#show-core-metrics').click();await page.locator('.evaluation-table-wrap').scrollIntoViewIfNeeded();await show(5);
  await wait(Math.max(10000,Math.floor(timing.segments[5].duration_seconds*500)));
  await page.locator('#show-gui-metrics').click();
  await wait(Math.max(0,timing.segments[5].duration_seconds*1000-(Date.now()-stage5)));

  const stage6=Date.now();
  await page.locator('#verification').scrollIntoViewIfNeeded();await show(6);
  await page.locator('#check-log').scrollIntoViewIfNeeded();
  let completed=null;
  for(let n=0;n<1200;n++) {
    const s=await fetch(base+'/api/check-status').then(r=>r.json());
    if(!s.run.running&&s.run.exit_code!==null){completed=s.run;break;}
    await wait(500);
  }
  if(!completed||completed.exit_code!==0)throw Error(`Offline verification did not pass: ${completed?.exit_code??'timeout'}`);
  fs.writeFileSync(path.join(work,'demo-offline-check.json'),JSON.stringify({exit_code:completed.exit_code,finished:completed.finished,elapsed_seconds:Math.round((Date.now()-runStarted)/1000),log:completed.log},null,2));
  // Keep the actual completed status visible during the closing reviewer handoff.
  await page.locator('#check-title').waitFor({state:'visible'});await wait(1400);
  if(Date.now()-stage6 < timing.segments[6].duration_seconds*1000)await wait(timing.segments[6].duration_seconds*1000-(Date.now()-stage6));
  await holdSegment(7,200);
  await context.close();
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
