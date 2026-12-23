"""315tools reel composer v3 — turns record.js output (clean site shots + timeline) into the finished reel.
usage: python3 compose.py <scenario.json> <recdir> <vodir> <out.mp4> [--stills t1,t2,...]   (stills: only write PNGs at those seconds)
Also writes <out>.cover.jpg (1080x1920, title readable inside the 3:4 grid crop)."""
import bisect, json, math, os, re, subprocess, sys
import cairocffi as cairo, cv2, numpy as np, soundfile as sf
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
sc = json.load(open(sys.argv[1])); rec, vo, dst = sys.argv[2:5]
tl = json.load(open(rec + '/timeline.json')); total = tl['total']
W, H, FPS = 1080, 1920, 30
NAVY, AMBER, PAPER, SOFT, DIM = (27, 43, 75), (245, 165, 36), (246, 244, 239), (185, 196, 217), (74, 92, 130)
SX, SW, PTOP, BAR = 140, 800, 560, 92            # phone screen left/width, phone top, address-bar height
STOP = PTOP + 14 + BAR                           # site content starts here
S0 = SW / tl['vw']; KX = tl['dsf']

# ---------- text sprites
def font(w, size, _c={}):
    p = f'{D}/fonts/n{w}.ttf'
    if not os.path.exists(p):
        os.makedirs(D + '/fonts', exist_ok=True); f = TTFont(f'{D}/package/files/noto-sans-latin-{w}-normal.woff'); f.flavor = None; f.save(p)
    k = (w, size)
    if k not in _c: _c[k] = (ImageFont.truetype(p, size), set(TTFont(p).getBestCmap()), ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if w > 500 else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(size * .92)))
    return _c[k]
def runs(s, f):                                  # split into runs the brand font has / has not (→ ✓ …)
    out = []
    for ch in s.replace('\u2011', '-'):
        ok = ord(ch) in f[1]
        if out and out[-1][1] == ok: out[-1][0] += ch
        else: out.append([ch, ok])
    return out
def width(s, f): return sum((f[0] if ok else f[2]).getlength(t) for t, ok in runs(s, f))
def surf(im):
    a = np.asarray(im.convert('RGBA')).astype(np.uint16); al = a[..., 3:4]; rgb = a[..., :3] * al // 255
    b = np.ascontiguousarray(np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0], al[..., 0]]).astype(np.uint8))
    s = cairo.ImageSurface.create_for_data(memoryview(b.reshape(-1)), cairo.FORMAT_ARGB32, b.shape[1], b.shape[0]); s._keep = b; return s
def parse(html):                                 # '<em>x</em> y<br>z' -> [[(word, hi)...] per line]
    html = html.replace('&amp;', '&').replace('&lt;', '<=').replace('\u00a0', ' ')
    lines = []
    for ln in re.split(r'<br\s*/?>', html):
        hi, toks = False, []
        for part in re.split(r'(</?em>)', ln):
            if part == '<em>': hi = True
            elif part == '</em>': hi = False
            else: toks += [(w, hi) for w in re.findall(r'\S+|\s+', part)]
        lines.append(toks)
    return lines
def wrap(lines, f, maxw):
    out = []
    for toks in lines:
        cur, cw = [], 0
        for w, hi in toks:
            ww = width(w, f)
            if cur and not w.isspace() and cw + ww > maxw: out.append(cur); cur, cw = [], 0
            if w.isspace() and not cur: continue
            cur.append((w, hi)); cw += ww
        out.append(cur)
    return [l for l in out if l]
def line_img(toks, f, size, col, hi=AMBER, track=0):
    w = int(sum(width(t, f) + track * len(t) for t, _ in toks)) + 8; im = Image.new('RGBA', (max(w, 1), int(size * 1.5))); d = ImageDraw.Draw(im); x = 2
    for t, h in toks:
        for r, ok in runs(t, f):
            ff = f[0] if ok else f[2]
            for piece in (r if track else [r]):
                d.text((x, int(size * 1.1)), piece, font=ff, fill=hi if h else col, anchor='ls'); x += ff.getlength(piece) + track
    return im
def block(html, w, size, maxw, col, maxlines, minsize):
    """list of (surface, width) lines, shrinking until it fits; never leaves one short word alone on the last line"""
    while True:
        f = font(w, size); L = wrap(parse(html), f, maxw)
        if len(L) <= maxlines or size <= minsize: break
        size -= 2
    if len(L) > 1 and '<br' not in html:
        m = maxw
        while m > maxw * .55:
            L2 = wrap(parse(html), f, m - 20)
            if len(L2) != len(L): break
            L, m = L2, m - 20
    return [(surf(line_img(l, f, size, col)), sum(width(t, f) for t, _ in l)) for l in L], size
def one(s, w, size, col, track=0):
    f = font(w, size); return surf(line_img([(s, False)], f, size, col, track=track)), width(s, f) + track * len(s)

# ---------- helpers
cl = lambda x, a=0., b=1.: max(a, min(b, x))
eo = lambda x: 1 - (1 - cl(x)) ** 4                                   # ease out
eio = lambda x: (lambda x: 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2)(cl(x))
col = lambda c, a=1: (c[0] / 255, c[1] / 255, c[2] / 255, a)
def rr(c, x, y, w, h, r):
    r = max(0, min(r, w / 2, h / 2)); c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2); c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
def put(c, s, x, y, a=1):
    if a > .004: c.set_source_surface(s, round(x), round(y)); c.paint_with_alpha(min(a, 1))

# ---------- background and phone (drawn once)
def make_bg():
    y, x = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32); y /= H / 4; x /= W / 4
    top, bot = np.array([34, 54, 95], np.float32), np.array([15, 24, 45], np.float32)
    g = top + (bot - top) * np.clip(y * 1.05, 0, 1)[..., None]
    for cx, cy, r, c, k in ((.95, .02, .75, (72, 112, 190), .30), (-.1, .7, .7, (60, 98, 175), .18)):
        d = np.exp(-(((x - cx) ** 2 + ((y - cy) * 16 / 9) ** 2) / (r * r / 2.2)))[..., None]; g = g * (1 - d * k) + np.array(c, np.float32) * d * k
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC) + np.random.default_rng(1).uniform(-.9, .9, (H, W, 1)).astype(np.float32)
    g = np.clip(g, 0, 255).astype(np.uint8); return np.dstack([g[..., 2], g[..., 1], g[..., 0], np.full((H, W), 255, np.uint8)])
BG = make_bg()
def make_phone():
    h = H - PTOP + 80; s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, h); c = cairo.Context(s); m = 40
    sh = np.zeros((h // 4, W // 4), np.uint8); cv2.rectangle(sh, ((SX - 14) // 4, m // 4 + 6), ((SX + SW + 14) // 4, h // 4), 150, -1); sh = cv2.resize(cv2.GaussianBlur(sh, (0, 0), 9), (W, h))
    b = np.zeros((h, W, 4), np.uint8); b[..., 3] = sh; put(c, surf(Image.fromarray(np.dstack([b[..., :3], b[..., 3]]), 'RGBA')), 0, 0)
    rr(c, SX - 14, m, SW + 28, h + 200, 66); c.set_source_rgba(*col((9, 14, 26))); c.fill_preserve(); c.set_source_rgba(1, 1, 1, .22); c.set_line_width(2); c.stroke()
    rr(c, SX, m + 14, SW, h + 200, 54); c.set_source_rgba(*col(PAPER)); c.fill()
    rr(c, SX + 34, m + 28, SW - 68, 62, 31); c.set_source_rgba(*col((229, 225, 215))); c.fill()
    t, w = one(sc['intro']['url'], 600, 31, NAVY); x = W / 2 - w / 2 + 16; put(c, t, x, m + 28 + 14)
    c.set_source_rgba(*col(NAVY)); rr(c, x - 32, m + 55, 20, 17, 4); c.fill(); c.set_line_width(3.2); c.arc(x - 22, m + 55, 6.5, math.pi, 0); c.stroke()
    c.set_source_rgba(*col(NAVY, .12)); c.rectangle(SX, m + 14 + BAR - 1.5, SW, 1.5); c.fill(); return s, m
PHONE, PM = make_phone()

# ---------- site picture
st = [s['t'] for s in tl['shots']]
def load(i, _c={}):
    if i not in _c:
        if len(_c) > 6: _c.pop(next(iter(_c)))
        _c[i] = cv2.cvtColor(cv2.imread(tl['shots'][i]['fn']), cv2.COLOR_BGR2BGRA)
    return _c[i]
def cam_target(r):
    if not r: return 1., 0., 0.
    z = cl(.9 * tl['vw'] / (r['w'] + 24), 1, 1.24); sc_ = S0 * z; vis = (H - STOP) / sc_
    oy = cl(r['y'] + min(r['h'], 300) / 2 - 350 / sc_, 0, max(0, tl['vh'] - vis)); ox = cl(r['x'] + r['w'] / 2 - tl['vw'] / z / 2, 0, tl['vw'] - tl['vw'] / z); return z, ox, oy
CAM = [(0, 1., (1., 0., 0.), (1., 0., 0.))]
def cam_at(t):
    k = max(i for i, c in enumerate(CAM) if c[0] <= t); t0, d, a, b = CAM[k]; e = eio((t - t0) / d); return tuple(p + (q - p) * e for p, q in zip(a, b))
for c_ in tl['cam']:
    a = cam_at(c_['t']); b = cam_target(c_['r'])
    if max(abs(p - q) for p, q in zip(a, b)) > 1e-3: CAM.append((c_['t'], 800., a, b))
def site(t, cam):
    i = max(0, bisect.bisect_right(st, t) - 1); z, ox, oy = cam; k = S0 * z / KX
    M = np.float32([[k, 0, -ox * S0 * z], [0, k, -oy * S0 * z]])
    f = lambda j: cv2.warpAffine(load(j), M, (SW, H - STOP), flags=cv2.INTER_LINEAR if k > .9 else cv2.INTER_AREA if False else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if i and st[i] - st[i - 1] >= 70 and t - st[i] < 120: e = (t - st[i]) / 120; return cv2.addWeighted(f(i), e, f(i - 1), 1 - e, 0)
    return f(i)

# ---------- touch dot
def touch_at(t):
    p = [300., 620.]; a = 0.; vis_t = None; hide_t = None; tap = None; down = False
    for e in tl['touch']:
        if e['t'] > t: break
        if e.get('hide'): hide_t = e['t'] if vis_t is not None else hide_t; vis_t = None
        elif e.get('tap'): tap = e['t']
        elif 'down' in e: down = e['down']
        else:
            q = eio((t - e['t']) / e['move']) if e['move'] > 60 else cl((t - e['t']) / e['move']); p = [p[0] + (e['x'] - p[0]) * q, p[1] + (e['y'] - p[1]) * q]
            if vis_t is None: vis_t = e['t']; 
    a = cl((t - vis_t) / 220) if vis_t is not None else (1 - cl((t - hide_t) / 260) if hide_t is not None else 0)
    return p, a, tap, down

# ---------- captions, cards (pre-rendered)
CAPS = [(block(c['sub'], 700, 62, 900, PAPER, 2, 46), block(c['note'], 400, 35, 880, SOFT, 2, 30) if c['note'] else None) for c in tl['caps']]
INTRO = sc['intro']; OUT = sc['outro']
kick, kw = one(INTRO['kicker'].upper(), 700, 32, AMBER, track=4)
title, tsize = block(INTRO['title'], 700, 104, 880, PAPER, 4, 76)
isub, _ = block(INTRO.get('sub', ''), 400, 41, 860, SOFT, 2, 34)
def wordmark(size): a, wa = one('315', 800, size, PAPER); b, wb = one('tools', 800, size, AMBER); return a, wa, b, wb
lg = wordmark(50); LG = wordmark(168)
otitle, osize = block(OUT['title'], 700, 82, 880, PAPER, 3, 62)
points = OUT.get('recap') or OUT['chips']; opts = [block(p, 600, 43, 740, PAPER, 2, 36) for p in points]
chips, chw = one('  ·  '.join(OUT['chips']), 500, 34, SOFT) if OUT.get('recap') else (None, 0)
ourl, ouw = one(OUT['url'], 700, 44, NAVY); bio, bw = one('Link in bio', 600, 36, SOFT)
say = [one(w, 600, 40, PAPER) for w in ('three', 'one', 'five', 'tools')]; tag, tagw = one('Free tools that work right on your device', 400, 36, SOFT); dom, domw = one('315tools.com', 700, 48, AMBER)
def fade(c, s, x, y, t, t0, out=1, dy=26, dur=620): e = eo((t - t0) / dur); put(c, s, x, y + dy * (1 - e), cl((t - t0) / (dur * .7)) * out)

RINGS = tl['ring']; PILL = [one(r['label'], 600, 34, NAVY) if r['label'] else None for r in RINGS]
def frame(t):
    buf = BG.copy(); s = cairo.ImageSurface.create_for_data(memoryview(buf.reshape(-1)), cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    ie, os_, bs = tl['introEnd'], tl['outroStart'], tl['brandStart'] or total + 9e9
    rise = eio((t - ie + 150) / 1000); drop = eio((t - os_) / 900); off = 690 * (1 - rise) + 1420 * drop + 160 * (1 - eo((t - 100) / 1100)) * (1 - rise)
    top = STOP + off
    if top - BAR - 60 < H:
        put(c, PHONE, 0, PTOP - PM + off); s.flush(); cam = cam_at(t); y0 = int(round(top))
        if y0 < H: buf[y0:H, SX:SX + SW] = site(t, cam)[:H - y0]
        s.mark_dirty(); z, ox, oy = cam; X = lambda x: SX + (x - ox) * S0 * z; Y = lambda y: top + (y - oy) * S0 * z
        if off > 300: c.save(); g = cairo.LinearGradient(0, 1500, 0, H); g.add_color_stop_rgba(0, 15 / 255, 24 / 255, 45 / 255, 0); g.add_color_stop_rgba(1, 15 / 255, 24 / 255, 45 / 255, .55 * cl((off - 300) / 300)); c.set_source(g); c.rectangle(0, 1500, W, 420); c.fill(); c.restore()
        c.save(); c.rectangle(SX, top, SW, H); c.clip()
        for r, pill in zip(RINGS, PILL):
            o = r.get('off', total); a = cl((t - r['t']) / 320) * (1 - cl((t - o) / 260))
            if t < r['t'] or a <= 0: continue
            pad = 8 + 20 * (1 - eo((t - r['t']) / 520)); q = r['r']; x0, x1 = max(X(q['x']) - pad, SX + 5), min(X(q['x'] + q['w']) + pad, SX + SW - 5); y0_, y1 = max(Y(q['y']) - pad, top + 5), min(Y(q['y'] + q['h']) + pad, H + 40); rad = min(24, (y1 - y0_) / 2)
            c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.rectangle(SX, top, SW, H); rr(c, x0, y0_, x1 - x0, y1 - y0_, rad); c.set_source_rgba(*col((13, 21, 40), .30 * a)); c.fill(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
            br = .5 + .5 * math.sin((t - r['t']) / 1000 * 2 * math.pi * .7)
            for lw, al in ((22 + 8 * br, .10), (13, .16), (5, 1)): rr(c, x0, y0_, x1 - x0, y1 - y0_, rad); c.set_source_rgba(*col(AMBER, al * a)); c.set_line_width(lw); c.stroke()
            if pill:
                ps, pw = pill; w, h = pw + 52, 66; e = eo((t - r['t'] - 120) / 460); pa = cl((t - r['t'] - 120) / 260) * a; cx = (x0 + x1) / 2; px = cl(cx - w / 2, SX + 14, SX + SW - 14 - w); up = y0_ - h - 24 > top + 8; py = (y0_ - h - 24 - 0 + 12 * (1 - e)) if up else (y1 + 24 - 12 * (1 - e))
                if not up and py + h > 1600: py = max(top + 12, y0_ + 14)
                c.set_source_rgba(0, 0, 0, .16 * pa); rr(c, px, py + 7, w, h, 33); c.fill(); c.set_source_rgba(*col(AMBER, pa)); rr(c, px, py, w, h, 33); c.fill()
                ax = cl(cx, px + 34, px + w - 34); c.move_to(ax - 13, py + h - 1 if up else py + 1); c.line_to(ax + 13, py + h - 1 if up else py + 1); c.line_to(ax, py + h + 13 if up else py - 13); c.close_path(); c.fill()
                put(c, ps, px + 24, py + 7, pa)
        p, a, tap, down = touch_at(t)
        if a > 0:
            x, y = X(p[0]), Y(p[1]); k = 1.
            if tap is not None and t - tap < 900:
                u = (t - tap) / 900; k = 1 - .24 * math.sin(math.pi * cl((t - tap) / 280)); c.set_source_rgba(*col(AMBER, .55 * (1 - eo(u)))); c.set_line_width(7 * (1 - u) + 1); c.arc(x, y, 34 + 78 * eo(u), 0, 7); c.stroke()
            if down: k = .8
            for rad, al in ((44, .05), (40, .07)): c.set_source_rgba(0, 0, 0, al * a); c.arc(x, y + 4, rad * k, 0, 7); c.fill()
            c.set_source_rgba(*col(NAVY, .42 * a)); c.arc(x, y, 33 * k, 0, 7); c.fill_preserve(); c.set_source_rgba(1, 1, 1, .95 * a); c.set_line_width(5); c.stroke()
        c.restore()
    # intro
    if t < ie + 500:
        o = 1 - cl((t - ie + 200) / 420); up = -70 * eio((t - ie + 200) / 620)
        put(c, lg[0], 98, 262 + up, o * cl(t / 400)); put(c, lg[2], 98 + lg[1], 262 + up, o * cl(t / 400))
        y = 432 + up; fade(c, kick, 98, y, t, 60, o); y += 62; lh = tsize * 1.14
        for i, (ls, _) in enumerate(title): fade(c, ls, 96, y + i * lh, t, 120 + i * 110, o, 40)
        y += len(title) * lh + 42; e = eo((t - 260 - len(title) * 110) / 700); c.set_source_rgba(*col(AMBER, o * cl(e * 3))); rr(c, 100, y, 96 * e, 8, 4); c.fill(); y += 34
        for i, (ls, _) in enumerate(isub): fade(c, ls, 98, y + i * 56, t, 420 + len(title) * 110 + i * 90, o)
    # steps
    n = tl['nScenes']; ho = 1 - cl((t - os_) / 350)
    if t > ie and ho > 0:
        a = cl((t - ie - 250) / 400) * ho; cur = max([i for i, q in enumerate(tl['caps']) if q['t'] <= t], default=-1); gw, gap = 116, 14; x = W / 2 - (n * gw + (n - 1) * gap) / 2
        for i in range(n):
            q0 = tl['caps'][i]['t']; q1 = tl['caps'][i + 1]['t'] if i + 1 < n else os_; f = cl((t - q0) / (q1 - q0)); c.set_source_rgba(*col(PAPER, .20 * a)); rr(c, x, 226, gw, 8, 4); c.fill()
            if f > 0: c.set_source_rgba(*col(AMBER, a)); rr(c, x, 226, max(8, gw * f), 8, 4); c.fill()
            x += gw + gap
        for i, (head, note) in enumerate(CAPS):
            q0 = tl['caps'][i]['t'] + (120 if i else 260); q1 = tl['caps'][i + 1]['t'] if i + 1 < n else os_ + 1e9
            if t < q0 or t > q1 + 260: continue
            o = (1 - cl((t - q1) / 220)) * ho; hs = head[1]; lh = hs * 1.18; tot = len(head[0]) * lh + (18 + len(note[0]) * note[1] * 1.36 if note else 0); y = 262 + max(0, (270 - tot) / 2) - 16 * eio((t - q1) / 260)
            for j, (ls, w) in enumerate(head[0]): fade(c, ls, W / 2 - w / 2, y + j * lh, t, q0 + j * 80, o, 22, 520)
            y += len(head[0]) * lh + 18
            if note:
                for j, (ls, w) in enumerate(note[0]): fade(c, ls, W / 2 - w / 2, y + j * note[1] * 1.36, t, q0 + 200 + j * 80, o, 18, 520)
    # outro
    if os_ < t < bs + 500:
        o = 1 - cl((t - bs) / 400); u = t - os_ - 300; up = -50 * eio((t - bs) / 450)
        put(c, lg[0], 98, 380 + up, o * cl(u / 400)); put(c, lg[2], 98 + lg[1], 380 + up, o * cl(u / 400)); y = 520 + up; lh = osize * 1.16
        for i, (ls, _) in enumerate(otitle): fade(c, ls, 96, y + i * lh, u, i * 100, o, 36)
        y += len(otitle) * lh + 56; q = 260
        for ls, sz in opts:
            hh = len(ls) * sz * 1.32; e = eo((u - q) / 560); a = cl((u - q) / 360) * o; cy = y + hh / 2 + 6; c.set_source_rgba(*col(AMBER, a)); c.arc(126, cy, 27 * (.6 + .4 * e), 0, 7); c.fill()
            c.set_source_rgba(*col(NAVY, a)); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.move_to(114, cy + 1); c.line_to(123, cy + 10); c.line_to(139, cy - 9); c.stroke()
            for j, (l, _) in enumerate(ls): fade(c, l, 180, y + j * sz * 1.32, u, q, o, 20)
            y += hh + 34; q += 230
        if chips: fade(c, chips, 98, y + 10, u, q, o); y += 74; q += 160
        y += 44; e = eo((u - q) / 600); a = cl((u - q) / 380) * o; c.set_source_rgba(*col(AMBER, a)); rr(c, 98, y + 24 * (1 - e), ouw + 92, 100, 50); c.fill(); put(c, ourl, 142, y + 19 + 24 * (1 - e), a); fade(c, bio, 98 + ouw + 92 + 34, y + 23, u, q + 200, o)
    # brand
    if t > bs:
        u = t - bs - 250; tw = LG[1] + LG[3]; x = W / 2 - tw / 2; e = eo(u / 900); a = cl(u / 500); g = cairo.RadialGradient(W / 2, 820, 20, W / 2, 820, 620); g.add_color_stop_rgba(0, *col(AMBER, .13 * a)); g.add_color_stop_rgba(1, *col(AMBER, 0)); c.set_source(g); c.rectangle(0, 200, W, 1300); c.fill()
        put(c, LG[0], x, 700 + 40 * (1 - e), a); e2 = eo((u - 160) / 900); put(c, LG[2], x + LG[1] - 2, 700 + 40 * (1 - e2), cl((u - 160) / 500))
        e = eo((u - 420) / 800); c.set_source_rgba(*col(AMBER, cl(e * 3))); rr(c, W / 2 - 200 * e, 948, 400 * e, 9, 4.5); c.fill()
        gap = 46; tw = sum(w for _, w in say) + gap * 3; x = W / 2 - tw / 2
        for i, (ls, w) in enumerate(say): fade(c, ls, x, 1000, u, 520 + i * 230, 1, 18); x += w + gap
        fade(c, tag, W / 2 - tagw / 2, 1110, u, 1300); fade(c, dom, W / 2 - domw / 2, 1190, u, 1450)
    s.flush(); return buf

def cover(path): cv2.imwrite(path, frame(tl['introEnd'] - 260)[..., :3], [cv2.IMWRITE_JPEG_QUALITY, 92])
if '--stills' in sys.argv:
    for x in sys.argv[sys.argv.index('--stills') + 1].split(','): cv2.imwrite(f'{dst}.{x}.png', frame(float(x) * 1000)[..., :3])
    cover(dst + '.cover.jpg'); sys.exit()

# ---------- sound: voice + quiet taps + a very soft pad (scenario "music": false turns it off)
SR = 48000; N = int((total / 1000 + .1) * SR); vox = np.zeros(N); fx = np.zeros(N); T_ = lambda d: np.arange(int(d * SR)) / SR
def add(b, sig, ms, g=1.): i = int(ms / 1000 * SR); n = min(len(sig), N - i); b[i:i + n] += sig[:n] * g if n > 0 else 0
for m in tl['marks']: a, sr = sf.read(f"{vo}/{m['i']}.wav"); add(vox, np.interp(np.arange(0, len(a), sr / SR), np.arange(len(a)), a), m['t'])
vox *= .8 / (np.abs(vox).max() or 1)
x = T_(.12); tap = np.sin(2 * np.pi * (620 - 1500 * x) * x) * np.exp(-x * 60) * np.minimum(1, x * 900)
x = T_(.025); key = np.sin(2 * np.pi * 1500 * x) * np.exp(-x * 210) * np.minimum(1, x * 1500)
x = T_(1.6); ding = sum(np.sin(2 * np.pi * f * x) * g for f, g in ((659.3, .5), (987.8, .3), (1318.5, .12))) * np.exp(-x * 2.6) * np.minimum(1, x * 200)
x = T_(.9); air = np.convolve(np.random.default_rng(3).standard_normal(len(x)), np.ones(24) / 24, 'same') * np.sin(np.pi * x / .9) ** 2
for s in tl['sfx']: q, g = {'tap': (tap, .16), 'key': (key, .025), 'ding': (ding, .10), 'air': (air, .10)}[s['k']]; add(fx, q, s['t'], g)
add(fx, air, tl['introEnd'] - 150, .10)
pad = np.zeros(N)
if sc.get('music', True) is not False:
    ch = [(130.8, 196.0, 246.9, 329.6), (110.0, 164.8, 220.0, 261.6), (87.3, 174.6, 220.0, 329.6), (98.0, 146.8, 246.9, 293.7)]; L = 4.0; k = 0
    while k * L * 1000 < total:
        x = T_(L + 1.6); env = np.minimum(1, x / 1.4) * np.minimum(1, (L + 1.6 - x) / 1.6)
        add(pad, sum((np.sin(2 * np.pi * f * x) + .5 * np.sin(2 * np.pi * f * 1.003 * x) + .18 * np.sin(4 * np.pi * f * x)) / (1 + i * .35) for i, f in enumerate(ch[k % 4])) * env, k * L * 1000); k += 1
    pad *= .06 / (np.sqrt(np.mean(pad ** 2)) or 1); q = np.arange(N) / SR; pad *= np.minimum(1, q / 1.2) * np.clip((total / 1000 - q) / 1.6, 0, 1)
    e = np.convolve(np.abs(vox)[::480], np.ones(40) / 40, 'same'); pad *= 1 - .45 * np.clip(np.interp(np.arange(N), np.arange(len(e)) * 480, e) / .06, 0, 1)
wav = rec + '/audio.wav'; sf.write(wav, np.clip(vox + fx + pad, -1, 1), SR)
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav, '-vf', 'format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-maxrate', '2500k', '-bufsize', '6000k',
    '-profile:v', 'high', '-af', 'loudnorm=I=-15:TP=-1.5', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', '-t', f'{total / 1000:.2f}', dst], stdin=subprocess.PIPE)
for i in range(int(total / 1000 * FPS)): p.stdin.write(frame(i * 1000 / FPS).tobytes())
p.stdin.close(); assert p.wait() == 0
cover(re.sub(r'\.mp4$', '', dst) + '.cover.jpg'); print('ok', round(total / 1000, 1), 's ->', dst)
