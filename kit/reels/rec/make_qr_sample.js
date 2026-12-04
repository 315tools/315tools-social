// usage: node make_qr_sample.js [url] [out.png] — saves a QR code drawn by the local qr site (for scn/qr-scan.json). needs serve.py running
const c=require('@sparticuz/chromium'),pp=require('puppeteer-core'),fs=require('fs');
(async()=>{const b=await pp.launch({executablePath:await c.executablePath(),args:c.args,headless:true});
const pg=await b.newPage();await pg.goto('http://127.0.0.1:8087/',{waitUntil:'networkidle0'});
const f=await (await pg.$('#tool-frame')).contentFrame();
await f.evaluate(u=>{const i=document.getElementById('f-url');i.value=u;i.dispatchEvent(new Event('input',{bubbles:true}))},process.argv[2]||'https://bluepeak.example/menu');
await new Promise(r=>setTimeout(r,800));
const d=await f.evaluate(()=>document.getElementById('qr-canvas').toDataURL('image/png'));
fs.writeFileSync(process.argv[3]||'samples/qr-menu.png',Buffer.from(d.split(',')[1],'base64'));await b.close()})().catch(e=>console.log('ERR',e.message))
