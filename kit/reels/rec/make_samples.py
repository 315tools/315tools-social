"""Make demo files for 315tools reels. usage: python3 make_samples.py <rec dir>  (needs package/files/noto-sans-latin-800-normal.woff)"""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from fontTools.ttLib import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
R = sys.argv[1]; D = R + '/samples'; os.makedirs(D, exist_ok=True)
f = TTFont(R + '/package/files/noto-sans-latin-800-normal.woff'); f.flavor = None; f.save(R + '/n800.ttf')
# small PDFs for merge
for n, (t, c) in enumerate([("Invoice", (0.96, 0.65, 0.14)), ("Contract", (0.11, 0.17, 0.29)), ("Photos", (0.37, 0.4, 0.46))], 1):
    cv = canvas.Canvas(f"{D}/{n}-{t.lower()}.pdf", pagesize=A4)
    for p in range(2):
        cv.setFillColorRGB(*c); cv.rect(0, 700, 595, 142, fill=1, stroke=0)
        cv.setFillColorRGB(1, 1, 1); cv.setFont("Helvetica-Bold", 48); cv.drawString(50, 750, t)
        cv.setFillColorRGB(.2, .2, .2); cv.setFont("Helvetica", 20); cv.drawString(50, 640, f"Page {p+1}"); cv.showPage()
    cv.save()
# 3.5 MB landscape photo
rng = np.random.default_rng(7); W, H = 4032, 3024
y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
img = np.stack([255 * (0.98 - 0.3 * y) + 0 * x, 255 * (0.62 + 0.2 * y) + 0 * x, 255 * (0.35 + 0.55 * y) + 0 * x], -1)
for k, (base, amp, col) in enumerate([(0.55, 0.12, (70, 82, 110)), (0.68, 0.08, (44, 58, 84)), (0.8, 0.05, (27, 43, 75))]):
    ridge = base + amp * np.sin(x * np.pi * (3 + k * 2) + k) + 0.03 * np.sin(x * 40 + k)
    img[np.broadcast_to(y > ridge, (H, W))] = col
img += rng.normal(0, 9, img.shape)
im = Image.fromarray(np.clip(img, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.6))
ImageDraw.Draw(im).ellipse((2900, 500, 3400, 1000), fill=(255, 214, 140))
im.save(D + '/photo-mountains.jpg', quality=95)
# fictional logo
lg = Image.new('RGBA', (600, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(lg)
d.rounded_rectangle((10, 30, 150, 170), 36, fill=(37, 99, 235)); d.polygon([(40, 140), (80, 60), (120, 140)], fill='white')
d.text((175, 52), 'Blue Peak', font=ImageFont.truetype(R + '/n800.ttf', 62), fill=(27, 43, 75))
d.text((178, 122), 'TRADING CO.', font=ImageFont.truetype(R + '/n800.ttf', 30), fill=(37, 99, 235))
lg.save(D + '/logo.png')
# ~1.1 MB PDF with photos (compress demo)
im.resize((2000, 1500)).save(D + '/p2.jpg', quality=97)
c = canvas.Canvas(D + '/brochure.pdf', pagesize=A4)
for p in range(2):
    c.drawImage(D + '/p2.jpg', 30, 250, 535, 400); c.setFont('Helvetica-Bold', 34); c.drawString(40, 720, f'Trip photos {p+1}'); c.showPage()
c.save(); os.remove(D + '/p2.jpg')
# contract to sign (pdf-sign)
c = canvas.Canvas(D + '/agreement.pdf', pagesize=A4)
c.setFillColorRGB(.11, .17, .29); c.rect(0, 742, 595, 100, fill=1, stroke=0)
c.setFillColorRGB(1, 1, 1); c.setFont('Helvetica-Bold', 30); c.drawString(50, 780, 'Rental Agreement')
c.setFillColorRGB(.2, .2, .2); c.setFont('Helvetica', 13); yy = 690
for t in ['Between: Blue Peak Trading Co. (Owner)', 'and: J. Kim (Tenant)', '', '1. The tenant rents the studio at 12 Harbor Road for 12 months.',
          '2. Monthly rent is due on the 1st of each month.', '3. Either party may end this agreement with 30 days notice.', '4. The deposit is returned within 14 days after move-out.']:
    c.drawString(50, yy, t); yy -= 26
c.setFont('Helvetica-Bold', 13); c.drawString(50, 250, 'Tenant signature'); c.line(50, 210, 300, 210); c.setFont('Helvetica', 11); c.drawString(50, 192, 'Date: 2026-10-26')
c.showPage(); c.save()
# square logo mark (qr-logo)
lm = Image.new('RGBA', (400, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(lm)
d.rounded_rectangle((20, 20, 380, 380), 90, fill=(37, 99, 235)); d.polygon([(90, 300), (200, 100), (310, 300)], fill='white'); d.polygon([(170, 300), (240, 180), (310, 300)], fill=(191, 219, 254))
lm.save(D + '/logo-mark.png')
# 6-page catalog (pdf-split)
c = canvas.Canvas(D + '/catalog.pdf', pagesize=A4)
for i, (n, col) in enumerate(zip(['Cover', 'Price list', 'Order form', 'Terms', 'Contact', 'Notes'], [(.96, .65, .14), (.11, .17, .29), (.37, .4, .46), (.15, .39, .92), (.2, .6, .4), (.8, .3, .3)])):
    c.setFillColorRGB(*col); c.rect(0, 700, 595, 142, fill=1, stroke=0); c.setFillColorRGB(1, 1, 1); c.setFont('Helvetica-Bold', 44); c.drawString(50, 750, n)
    c.setFillColorRGB(.2, .2, .2); c.setFont('Helvetica', 20); c.drawString(50, 640, f'Blue Peak Trading - Catalog page {i+1}'); c.showPage()
c.save()
# photo with GPS + camera EXIF (image-exif)
from PIL.ExifTags import IFD
ex = Image.Exif(); ex[0x010F] = 'Fictional Camera Co'; ex[0x0110] = 'FC-100'; ex[0x0132] = '2026:10:12 14:32:10'
g = ex.get_ifd(IFD.GPSInfo); g.update({1: 'N', 2: (37.0, 33.0, 58.0), 3: 'E', 4: (126.0, 58.0, 41.0)}); ex[0x8825] = g
im.resize((2016, 1512)).save(D + '/trip-photo.jpg', quality=92, exif=ex)
# same photo as PNG (image-convert: PNG → JPG)
im.resize((2016, 1512)).save(D + '/trip-photo.png')
print(sorted(os.listdir(D)))
# week 9: second version of the agreement (pdf-compare) — rent day and notice period changed
c = canvas.Canvas(D + '/agreement-v2.pdf', pagesize=A4)
c.setFillColorRGB(.11, .17, .29); c.rect(0, 742, 595, 100, fill=1, stroke=0)
c.setFillColorRGB(1, 1, 1); c.setFont('Helvetica-Bold', 30); c.drawString(50, 780, 'Rental Agreement')
c.setFillColorRGB(.2, .2, .2); c.setFont('Helvetica', 13); yy = 690
for t in ['Between: Blue Peak Trading Co. (Owner)', 'and: J. Kim (Tenant)', '', '1. The tenant rents the studio at 12 Harbor Road for 12 months.',
          '2. Monthly rent is due on the 5th of each month.', '3. Either party may end this agreement with 60 days notice.', '4. The deposit is returned within 14 days after move-out.']:
    c.drawString(50, yy, t); yy -= 26
c.setFont('Helvetica-Bold', 13); c.drawString(50, 250, 'Tenant signature'); c.line(50, 210, 300, 210); c.setFont('Helvetica', 11); c.drawString(50, 192, 'Date: 2026-10-26')
c.showPage(); c.save()
# week 9: three more drawn landscapes (image-collage)
def scene(name, sky_top, sky_bot, layers, sun, seed):
    W2, H2 = 1600, 1200; r2 = np.random.default_rng(seed)
    yy2 = np.linspace(0, 1, H2)[:, None]; xx2 = np.linspace(0, 1, W2)[None, :]
    a = np.stack([sky_top[i] + (sky_bot[i] - sky_top[i]) * yy2 + 0 * xx2 for i in range(3)], -1)
    for k, (base, amp, col) in enumerate(layers):
        ridge = base + amp * np.sin(xx2 * np.pi * (2 + k * 2) + k * 1.7 + seed) + 0.02 * np.sin(xx2 * 31 + k)
        a[np.broadcast_to(yy2 > ridge, (H2, W2))] = col
    a += r2.normal(0, 6, a.shape)
    p = Image.fromarray(np.clip(a, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.6))
    if sun: ImageDraw.Draw(p).ellipse(sun[:4], fill=sun[4])
    p.save(f'{D}/{name}.jpg', quality=90)
scene('photo-lake', (120, 190, 240), (220, 240, 250), [(0.5, 0.09, (60, 120, 90)), (0.62, 0.04, (40, 95, 75)), (0.72, 0.01, (70, 150, 200))], (1150, 150, 1330, 330, (255, 250, 220)), 3)
scene('photo-desert', (250, 170, 110), (255, 225, 170), [(0.55, 0.07, (215, 140, 80)), (0.7, 0.05, (190, 105, 60)), (0.83, 0.04, (150, 75, 45))], (250, 180, 470, 400, (255, 240, 200)), 5)
scene('photo-night', (15, 20, 55), (60, 50, 110), [(0.6, 0.1, (30, 35, 70)), (0.75, 0.06, (18, 22, 48))], (1100, 160, 1260, 320, (245, 245, 230)), 9)
print(sorted(os.listdir(D)))
# week 10: parcel photo with a made-up shipping label (image-blur) + fillable form PDF (pdf-fillform)
from reportlab.lib.colors import HexColor
W3, H3 = 1600, 1200; r3 = np.random.default_rng(21)
yy3 = np.linspace(0, 1, H3)[:, None]; xx3 = np.linspace(0, 1, W3)[None, :]
wood = np.stack([150 + 20 * np.sin(xx3 * 40 + 3 * np.sin(yy3 * 6)) + 0 * yy3, 105 + 15 * np.sin(xx3 * 40 + 3 * np.sin(yy3 * 6)) + 0 * yy3, 70 + 10 * np.sin(xx3 * 40) + 0 * yy3], -1)
wood += r3.normal(0, 5, wood.shape)
p3 = Image.fromarray(np.clip(wood, 0, 255).astype('uint8')); d3 = ImageDraw.Draw(p3)
d3.polygon([(260, 170), (1340, 130), (1390, 1080), (220, 1110)], fill=(196, 152, 98))          # box
d3.polygon([(830, 146), (990, 140), (1015, 1088), (850, 1094)], fill=(210, 175, 125))           # tape
d3.polygon([(330, 330), (770, 312), (785, 760), (335, 772)], fill=(250, 250, 246))             # label
def F(s):
    for f in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf']:
        if os.path.exists(f): return ImageFont.truetype(f, s)
    return ImageFont.load_default()
d3.text((355, 345), 'SHIP TO', fill=(40, 40, 40), font=F(26))
for k, t in enumerate(['Jordan Lee', '1428 Maple Avenue', 'Springfield 62704', 'Tel 555-0142']):
    d3.text((355, 395 + k * 48), t, fill=(20, 20, 20), font=F(34))
for k in range(46):
    if r3.random() > .35: d3.rectangle([360 + k * 6.5, 620, 363 + k * 6.5, 735], fill=(15, 15, 15))
d3.text((1060, 420), 'FRAGILE', fill=(170, 40, 30), font=F(60))
p3.filter(ImageFilter.GaussianBlur(0.7)).save(D + '/parcel.jpg', quality=90)
c = canvas.Canvas(D + '/signup-form.pdf', pagesize=A4)
c.setFillColorRGB(.11, .17, .29); c.rect(0, 742, 595, 100, fill=1, stroke=0)
c.setFillColorRGB(1, 1, 1); c.setFont('Helvetica-Bold', 26); c.drawString(50, 785, 'Blue Peak Trading'); c.setFont('Helvetica', 14); c.drawString(50, 760, 'Workshop sign-up form')
c.setFillColorRGB(.2, .2, .2); c.setFont('Helvetica', 12); af = c.acroForm
for k, (lab, nm) in enumerate([('Full name', 'Full name'), ('Email', 'Email'), ('Phone', 'Phone')]):
    y = 680 - k * 60; c.drawString(50, y + 26, lab)
    af.textfield(name=nm, tooltip=lab, x=50, y=y, width=360, height=22, borderColor=HexColor('#8899aa'), fillColor=HexColor('#f4f6fa'))
c.drawString(50, 526, 'Workshop day')
af.choice(name='Workshop day', tooltip='Workshop day', value='Saturday', options=['Saturday', 'Sunday'], x=50, y=500, width=200, height=22, borderColor=HexColor('#8899aa'), fillColor=HexColor('#f4f6fa'))
af.checkbox(name='I will bring my own laptop', tooltip='I will bring my own laptop', x=50, y=450, size=16, buttonStyle='check', borderColor=HexColor('#8899aa'))
c.drawString(75, 453, 'I will bring my own laptop')
c.showPage(); c.save()
print(sorted(os.listdir(D)))

# agreement-locked.pdf (password BluePeak2026) for scn/pdf-unlock.json — needs: pip install pypdf cryptography
try:
    from pypdf import PdfReader, PdfWriter
    _s = (sys.argv[1] if len(sys.argv) > 1 else '.') + '/samples/'
    _w = PdfWriter(clone_from=PdfReader(_s + 'agreement.pdf')); _w.encrypt('BluePeak2026', algorithm='AES-256'); _w.write(_s + 'agreement-locked.pdf')
except ImportError: print('pypdf missing: agreement-locked.pdf skipped')
