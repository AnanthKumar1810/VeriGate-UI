const fs=require('fs'),path=require('path'),crypto=require('crypto');
const {chromium}=require(process.env.PLAYWRIGHT_PATH||'playwright');
(async()=>{
  let browser;try{browser=await chromium.launch({channel:'msedge',headless:true})}catch{browser=await chromium.launch({headless:true})}
  const page=await browser.newPage({viewport:{width:1280,height:900}});const audit=[];
  for(const dir of ['dataset','dataset-cloud-completed','dataset-finance-eligible','dataset-finance-completed']){
    for(const row of fs.readFileSync(path.join(dir,'private.jsonl'),'utf8').trim().split('\n').map(JSON.parse)){
      await page.goto('file:///'+path.resolve(dir,row.html_file).replace(/\\/g,'/'));
      const facts=await page.locator('section.fact').evaluateAll(nodes=>nodes.map(n=>{
        const value=n.querySelector('strong'),label=n.querySelector('small');
        const r=n.getBoundingClientRect(),v=value.getBoundingClientRect(),s=getComputedStyle(value);
        return {label:label.innerText,value:value.innerText,box:{x:r.x,y:r.y,w:r.width,h:r.height},font:parseFloat(s.fontSize),
          visible:s.display!=='none'&&s.visibility==='visible'&&Number(s.opacity)>0&&v.width>0&&v.height>0,
          clipped:v.x<0||v.y<0||v.right>1280||v.bottom>900||value.scrollWidth>value.clientWidth};
      }));
      if(facts.length!==Object.keys(row.visible_facts).length)throw Error('missing fields '+row.id);
      for(const f of facts){if(row.visible_facts[f.label]!==f.value||!f.visible||f.clipped||f.font<18)throw Error('unreadable '+row.id);}
      for(let a=0;a<facts.length;a++)for(let b=a+1;b<facts.length;b++){
        const x=facts[a].box,y=facts[b].box;
        if(x.x<y.x+y.w&&x.x+x.w>y.x&&x.y<y.y+y.h&&x.y+x.h>y.y)throw Error('overlap '+row.id);
      }
      const stored=fs.readFileSync(path.join(dir,row.image));
      const current=await page.screenshot({fullPage:false});
      const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
      if(hash(current)!==hash(stored))throw Error('Stored screenshot differs from current renderer '+row.id);
      audit.push({id:row.id,dataset:dir,status:'pass',image_sha256:hash(stored),facts});
    }
  }
  fs.writeFileSync('visual-layout-audit.json',JSON.stringify(audit,null,2));await browser.close();console.log('Passed detailed visual layout audit: '+audit.length);
})().catch(e=>{console.error(e);process.exit(1)});
