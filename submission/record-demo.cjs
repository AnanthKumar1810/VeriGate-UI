/* Records actual offline execution and browser interaction. Makes no model calls. */
const fs=require('fs'),path=require('path'),http=require('http'),{spawn}=require('child_process');
const {chromium}=require('playwright');
const root=path.resolve(__dirname,'..');
const out=path.join(__dirname,'evidence');fs.mkdirSync(out,{recursive:true});
const esc=x=>String(x).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
const controls=['image','dom_text','question_only'];
const core=JSON.parse(fs.readFileSync(path.join(root,'full-evaluation.json'))),gui=JSON.parse(fs.readFileSync(path.join(root,'gui-dataset/evaluation.json')));
const records=[['Core',core.records],['GUI extension',gui.records]];
const rows=records.flatMap(([name,rs])=>controls.map(c=>{const a=rs.filter(x=>x.control===c);return `<tr><td>${name}</td><td>${c}</td><td>${a.filter(x=>x.parsed!==null&&x.parsed===x.truth).length} / ${a.length}</td><td>${a.filter(x=>x.parsed===null).length}</td></tr>`})).join('');
const error=gui.records.find(x=>x.id==='gui-finance-modal-semantic'&&x.control==='dom_text');
const style='body{margin:0;padding:36px;font:24px Arial;color:#17263d;background:#f3f6fb}h1{font-size:42px}h2{font-size:30px}p{max-width:1250px;line-height:1.5}td,th{padding:14px 24px;border-bottom:1px solid #bcc9d9;text-align:left}table{border-collapse:collapse;background:white}pre{white-space:pre-wrap;font:18px Consolas;line-height:1.3}';
const pages={
 '/demo':`<style>body{margin:0;background:#14243e}header{height:88px;box-sizing:border-box;padding:15px 25px;color:white;font:24px Arial}small{display:block;margin-top:7px;font:16px Arial;color:#c7d7ec}iframe{width:100%;height:900px;border:0;background:white}</style><header><span id=caption>VeriGate-UI: automated visual task generation and model evaluation</span><small>Synthetic console screens. Real saved model responses. This walkthrough makes no model API calls.</small></header><iframe src=/intro></iframe>`,
 '/intro':`<style>${style}</style><h1>VeriGate-UI</h1><h2>Visual Task Factory / Team VeriGate-UI</h2><p>Can a multimodal model distinguish an eligible action from an observed completed outcome?</p><p>The factory generates matched cloud and finance console tasks, independently checks their reference answers, and compares image, question-only and DOM-text inputs.</p><p><b>162 grouped screenshots. 54 triplets. 486 recorded provider responses.</b></p><p>Watch actual offline verification, inspect a decisive visual change, test local selection and modal behavior, then review recorded model errors.</p>`,
 '/terminal':`<style>${style}body{background:#101c30;color:#e5edf9;padding:25px}h2{margin-top:0}pre{font-size:19px}</style><h2>Actual process output: python run_all.py --render</h2><pre id=log>Starting offline verification...</pre>`,
 '/results':`<style>${style}</style><h1>Recorded Gemini evaluation findings</h1><table><tr><th>Protocol</th><th>Input control</th><th>Correct / attempted</th><th>Format failures</th></tr>${rows}</table><p>Core: 48 triplets, 110 unique image/question inputs. GUI: 6 triplets. Read protocols separately.</p><p>Question-only lacks case facts. DOM text omits selection marks. These differences limit causal interpretation.</p><p>Current scored slots have provider response IDs. The earlier 311 transport failures remain archived separately.</p>`,
 '/error':`<style>${style}</style><h1>An inspectable model failure</h1><h2>Finance / blocking modal / DOM-text control</h2><p>Case: ${esc(error.id)}. Recorded response: <b>${esc(error.raw)}</b>. Reference: <b>${error.truth?'YES':'NO'}</b>.</p><p>The visible dialog blocks direct invocation; the deterministic browser test confirms pointer interception. This is a static prediction error, not an executed model action.</p><p>Selection-control failures can also reflect missing visual evidence. Do not generalize from these small synthetic samples.</p><h2>Reproduce without keys</h2><pre>docker build -t verigate-ui:verify .\ndocker run --rm --network none --ipc=host verigate-ui:verify</pre><p>Public repository: github.com/AnanthKumar1810/VeriGate-UI<br>Reference answers and raw evidence remain available for inspection.</p>`
};
const mime={'.html':'text/html','.png':'image/png','.json':'application/json','.js':'text/javascript'};
const server=http.createServer((req,res)=>{const name=new URL(req.url,'http://localhost').pathname;if(pages[name]){res.setHeader('Content-Type','text/html');return res.end(pages[name])}
 const file=path.resolve(root,'.'+decodeURIComponent(name));if(!file.startsWith(root+path.sep)){res.statusCode=403;return res.end()}
 try{res.setHeader('Content-Type',mime[path.extname(file)]||'text/plain');res.end(fs.readFileSync(file))}catch{res.statusCode=404;res.end('Not found')}
});
async function main(){await new Promise(r=>server.listen(0,'127.0.0.1',r));const base='http://127.0.0.1:'+server.address().port;
 let browser;try{browser=await chromium.launch({channel:'msedge',headless:true})}catch{browser=await chromium.launch({headless:true})}
 const context=await browser.newContext({viewport:{width:1600,height:1000},recordVideo:{dir:path.join(out,'recording'),size:{width:1600,height:1000}}});
 const page=await context.newPage(),video=page.video();await page.goto(base+'/demo');
 const hold=ms=>new Promise(r=>setTimeout(r,ms));const stage=async(caption,url)=>{await page.locator('#caption').evaluate((e,t)=>e.textContent=t,caption);await page.locator('iframe').evaluate((e,u)=>e.src=u,base+url);await hold(500)};
 await hold(6500);await stage('1. Regenerate, render and verify: actual offline execution','/terminal');
 let log='',dirty=false;const python=process.env.DEMO_PYTHON||(process.platform==='win32'?'python':'python3');
 const child=spawn(python,['run_all.py','--render'],{cwd:root,env:{...process.env,GEMINI_API_KEY:'',OPENAI_API_KEY:''}});
 const add=x=>{log+=x.toString();dirty=true};child.stdout.on('data',add);child.stderr.on('data',add);
 const timer=setInterval(async()=>{if(!dirty)return;dirty=false;try{await page.frameLocator('iframe').locator('#log').evaluate((e,s)=>e.textContent=s,log.split('\n').slice(-29).join('\n'))}catch{}},250);
 const code=await new Promise((resolve,reject)=>{child.on('error',reject);child.on('exit',resolve)});clearInterval(timer);fs.writeFileSync(path.join(out,'demo-execution.txt'),log);if(code)throw Error('Verification failed with status '+code);
 await page.frameLocator('iframe').locator('#log').evaluate((e,s)=>e.textContent=s,log.split('\n').slice(-29).join('\n'));await hold(4500);
 await stage('2. Inspect matched triplets: identical question, one decisive change','/viewer.html');let frame=page.frameLocator('iframe');await frame.locator('#group').selectOption({label:'gui-cloud-selection'});await frame.locator('#reveal').click();await hold(8500);
 await stage('3. Select a different row: the marked record changes visibly','/gui-dataset/gui-cloud-selection-base.html');frame=page.frameLocator('iframe');await hold(4000);await frame.locator('input[aria-label="Mark REL-403"]').click();await hold(4000);await frame.locator('input[aria-label="Mark REL-407"]').click();await hold(3500);
 await stage('4. A blocking finance modal prevents direct action until dismissal','/gui-dataset/gui-finance-modal-semantic.html');frame=page.frameLocator('iframe');await hold(5000);const dialog=frame.locator('[role=dialog]');await dialog.locator('button').click();await hold(2000);await frame.locator('#primary').click();await hold(3500);
 await stage('5. Compare actual saved model responses across all three controls','/results');await hold(11000);
 await stage('6. Review an observed failure and the limits of the evidence','/error');await hold(11000);
 await context.close();const dest=path.join(__dirname,'VeriGate-UI-Demo.webm');await video.saveAs(dest);await browser.close();server.close();
 console.log(JSON.stringify({video:dest,bytes:fs.statSync(dest).size,verification_exit:code,model_calls:0}));
}
main().catch(e=>{console.error(e);server.close();process.exitCode=1});
