"""Demo files for image-bgremove / image-heic. usage: python3 make_product_samples.py [samples]  (run after make_samples.py)
needs: python3 -m pip install --break-system-packages pillow-heif
-> product-mug.jpg (drawn mug on a desk) + IMG_0412~0414.heic (from photo-lake/desert/night.jpg)"""
import random, sys
import numpy as np, pillow_heif
from PIL import Image, ImageDraw, ImageFilter
D = sys.argv[1] if len(sys.argv) > 1 else 'samples'
pillow_heif.register_heif_opener()
for n, f in zip((412, 413, 414), ('lake', 'desert', 'night')):
    Image.open(f'{D}/photo-{f}.jpg').convert('RGB').save(f'{D}/IMG_0{n}.heic', quality=90)
random.seed(4); np.random.seed(4)
W, H, S = 1600, 1200, 2
a = np.zeros((H, W, 3), float)
for y in range(H):
    a[y] = np.array([196, 208, 206]) * (1 - .18 * y / H) if y < 700 else np.array([176, 128, 86]) * (1.05 - .25 * (y - 700) / 500)
im = Image.fromarray(a.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im)
for k in range(60):
    y = random.randint(705, 1195); c = random.randint(-14, 8)
    d.line([(0, y), (W, y + random.randint(-8, 8))], fill=(166 + c, 118 + c, 78 + c), width=random.randint(1, 3))
d.ellipse([80, 120, 420, 640], fill=(120, 150, 120)); d.rectangle([200, 560, 310, 720], fill=(214, 200, 180)); d.rectangle([1280, 180, 1540, 700], fill=(226, 214, 190))
im = im.filter(ImageFilter.GaussianBlur(14))
sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).ellipse([520, 940, 1230, 1060], fill=150); sh = sh.filter(ImageFilter.GaussianBlur(26))
im = Image.composite(Image.new('RGB', (W, H), (70, 45, 28)), im, sh)
R = lambda b: [v * S for v in b]
m = Image.new('RGBA', (W * S, H * S), 0); d = ImageDraw.Draw(m)
d.ellipse(R([960, 470, 1230, 860]), fill=(190, 62, 44, 255)); d.ellipse(R([1010, 530, 1170, 800]), fill=(0, 0, 0, 0))
body = Image.new('L', (W * S, H * S), 0); b = ImageDraw.Draw(body)
b.rounded_rectangle(R([560, 400, 1060, 1000]), radius=90 * S, fill=255); b.rectangle(R([560, 380, 1060, 600]), fill=255); b.ellipse(R([560, 320, 1060, 440]), fill=255)
xx = ((np.linspace(0, 1, W * S) * W - 560) / 500).clip(0, 1); s = .62 + .55 * np.exp(-((xx - .3) / .22) ** 2) - .12 * xx
g = np.zeros((H * S, W * S, 4), 'uint8')
for i, c in enumerate((214, 72, 50)): g[..., i] = (c * s).clip(0, 255).astype('uint8')
g[..., 3] = np.array(body); m.alpha_composite(Image.fromarray(g)); d = ImageDraw.Draw(m)
d.ellipse(R([560, 320, 1060, 440]), fill=(236, 120, 96, 255)); d.ellipse(R([584, 334, 1036, 428]), fill=(96, 40, 30, 255)); d.ellipse(R([600, 352, 1020, 426]), fill=(74, 44, 28, 255))
im = im.convert('RGBA'); im.alpha_composite(m.resize((W, H), Image.LANCZOS))
n = np.array(im.convert('RGB')).astype(float) + np.random.normal(0, 2.5, (H, W, 1))
Image.fromarray(n.clip(0, 255).astype('uint8')).save(f'{D}/product-mug.jpg', quality=93)
