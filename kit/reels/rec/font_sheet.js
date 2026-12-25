const c=require('@sparticuz/chromium'),pp=require('puppeteer-core');const sl=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{const b=await pp.launch({executablePath:await c.executablePath(),args:c.args,headless:true});const pg=await b.newPage();await pg.setViewport({width:390,height:760,isMobile:true,hasTouch:true});
const cd=await b.target().createCDPSession();await cd.send('Browser.setDownloadBehavior',{behavior:'allow',downloadPath:__dirname+'/sheet_dl'});
await pg.goto('http://127.0.0.1:8085/',{waitUntil:'load'});await sl(1500);const f=pg.frames().find(x=>x!==pg.mainFrame());
console.log(await f.evaluate(()=>[...document.querySelectorAll('button.pk')].map(b=>b.className+b.getAttribute('aria-pressed')+b.outerHTML.slice(0,200)).join('\n')));
console.log(await f.evaluate(()=>{const p=[...document.querySelectorAll('button.pk')];p.forEach(b=>{const on=b.getAttribute('aria-pressed')=='true'||/ on\b/.test(b.className);const want=/Latin/.test(b.textContent);if(on!=want)b.click()});return document.getElementById('pdfBtn').textContent}));
await sl(500);await f.evaluate(()=>document.getElementById('pdfBtn').click());await sl(4000);console.log(await f.evaluate(()=>document.body.innerText.slice(0,2500)));await b.close()})()
