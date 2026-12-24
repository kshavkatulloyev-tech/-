"""Композит: python comp.py RENDER_DIR OUT_DIR [frame ...]"""
import sys, os, json, numpy as np, cv2
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
R, OUT = sys.argv[1:3]; W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__)); cv2.setNumThreads(1)
T = {int(k): v for k, v in json.load(open(R+'/nerve/track.json')).items()}
GOLD, WHITE, RED = (245,197,24), (255,255,255), (255,92,84)
NAVY = (8,26,64)
yy, xx = np.mgrid[0:H, 0:W].astype('f4')
def font(s, w=800):
    f = ImageFont.truetype(HERE+'/fonts/Montserrat.ttf', s); f.set_variation_by_axes([w]); return f
def ease(x): x = min(max(x, 0), 1); return 1-(1-x)**3
def sm(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)
def load(p, f):
    i = cv2.imread(f'{R}/{p}/{f:04d}.png', -1)
    if i.shape[1] != W: i = cv2.resize(i, (W, H), interpolation=cv2.INTER_LINEAR)
    i = i.astype('f4')/65535; return i[..., 2::-1], i[..., 3:]
def blur(a, s):  # тез: кичрайтириб
    k = max(1, int(s/4)); q = cv2.resize(a, (W//k, H//k), interpolation=cv2.INTER_AREA)
    q = cv2.resize(cv2.GaussianBlur(q, (0, 0), s/k), (W, H)); return q if a.ndim == 2 or q.ndim == 3 else q[..., None]
rng = np.random.default_rng(4); DUST = rng.random((60, 4))
def bg(t):
    d = np.hypot((xx-600)/900, (yy-820)/1150); g = np.clip(1-d, 0, 1)[..., None]**1.3
    c = np.array([5,13,34], 'f4')/255*(1-g)+np.array([22,66,140], 'f4')/255*g
    l = np.zeros((H, W), 'f4')
    for x, y, z, p in DUST:
        cv2.circle(l, (int((x*W+18*np.sin(t*.5+p*9))*8), int(((y*H-t*(14+30*z)) % H)*8)), int((1.2+2.2*z)*8), float(.12+.25*p), -1, cv2.LINE_AA, 3)
    return c+cv2.GaussianBlur(l, (0, 0), 1.2)[..., None]*np.array([.6,.8,1], 'f4')
def front(t):  # оғриқ нерв бўйлаб қаергача тушган
    return .055 + .97*sm((t-3.7)/3.5)
LABELS = [('BEL','bel',3.3),('DUMBA','dumba',4.45),('SON ORQASI','son',5.0),('BOLDIR','boldir',5.75),('PANJA','panja',6.75)]
LY = dict(bel=600, dumba=715, son=890, boldir=1225, panja=1480)
def title(im, t, t0, t1, a, b, cb):
    if not t0 <= t <= t1: return
    f = font(70, 900)
    for k, (s, c) in enumerate([(a, WHITE), (b, cb)]):
        e = ease((t-t0-.12*k)/.45); o = min(e, ease((t1-t)/.25))
        if o <= 0: continue
        l = Image.new('RGBA', (W, 130), (*NAVY, 0)); ImageDraw.Draw(l).text((64, 14), s, font=f, fill=(*c, int(255*o)))
        im.alpha_composite(l, (0, int(190+92*k+40*(1-e))))
def pill(im, x, y, s, f, fill, col, o, sc=1., line=None):
    P = 2; q = f.getbbox(s); w, h = q[2]+52, 66
    l = Image.new('RGBA', (w*P, h*P), (0,0,0,0)); ImageDraw.Draw(l).rounded_rectangle((2, 2, w*P-3, h*P-3), h*P//2, fill=fill, outline=line, width=4)
    l = l.resize((w, h), Image.LANCZOS); ImageDraw.Draw(l).text((26, h/2), s, font=f, fill=col, anchor='lm')
    if sc != 1: l = l.resize((max(1, int(w*sc)), max(1, int(h*sc))), Image.LANCZOS)
    l.putalpha(l.getchannel('A').point(lambda v: int(v*o))); im.alpha_composite(l, (int(x), int(y-l.height/2))); return w
def pop(x): x = min(max(x, 0), 1); return 1+2.2*(x-1)**3+1.2*(x-1)**2
def frame(f):
    t = f/FPS; tr = T[f]; img = bg(t)
    ppm = abs(tr['panja'][1]-tr['l5'][1])/900
    beat = .5+.5*np.cos(2*np.pi*1.2*t)**3
    topf = sm((yy-tr['top'][1])/(tr['topfade'][1]-tr['top'][1]))[..., None]*sm((yy-350)/130)[..., None]
    ghost = sm((t-2.3)/1.6)
    if ghost > 0:
        s, a = load('skin', f); rim = (s[..., 1:2]**2.2)*a*topf*ghost
        img = img+rim*np.array([.30,.52,.85], 'f4')*.62
    c, a = load('bones', f); a = a*topf
    lx, ly = tr['l5']; d = np.hypot((xx-lx)/1.0, (yy-ly)/1.15)/(88*ppm); m = np.exp(-d**2*1.3)[..., None]
    lum = c.mean(-1, keepdims=True); hot = np.concatenate([lum*1.35+.12, lum*.42, lum*.36], -1)
    mk = m*(.62+.25*beat); c = c*(1-mk)+hot*mk
    img = img*(1-a)+c*a
    # нерв: суяк ортидаги қисми ҳам хира кўринади
    n, na = load('nerve', f); _, nv = load('nerve_vis', f)
    u, fac = n[..., :1], n[..., 1:2]; al = na*(.42+.58*np.clip(nv/np.maximum(na, 1e-3), 0, 1))
    p = front(t); pain = 1-sm((u-p+.012)/.024)
    wave = np.clip(np.cos(2*np.pi*(u*3.2-t*1.1)), 0, 1)**6*pain
    shade = 1-.55*fac
    base = np.array([.98,.72,.30], 'f4')*shade; red = np.array([1,.17,.14], 'f4')*shade+wave*np.array([.25,.55,.4], 'f4')
    img = img*(1-al)+(base*(1-pain)+red*pain)*al
    head = np.exp(-((u-p)/.02)**2)*(3.65 < t < 7.3)
    e = (na*pain)[..., 0]*(.55+.45*wave[..., 0])+(na*head)[..., 0]*1.6
    g = blur(e, 7)*.75+blur(e, 26)*1.5
    img = img+g[..., None]*np.array([1,.16,.12], 'f4')+m*np.array([.55,.05,.04], 'f4')*(.30+.30*beat)
    g2 = blur((na*(1-pain))[..., 0], 9)*.18; img = img+g2[..., None]*np.array([1,.75,.3], 'f4')
    img = np.clip(img, 0, None); img = np.where(img > .8, .8+.2*np.tanh((img-.8)/.2), img)
    im = Image.fromarray((np.clip(img, 0, 1)*255+rng.random((H, W, 1))*.9).clip(0, 255).astype('u1')).convert('RGBA')
    title(im, t, -.6, 3.2, 'BELINGIZ OGʻRIB,', 'OYOQQA TUSHYAPTIMI?', GOLD)
    title(im, t, 3.35, 7.5, 'OGʻRIQ NERV YOʻLI', 'BOʻYLAB TUSHADI', RED)
    title(im, t, 7.6, 99, 'BU SIYATIKA', 'BOʻLISHI MUMKIN', GOLD)
    fl = font(34, 800)
    for s, k, t0 in LABELS:
        x = (t-t0)/.4
        if x <= 0: continue
        o = min(1, x*2); y = LY[k]; ax, ay = tr[k]; w = fl.getbbox(s)[2]+52; r = ease(x)
        ov = Image.new('RGBA', (W, H), (255,255,255,0)); dr = ImageDraw.Draw(ov); x0 = 64+w+8
        dr.line((x0, y, x0+(ax-x0)*r, y+(ay-y)*r), fill=(*GOLD, int(190*o)), width=3)
        if r > .9: dr.ellipse((ax-9, ay-9, ax+9, ay+9), fill=(*WHITE, 255), outline=(*GOLD, 255), width=4)
        im.alpha_composite(ov)
        pill(im, 64, y, s, fl, (*NAVY, 235), WHITE, o, pop(x), (*GOLD, 255))
    if t > 7.9:
        o = ease((t-7.9)/.5); fd = font(33, 700)
        s = 'Aniq tashxisni shifokor qoʻyadi'; w = fd.getbbox(s)[2]+52
        pill(im, (W-w)//2, 1690, s, fd, (*GOLD, 255), NAVY, o)
        l = Image.new('RGBA', (W, 130), (255,255,255,0)); d = ImageDraw.Draw(l)
        d.text((W/2, 30), '«Habibullo Shams» klinikasi', font=font(36, 800), fill=(255,255,255,int(255*o)), anchor='mm')
        d.text((W/2, 88), '3D: BodyParts3D © DBCLS, CC BY-SA 2.1 JP (oʻzgartirilgan)', font=font(20, 500), fill=(190,210,240,int(200*o)), anchor='mm')
        im.alpha_composite(l, (0, 1735))
    im.convert('RGB').save(f'{OUT}/{f:04d}.png', compress_level=1)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); fr = [int(x) for x in sys.argv[3:]] or sorted(T)
    with Pool(4) as p: p.map(frame, fr, chunksize=4 if len(fr) > 20 else 1)
