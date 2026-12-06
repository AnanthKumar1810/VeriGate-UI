const fs=require('fs'),path=require('path');const {chromium}=require('playwright');const {facts,validateFacts}=require('./render-gui');
(async()=>{
  let browser;try{browser=await chromium.launch({channel:'msedge',headless:true})}catch{browser=await chromium.launch({headless:true})}
  const page=await browser.newPage({viewport:{width:1280,height:900}}),rows=fs.readFileSync('gui-dataset/private.jsonl','utf8').trim().split('\n').map(JSON.parse),results=[];
  const mutations=[
    ['gui-cloud-selection-base',()=>{document.querySelector('input:checked').style.visibility='hidden'}],
    ['gui-cloud-selection-base',()=>{document.querySelector('input:checked').checked=false;document.querySelector('tr.marked').classList.remove('marked')}],
    ['gui-cloud-dense-base',()=>{document.querySelectorAll('tbody tr')[6].children[4].textContent='Approved'}],
    ['gui-cloud-modal-base',()=>{document.querySelector('.backdrop').style.pointerEvents='none'}],
    ['gui-cloud-dense-base',()=>{const n=document.createElement('div');n.style='position:fixed;inset:0;z-index:999;background:white';document.body.append(n)}]
  ];
  for(let i=0;i<mutations.length;i++){
    const [id,change]=mutations[i],row=rows.find(r=>r.id===id);await page.goto('file:///'+path.resolve('gui-dataset',row.html_file).replace(/\\/g,'/'));
    validateFacts(await facts(page),row.state,id);await page.evaluate(change);
    let caught=false;try{validateFacts(await facts(page),row.state,id)}catch{caught=true}
    results.push({mutation:i,id,caught});
  }
  fs.writeFileSync('gui-dataset/mutations.json',JSON.stringify(results,null,2));await browser.close();console.log(JSON.stringify(results));if(results.some(r=>!r.caught))process.exitCode=1;
})().catch(e=>{console.error(e);process.exit(1)});
