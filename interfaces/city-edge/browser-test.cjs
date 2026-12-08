const { chromium } = require('playwright');
const assert = require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try{
 const context=await browser.newContext({acceptDownloads:true});
 const page=await context.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));
 const url='http://localhost:8765/interfaces/city-edge/';
 await page.goto(url);await page.locator('#run').click();await page.waitForFunction(()=>document.querySelector('#pass').textContent==='PASS');
 assert.match(await page.locator('#aggregate').innerText(),/120[,. ]?000[,. ]?000/);
 await page.selectOption('#filter','quartic');await page.locator('#run').click();await page.waitForFunction(()=>!document.querySelector('#run').disabled&&document.querySelector('#pass').textContent==='PASS');
 const download=page.waitForEvent('download');await page.locator('#export').click();const file=await download;const fs=require('node:fs');const {record,sha256}=JSON.parse(fs.readFileSync(await file.path(),'utf8'));assert.equal(record.filter,'quartic');assert.equal(record.protectedState.length,47);assert.equal(record.pass,true);assert.equal(require('node:crypto').createHash('sha256').update(JSON.stringify(record)).digest('hex'),sha256);
 const other=await context.newPage();await other.goto(url);await page.locator('#broadcast').click();await other.waitForFunction(()=>document.querySelector('#received').textContent.includes('Received 47-coordinate'));
 await page.locator('#offer').click();await page.waitForFunction(()=>document.querySelector('#out').value.length>0);await other.fill('#in',await page.inputValue('#out'));await other.locator('#answer').click();await other.waitForFunction(()=>document.querySelector('#out').value.length>0);await page.fill('#in',await other.inputValue('#out'));await page.locator('#connect').click();await page.waitForFunction(()=>!document.querySelector('#send').disabled,{},{timeout:20000});await page.locator('#send').click();
 await page.evaluate(()=>navigator.serviceWorker.ready);await context.setOffline(true);await page.reload();await page.locator('#run').click();await page.waitForFunction(()=>document.querySelector('#pass').textContent==='PASS');
 assert.deepEqual(errors,[]);console.log('PASS: both filters, receipt hash, BroadcastChannel, direct RTC connection, offline reload and execution');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
