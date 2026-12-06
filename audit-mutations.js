const fs=require('fs'),path=require('path');
const {chromium}=require('playwright');
async function check(page){
  const failures=await page.locator('section.fact').evaluateAll(nodes=>nodes.filter(n=>{
    const v=n.querySelector('strong'),r=v.getBoundingClientRect();let opacity=1;
    for(let x=v;x;x=x.parentElement)opacity*=Number(getComputedStyle(x).opacity);
    const hit=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);
    return r.width<=0||r.height<=0||r.x<0||r.right>1280||r.y<0||r.bottom>900||opacity<0.85||
      getComputedStyle(v).visibility!=='visible'||!hit||!(v.contains(hit)||hit.contains(v))||
      n.scrollHeight>n.clientHeight+2||n.scrollWidth>n.clientWidth+2;
  }).length);
  if(failures)throw Error('visible fact audit failed');
}
(async()=>{
  let browser;try{browser=await chromium.launch({channel:'msedge',headless:true})}catch{browser=await chromium.launch({headless:true})}
  const page=await browser.newPage({viewport:{width:1280,height:900}}),results=[];
  const source='file:///'+path.resolve('dataset/cloud-eligible-000-base.html').replace(/\\/g,'/');
  await page.goto(source);await check(page);
  const changes=["n.style.display='none'","n.style.opacity='0'","n.style.transform='translateX(2000px)'",
    "n.style.height='1px';n.style.minHeight='0';n.style.overflow='hidden'",
    "let overlay=document.createElement('div');overlay.style='position:fixed;inset:0;z-index:9999;background:white';document.body.append(overlay)"];
  for(let i=0;i<changes.length;i++){
    await page.goto(source);await page.evaluate(code=>{let n=document.querySelector('section.fact');eval(code)},changes[i]);
    let caught=false;try{await check(page)}catch{caught=true}
    results.push({category:'rendering',mutation:i,caught});
  }
  await browser.close();fs.writeFileSync('browser-mutation-report.json',JSON.stringify(results,null,2));
  if(results.some(x=>!x.caught))process.exitCode=1;
  console.log(JSON.stringify(results));
})().catch(e=>{console.error(e);process.exit(1)});
