const {chromium}=require('playwright-core');
const assert=require('node:assert/strict');
const path=require('node:path');
(async()=>{
const browser=await chromium.launch({headless:true,...(process.env.CHROME_PATH ? {executablePath:process.env.CHROME_PATH} : {channel:'chrome'}),args:['--enable-unsafe-swiftshader']});
try{
const p=await browser.newPage({viewport:{width:1440,height:980},deviceScaleFactor:1});
const errors=[];
p.on('pageerror',e=>errors.push(e.message));p.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url())})
p.setDefaultTimeout(45000);
await p.goto(require('url').pathToFileURL(path.resolve('Six-Blue-Coupes.html')).href);
await p.waitForSelector('body[data-ready="yes"]');
await p.evaluate(()=>document.fonts.ready);
await p.waitForTimeout(450);
assert.ok(await p.locator("img").evaluateAll(els=>els.every(e=>e.complete && e.naturalWidth>0)));
assert.ok(await p.evaluate(async()=>{for(const a of document.querySelectorAll('a[download]')){const r=await fetch(a.href);if(!r.ok||(await r.blob()).size<1000)return false}return true}));
assert.deepEqual(await p.locator('.panelName h2').allTextContents(),['Rattle','Rust','Blood','Zig','C++','Go']);
assert.equal(await p.locator('#timings tr').count(),6);
console.log('Canvas',await p.locator('canvas').evaluateAll(nodes=>nodes.map(n=>n.dataset.render)));
await p.screenshot({path:'desktop.png',fullPage:true});
for(const ang of ['front','side','rear','top','hero']){
 await p.locator('[data-angle='+ang+']').click();
 await p.waitForSelector('[data-angle='+ang+'][aria-pressed=true]');
}
await p.click('#spin');await p.waitForTimeout(300);await p.click('#spin');await p.click('#reset');
await p.click('#sync');await p.click('#sync');await p.click('#in');await p.click('#reset');
await p.locator('.expand').first().click();await p.keyboard.press('Escape');
for(let i=0;i<6;i++){
 await p.locator('.codeLink').nth(i).click();await p.waitForSelector('#inside pre');
 assert.ok((await p.locator('#inside pre').innerText()).length>1000);
 await p.click('#close');
}
for(const btn of ['#brief','#about']){await p.click(btn);await p.click('#close')}
await p.click('#toggleDetails');
assert.equal(await p.locator('#dataRows tr').count(),6);
await p.setViewportSize({width:390,height:840});await p.evaluate(()=>scrollTo(0,0));await p.waitForTimeout(500);await p.screenshot({path:'mobile.png'});
assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
assert.deepEqual(errors,[]);console.log('Passed UI checks');
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
