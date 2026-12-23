// 315tools reel recorder v3 — drives the real site on a logical clock and writes clean site shots + a timeline.
// The look (phone, camera, captions, ring, cards) is drawn afterwards by compose.py, so motion is always an even 30 fps.
// usage: node record.js <scenario.json> <outdir> <dur.json>
// scenario: same format as v2, plus  scenes[].note (one smaller line of detail), outro.recap ([3 lines]),
//           clock:true (site animations run on our clock; default on for the game site)
const fs = require('fs');
const chromium = require('@sparticuz/chromium'), pp = require('puppeteer-core');
const sc = JSON.parse(fs.readFileSync(process.argv[2]));
const OUT = process.argv[3]; fs.mkdirSync(OUT + '/shots', { recursive: true });
const DUR = JSON.parse(fs.readFileSync(process.argv[4]));
const VW = 390, VH = 760, DSF = 2.5, F = 1000 / 30;
const CLOCK = sc.clock ?? /:8086/.test(sc.url);

(async () => {
  const b = await pp.launch({ executablePath: await chromium.executablePath(), args: chromium.args, headless: true });
  const pg = await b.newPage();
  await pg.setViewport({ width: VW, height: VH, deviceScaleFactor: DSF, isMobile: true, hasTouch: true });
  if (CLOCK) await pg.evaluateOnNewDocument(() => {  // main-frame rAF / timers / Date follow __step(ms) once __on
    const rp = performance.now.bind(performance), rd = Date.now.bind(Date), rr = window.requestAnimationFrame.bind(window), rt = window.setTimeout.bind(window), ct = window.clearTimeout.bind(window);
    let on = false, v = 0, d0 = 0, id = 1e6, q = [], ts = [];
    window.__clock = o => { if (o && !on) { v = rp(); d0 = rd() - v; } on = o; };
    window.__step = ms => { v += ms; const t = ts.filter(x => x.at <= v); ts = ts.filter(x => x.at > v); t.sort((a, b) => a.at - b.at).forEach(x => x.f(...x.a)); const r = q; q = []; r.forEach(x => x.f(v));
      document.getAnimations().forEach(a => { try { a.pause(); a.currentTime = (a.currentTime || 0) + ms; const e = a.effect && a.effect.getComputedTiming().endTime; if (e !== Infinity && a.currentTime >= e) a.finish(); } catch (e) {} }); };
    performance.now = () => on ? v : rp(); Date.now = () => on ? d0 + v : rd();
    window.requestAnimationFrame = f => { if (!on) return rr(f); q.push({ id: ++id, f }); return id; };
    const cr = window.cancelAnimationFrame.bind(window); window.cancelAnimationFrame = i => { q = q.filter(x => x.id !== i); cr(i); };
    window.setTimeout = (f, ms = 0, ...a) => { if (!on || typeof f !== 'function') return rt(f, ms, ...a); ts.push({ id: ++id, at: v + ms, f, a }); return id; };
    window.clearTimeout = i => { ts = ts.filter(x => x.id !== i); ct(i); };
  });
  await pg.goto(sc.url, { waitUntil: 'load' });
  await pg.waitForNetworkIdle({ idleTime: 500, timeout: 8000 }).catch(() => {});
  await pg.addStyleTag({ content: '.ad{display:none!important}html,body{scroll-behavior:auto!important}::-webkit-scrollbar{display:none}*{caret-color:transparent!important}' });
  await pg.evaluate(() => { const s = document.createElement('i'); s.id = 'rv-sub'; s.style.display = 'none'; document.body.append(s); });  // v2 scenarios poke this
  const fr = () => sc.frame === false ? pg.mainFrame() : pg.frames().find(x => x !== pg.mainFrame());

  let T = 0, rec = false, n = 0, lastBuf = null, last = null, live = true;
  const shots = [], cam = [], ring = [], touch = [], caps = [], marks = [], sfx = [];
  for (const a of sc.prep || []) await act(a);
  await pg.evaluate(() => window.scrollTo(0, 0)); await sleep(400);
  rec = true; await shot();

  // intro (compose.py draws the title; the phone waits below)
  marks.push({ i: 0, t: 500 }); T = Math.max(3000, 500 + DUR[0] * 1000 + 350);
  const introEnd = T; T += 750;
  const N = sc.scenes.length;
  for (let s = 0; s < N; s++) {
    const S = sc.scenes[s], t0 = T; caps.push({ t: T, step: s + 1, sub: S.sub, note: S.note || '' }); marks.push({ i: s + 1, t: T + 120 });
    await pause(250);
    if (CLOCK) await pg.evaluate(() => __clock(true));
    for (const a of S.actions) await act(a);
    const need = t0 + 120 + DUR[s + 1] * 1000 + 450 - T;
    if (need > 0) await (CLOCK ? run(need) : hold(need)); else await hold(250);
    offRing();
  }
  const outroStart = T;
  marks.push({ i: N + 1, t: T + 500 }); sfx.push({ k: 'air', t: T });
  T += Math.max(3400, 500 + DUR[N + 1] * 1000 + 500);
  let brandStart = null;
  if (sc.brand !== false) { brandStart = T; marks.push({ i: N + 2, t: T + 650 }); sfx.push({ k: 'ding', t: T + 350 }); T += Math.max(2800, 650 + DUR[N + 2] * 1000 + 900); }
  fs.writeFileSync(OUT + '/timeline.json', JSON.stringify({ total: T, vw: VW, vh: VH, dsf: DSF, introEnd, outroStart, brandStart, shots, cam, ring, touch, caps, marks, sfx, nScenes: N }));
  await b.close();

  // ---------- capture on the logical clock
  async function shot() {
    if (!rec) return;
    const buf = await pg.screenshot({ type: 'jpeg', quality: 93, optimizeForSpeed: true });
    if (lastBuf && buf.length === lastBuf.length && Buffer.compare(Buffer.from(buf), Buffer.from(lastBuf)) === 0) return;
    lastBuf = buf; const fn = `${OUT}/shots/${String(n++).padStart(5, '0')}.jpg`; fs.writeFileSync(fn, buf); shots.push({ t: Math.round(T), fn });
  }
  async function pause(ms) { if (!rec) return sleep(ms); T += ms; }                       // nothing on the page changes
  async function hold(ms) { if (!rec) return sleep(ms); await shot(); T += ms; }
  async function run(ms) {                                                               // page may be animating
    if (!rec) return sleep(ms);
    if (CLOCK) { for (let k = 0; k < Math.round(ms / F); k++) { await pg.evaluate(f => __step(f), F); T += F; await shot(); } return; }
    const t0 = Date.now(), T0 = T; while (Date.now() - t0 < ms) { T = T0 + (Date.now() - t0); await shot(); await sleep(15); } T = T0 + ms; await shot();
  }

  async function act(a) {
    switch (a.do) {
      case 'wait': return run(a.ms);
      case 'scroll': { offRing(); const y = await targetY(a); return smooth(y - Math.min(a.offset ?? 130, 330), Math.max(a.ms || 900, 900)); }
      case 'point': return point(a);
      case 'unpoint': return offRing();
      case 'press': return press(a);
      case 'upload': { const h = await fr().$(a.sel); await h.uploadFile(...a.files.map(f => f.replace('$SAMPLES', process.env.SAMPLES || __dirname + '/samples'))); await h.evaluate(e => e.dispatchEvent(new Event('change', { bubbles: true }))); offRing(); return settle(500); }
      case 'type': { const h = await handle({ ...a, text: undefined }); await h.evaluate(e => { e.focus({ preventScroll: true }); e.value = ''; e.dispatchEvent(new Event('input', { bubbles: true })); }); await shot();
        for (const ch of a.text) { await h.evaluate((e, ch) => { e.value += ch; e.dispatchEvent(new Event('input', { bubbles: true })); }, ch); if (rec) sfx.push({ k: 'key', t: T }); await shot(); T += rec ? 1000 / (a.cps || 9) : 0; }
        if (!a.nochange) await h.evaluate(e => e.dispatchEvent(new Event('change', { bubbles: true }))); return settle(200); }
      case 'select': { const h = await handle(a); await h.evaluate((e, v) => { e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); e.dispatchEvent(new Event('change', { bubbles: true })); }, a.value); return settle(300); }
      case 'frameEval': { const r = await fr().evaluate(a.js); if (rec) await settle(120); return r; }
      case 'mainEval': { const r = await pg.evaluate(a.js); if (rec) await settle(60); return r; }
      case 'click': { const h = await handle(a); await h.evaluate(e => e.click()); return run(a.ms ?? 200); }
      case 'draw': return draw(a);
      case 'drag': return drag(a);
      case 'waitFor': { const f = a.main ? pg.mainFrame() : fr(), t0 = Date.now(); if (a.gone) await run(700);
        const ok = () => f.evaluate((t, re, g) => { const b = document.body.innerText; return g ? !b.includes(g) : re ? new RegExp(re).test(b) : b.includes(t); }, a.text, a.re, a.gone);
        let done = false; while (Date.now() - t0 < (a.timeout || 30000)) { if (await ok()) { done = true; break; } if (CLOCK) await run(F * 3); else await sleep(100); }
        if (!done) console.error('WARN waitFor timed out', JSON.stringify(a)); return run(a.ms ?? 300); }
      case 'clickLoop': for (let k = 0; k < 12; k++) { const h = await fr().$(a.sel); if (!h) break; await h.evaluate(e => e.click()); await sleep(100); } return;
      default: throw new Error('unknown action ' + a.do);
    }
  }
  async function settle(ms) { if (!rec) return sleep(ms); if (CLOCK) return run(ms); await sleep(180); await shot(); T += ms; }  // let the page redraw, show the result

  async function point(a) {
    let r = await rect(a);
    if (rec && (r.y < 0 || r.y + Math.min(r.h, 120) > 470)) { offRing(); await smooth(r.y + await pg.evaluate(() => scrollY) - 230, 900); r = await rect(a); }  // bring it into the part Instagram does not cover
    last = { a, r }; if (!rec) return;
    if (r.y < -4 || r.y > 560) console.error('WARN target outside the safe area', a.sel, a.text || '', Math.round(r.y));
    await shot(); cam.push({ t: T, r }); touch.push({ t: T + 150, x: a.fin === 'corner' ? r.x + r.w * .9 : r.x + r.w / 2 + Math.min(r.w * .3, 90), y: a.fin === 'corner' ? r.y + r.h * .92 : r.y + r.h / 2 + Math.min(r.h * .26, 40), move: 650 });
    if (ring.length && ring[ring.length - 1].off === undefined) ring[ring.length - 1].off = T + 200;
    ring.push({ t: T + 380, r, label: a.label || '' });
    const ms = Math.max(a.ms ?? 1050, 1050); if (CLOCK) await run(ms); else T += ms;
  }
  function offRing() { if (rec && ring.length && ring[ring.length - 1].off === undefined) { ring[ring.length - 1].off = T; touch.push({ t: T, hide: true }); } }
  async function press(a = {}) {
    if (!last) throw new Error('press without point');
    if (rec) { touch.push({ t: T, tap: true }); sfx.push({ k: 'tap', t: T + 60 }); T += 200; }
    if (!a.noclick) { const h = await handle(last.a); await h.evaluate(e => e.click()); if (!a.keep) offRing(); await run(Math.max(a.ms ?? 500, 300)); }
    else await hold(a.ms ?? 350);
    if (rec && !a.keep && !a.noclick) { const r2 = await rect(last.a).catch(() => null); if (r2 && Math.abs(r2.y - last.r.y) > 30) cam.push({ t: T - 200, r: null }); }
  }
  async function draw(a) {
    const r = await rect(a); offRing(); cam.push({ t: T, r }); T += 500;
    for (const g of a.glyphs) {
      for (const st of GLYPH[g]) {
        const P = dense(st, a.step ?? 0.035).map(([x, y]) => [r.x + x * r.w, r.y + y * r.h]);
        touch.push({ t: T, x: P[0][0], y: P[0][1], move: 220 }); T += 260; await pg.mouse.move(...P[0]); await pg.mouse.down(); touch.push({ t: T, down: true });
        for (const [x, y] of P.slice(1)) { await pg.mouse.move(x, y, { steps: 2 }); touch.push({ t: T, x, y, move: F }); T += F; await shot(); }
        await pg.mouse.up(); touch.push({ t: T, down: false }); await shot();
      }
      T += 280;
      if (a.next) { const h = await handle({ sel: a.next }); await h.evaluate(e => e.click()); sfx.push({ k: 'tap', t: T }); await settle(a.nextMs ?? 450); }
    }
    touch.push({ t: T, hide: true });
  }
  async function drag(a) {
    const r = await rect(a), t = await rect({ ...a.to, main: a.to.main ?? a.main }), f = a.from || { fx: .5, fy: .5 };
    const x0 = r.x + r.w * f.fx, y0 = r.y + r.h * f.fy, x1 = t.x + t.w * a.to.fx, y1 = t.y + t.h * a.to.fy;
    await shot(); cam.push({ t: T, r: { x: Math.min(x0, x1) - 30, y: Math.min(y0, y1) - 30, w: Math.abs(x1 - x0) + 60, h: Math.abs(y1 - y0) + 60 } });
    touch.push({ t: T + 150, x: x0, y: y0, move: 650 }); ring.push({ t: T + 380, r: { x: x0 - 16, y: y0 - 16, w: 32, h: 32 }, label: a.label || '' }); T += Math.max(a.ms ?? 1100, 1100); offRing(); touch.pop();
    touch.push({ t: T, down: true }); sfx.push({ k: 'tap', t: T }); await pg.mouse.move(x0, y0); await pg.mouse.down(); T += 200;
    const n = a.steps ? a.steps * 1.6 : 42;
    for (let k = 1; k <= n; k++) { const e = k / n, q = e < .5 ? 4 * e * e * e : 1 - Math.pow(-2 * e + 2, 3) / 2, x = x0 + (x1 - x0) * q, y = y0 + (y1 - y0) * q; await pg.mouse.move(x, y, { steps: 2 }); touch.push({ t: T, x, y, move: F }); T += F; await shot(); }
    await pg.mouse.up(); touch.push({ t: T, down: false }); await settle(a.after ?? 700); touch.push({ t: T, hide: true });
  }
  async function smooth(y, ms) {
    const [s, max] = await pg.evaluate(() => [scrollY, document.documentElement.scrollHeight - innerHeight]); y = Math.max(0, Math.min(y, max)); const d = y - s;
    if (Math.abs(d) < 2) return; if (!rec) return pg.evaluate(y => scrollTo(0, y), y);
    ms = Math.min(1700, Math.max(ms, 700 + Math.abs(d) * .45)); cam.push({ t: T, r: null }); const k = Math.round(ms / F);
    for (let i = 1; i <= k; i++) { const p = i / k, e = p < .5 ? 8 * p ** 4 : 1 - Math.pow(-2 * p + 2, 4) / 2; await pg.evaluate((y, f) => { scrollTo(0, y); if (f && window.__step) __step(f); }, s + d * e, CLOCK ? F : 0); T += F; await shot(); }
    T += 120;
  }
  async function handle(a) { const f = a.main ? pg.mainFrame() : fr(); let h;
    if (a.text) h = (await f.evaluateHandle((sel, t) => [...document.querySelectorAll(sel)].filter(e => e.getClientRects().length).filter(e => e.textContent.trim().replace(/\s+/g, ' ').includes(t)).sort((x, y) => x.textContent.length - y.textContent.length)[0] || null, a.sel, a.text)).asElement();
    else h = (await f.evaluateHandle(sel => { const l = [...document.querySelectorAll(sel)]; return l.find(e => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden') || l[0] || null; }, a.sel)).asElement();
    if (!h) throw new Error('missing ' + a.sel + ' ' + (a.text || ''));
    for (let k = 0; k < (a.up || 0); k++) h = await h.evaluateHandle(e => e.parentElement);
    return h; }
  async function rect(a) {
    const h = await handle(a), r = await h.evaluate(e => { const b = e.getBoundingClientRect(); return { x: b.x, y: b.y, w: b.width, h: b.height }; });
    if (a.main || sc.frame === false) return r;
    const o = await pg.$eval(sc.frame || '#tool-frame', e => { const b = e.getBoundingClientRect(); return { x: b.x + e.clientLeft, y: b.y + e.clientTop }; });
    return { x: r.x + o.x, y: r.y + o.y, w: r.w, h: r.h };
  }
  async function targetY(a) { const r = await rect(a); return r.y + await pg.evaluate(() => scrollY); }
})().catch(e => { console.error('ERR', e); process.exit(1); });

const arc = (cx, cy, rx, ry, a0, a1, n = 24) => Array.from({ length: n + 1 }, (_, k) => { const t = (a0 + (a1 - a0) * k / n) * Math.PI / 180; return [cx + rx * Math.cos(t), cy + ry * Math.sin(t)]; });
const GLYPH = {
  A: [[[.26, .86], [.5, .14], [.74, .86]], [[.35, .6], [.65, .6]]],
  B: [[[.3, .14], [.3, .86]], [[.3, .14], ...arc(.52, .32, .2, .18, -90, 90), [.3, .5]], [[.3, .5], ...arc(.54, .68, .23, .18, -90, 90), [.3, .86]]],
  C: [arc(.52, .5, .3, .36, -40, -320)],
  H: [[[.3, .14], [.3, .86]], [[.7, .14], [.7, .86]], [[.3, .5], [.7, .5]]],
  i: [[[.5, .42], [.5, .86]], [[.5, .26], [.5, .28]]],
  sig: [
    [[.25, .24], [.25, .62], ...arc(.19, .62, .06, .1, 0, 170, 10)],
    Array.from({ length: 60 }, (_, k) => { const t = k / 59; return [.36 + .46 * t + .035 * Math.cos(2 * Math.PI * 4 * t + Math.PI), .56 - .2 * Math.abs(Math.sin(Math.PI * 4 * t)) * (1 - .3 * t)]; }),
    [[.12, .84], [.35, .80], [.6, .78], [.88, .72]],
  ],
};
function dense(pts, d) { const o = [pts[0]]; for (let k = 1; k < pts.length; k++) { const [a, b] = [pts[k - 1], pts[k]], L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(L / d)); for (let j = 1; j <= n; j++) o.push([a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n]); } return o; }
function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }
