// usage: node try.js <url> <steps.json>  steps: {m:js}|{t:js}|{up:sel,files:[]}|{w:ms}|{shot:path,full?}|{txt:sel,main?}
const c=require('@sparticuz/chromium'),pp=require('puppeteer-core'),fs=require('fs');const sl=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{const [url,sf]=process.argv.slice(2);const steps=JSON.parse(fs.readFileSync(sf));const b=await pp.launch({executablePath:await c.executablePath(),args:c.args,headless:true});
const pg=await b.newPage();await pg.setViewport({width:390,height:693,deviceScaleFactor:1,isMobile:true,hasTouch:true});
pg.on('pageerror',e=>console.log('PAGEERR',e.message));pg.on('console',m=>{if(m.type()=='error'&&!/ERR_|Failed to load/.test(m.text()))console.log('CONSOLE',m.text().slice(0,200))});
await pg.goto(url,{waitUntil:'load'});await sl(1500);
const fr=()=>pg.frames().find(f=>f!==pg.mainFrame()&&f.url().startsWith('about:srcdoc'))||pg.mainFrame();
for(const s of steps){try{
 if(s.m)console.log('m>',JSON.stringify(await pg.evaluate(s.m)));
 else if(s.t)console.log('t>',JSON.stringify(await fr().evaluate(s.t)));
 else if(s.up){const h=await fr().$(s.up);await h.uploadFile(...s.files.map(f=>__dirname+'/samples/'+f));await h.evaluate(e=>e.dispatchEvent(new Event('change',{bubbles:true})))}
 else if(s.w)await sl(s.w);
 else if(s.shot)await pg.screenshot({path:s.shot,fullPage:!!s.full});
 else if(s.ctl){const f=s.main?pg.mainFrame():fr();console.log((await f.evaluate(()=>[...document.querySelectorAll('button,input,select,textarea,label,canvas,a.tab,summary')].filter(e=>e.offsetParent).map(e=>`${e.tagName.toLowerCase()}${e.id?'#'+e.id:''}${typeof e.className=='string'&&e.className?'.'+e.className.trim().split(/\s+/).slice(0,2).join('.'):''}${e.tagName=='INPUT'?'['+e.type+']='+e.value:''} ${(e.textContent||e.placeholder||'').trim().replace(/\s+/g,' ').slice(0,40)}`))).join('\n'))}
}catch(e){console.log('STEPERR',JSON.stringify(s).slice(0,80),e.message)}}
await b.close()})().catch(e=>console.log('ERR',e.message))
