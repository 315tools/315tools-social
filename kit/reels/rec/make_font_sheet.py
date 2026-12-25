"""samples/handwriting-sheet.jpg: the site's own sheet (Latin letters only, Letter) filled with a handwriting-style open font, photographed on a desk.
usage: python3 make_font_sheet.py sheet.pdf font.woff   (sheet.pdf from font_sheet.js; font: npm pack @fontsource/patrick-hand)"""
import sys,random,io,numpy as np,cv2,pymupdf
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont
random.seed(5);np.random.seed(5)
p=pymupdf.open(sys.argv[1])[0].get_pixmap(dpi=270);im=Image.frombytes('RGB',(p.width,p.height),p.samples);K=3.0  # coordinates below were read at 90 dpi
t=TTFont(sys.argv[2]);t.flavor=None;b=io.BytesIO();t.save(b);have=t.getBestCmap()
S='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
S=list(S)+['ß','œ','Œ','æ','Æ','ı','´','`','ˆ','˜','¨','˚','¸']
X=lambda c:(83+75.85*c)*K; Y=lambda r:(125+88.5*r)*K
capH=(175.5-133.5)*K  # cap guide to baseline
f0=ImageFont.truetype(io.BytesIO(b.getvalue()),200);h=-f0.getbbox('H',anchor='ls')[1];size=200*capH/h*.95
for i,ch in enumerate(S):
    if ord(ch) not in have: print('no glyph',ch);continue
    f=ImageFont.truetype(io.BytesIO(b.getvalue()),int(size*random.uniform(.95,1.04)));r,c=divmod(i,8)
    L=Image.new('L',(int(68*K),int(68*K)),0);ImageDraw.Draw(L).text((34*K+random.uniform(-4,4),50.5*K+random.uniform(-3,3)),ch,font=f,fill=235,anchor='ms',stroke_width=1)
    L=L.rotate(random.uniform(-3,3),resample=Image.BICUBIC,center=(34*K,50*K))
    im.paste((22,24,34),(int(X(c)),int(Y(r))),L)
a=np.array(im)[:,:,::-1];H,W=a.shape[:2];w,hh=1500,2000
g=np.random.normal(0,1,(hh,w)).astype('float32');g=cv2.GaussianBlur(g,(0,0),sigmaX=90,sigmaY=1.2);g/=g.std()
desk=np.clip(np.array([88,124,166])+g[...,None]*7,0,255)
M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),np.float32([[118,130],[1392,108],[1420,1840],[92,1862]]))
page=cv2.warpPerspective(a,M,(w,hh),flags=cv2.INTER_AREA);m=cv2.warpPerspective(np.full((H,W),255,'uint8'),M,(w,hh))[...,None]/255.
sh=cv2.GaussianBlur(np.roll(m[...,0],(16,12),(0,1)),(0,0),18)[...,None]
o=desk*(1-.4*sh);o=o*(1-m)+page*m
yy,xx=np.mgrid[0:hh,0:w];o=o*(1.0-.12*((xx/w)*.5+(yy/hh)*.5))[...,None]*np.array([.965,.985,1.]);o+=np.random.normal(0,2,o.shape)
cv2.imwrite('samples/handwriting-sheet.jpg',np.clip(o,0,255).astype('uint8'),[cv2.IMWRITE_JPEG_QUALITY,90])
