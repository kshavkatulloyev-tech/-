"""Муқова: python cover.py ROOT out.png  (1080x1920; муҳим қисм 3:4 марказда, y 240-1680)"""
import sys, runpy, os
root, out = sys.argv[1:3]; sys.argv = ['comp.py', root, os.path.dirname(os.path.abspath(out))]
g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'comp.py'))
np, Image, ImageDraw, font = g['np'], g['Image'], g['ImageDraw'], g['font']; W, H = 1080, 1920
f = 84; tr = g['T']['a'][f]; ppm = abs(tr['panja'][1]-tr['l5'][1])/900; t = 0.42
img, _ = g['scene']('a', f, t, .60, hot=[(*tr['l5'], 100*ppm, 1.1)], ghost=.9)
dy = 190; b = g['bg'](t); s = b.copy(); s[dy:] = img[:H-dy]; w = g['sm']((g['yy']-(dy+350))/120)[..., None]; img = b*(1-w)+s*w
img *= (1-.88*g['sm']((g['yy']-1330)/230))[..., None]
im = g['final'](img)
def text(y, s, size, col, stroke=0):
    F = font(size, 900)
    while F.getbbox(s)[2] > 960: size -= 2; F = font(size, 900)
    sh = Image.new('RGBA', (W, H), (0,0,0,0)); ImageDraw.Draw(sh).text((W/2, y+8), s, font=F, fill=(0,0,20,170), anchor='mm')
    im.alpha_composite(sh.filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(10))); ImageDraw.Draw(im).text((W/2, y), s, font=F, fill=col, anchor='mm')
text(335, 'BELINGIZ', 170, g['WHITE']); text(485, 'OGʻRIYAPTIMI?', 170, g['GOLD'])
def pill(cy, s, size, fill, col, padx=56, h=124):
    F = font(size, 900); w = F.getbbox(s)[2]+2*padx; l = Image.new('RGBA', (w*2, h*2), (0,0,0,0)); ImageDraw.Draw(l).rounded_rectangle((0, 0, w*2-1, h*2-1), h, fill=fill)
    l = l.resize((w, h), Image.LANCZOS); ImageDraw.Draw(l).text((w/2, h/2), s, font=F, fill=col, anchor='mm'); im.alpha_composite(l, ((W-w)//2, cy-h//2))
pill(1475, '3 TA SABABNI FARQLANG', 60, (224,38,42,255), g['WHITE'])
ImageDraw.Draw(im).text((W/2, 1600), '«Habibullo Shams» klinikasi', font=font(44, 800), fill=g['WHITE'], anchor='mm')
ImageDraw.Draw(im).text((W/2, 1655), '3D: BodyParts3D © DBCLS, CC BY-SA 2.1 JP (oʻzgartirilgan)', font=font(20, 500), fill=(170,190,225), anchor='mm')
im.convert('RGB').save(out)
