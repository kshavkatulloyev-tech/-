"""Композит: python comp.py ROOT OUT_DIR [frame ...]; ROOT ичида r (a), rb, rc рендерлари"""
import sys, os, json, numpy as np, cv2
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
R, OUT = sys.argv[1:3]; W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__)); cv2.setNumThreads(1)
D3 = dict(a='r', b='rb', c='rc')
T = {s: {int(k): v for k, v in json.load(open(f'{R}/{d}/{p}/track.json')).items()} for s, d, p in [('a','r','nerve'),('b','rb','skin'),('c','rc','skin')]}
GREEN = (46,158,63)
GOLD, WHITE, RED = (245,197,24), (255,255,255), (255,92,84)
NAVY = (8,26,64)
yy, xx = np.mgrid[0:H, 0:W].astype('f4')
def font(s, w=800):
    f = ImageFont.truetype(HERE+'/fonts/Montserrat.ttf', s); f.set_variation_by_axes([w]); return f
def ease(x): x = min(max(x, 0), 1); return 1-(1-x)**3
def sm(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)
def load(s, p, f):
    i = cv2.imread(f'{R}/{D3[s]}/{p}/{f:04d}.png', -1)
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

def spot(x, y, r): return np.exp(-((xx-x)**2+((yy-y)/1.15)**2)/(r*r)*1.3)[..., None]
def scene(s, f, t, pf=0., nerve=1., hot=(), muscle=0., ghost=1., glow=1.):
    """s: саҳна, f: рендер кадри, pf: оғриқ нервда қаергача тушган, hot: [(x, y, r, куч)]"""
    tr = T[s][f]; img = bg(t); beat = .5+.5*np.cos(2*np.pi*1.2*t)**3
    topf = sm((yy-tr['top'][1])/(tr['topfade'][1]-tr['top'][1]))[..., None]*sm((yy-350)/130)[..., None]
    if ghost > 0:
        q, a = load(s, 'skin', f); g = ghost
        if s == 'c':
            x, y = tr['groin']; g = ghost*(1-sm((f-12)/30)*np.clip(1.5*np.exp(-((xx-x)/150)**2-((yy-y)/170)**2), 0, 1))[..., None]
        img = img+(q[..., 1:2]**2.2)*a*topf*g*np.array([.30,.52,.85], 'f4')*.62
    c, a = load(s, 'bones', f); a = a*topf; add = 0
    if hot:
        m = np.clip(sum(spot(x, y, r)*k for x, y, r, k in hot), 0, 1)
        lum = c.mean(-1, keepdims=True); h = np.concatenate([lum*1.35+.12, lum*.42, lum*.36], -1)
        mk = m*(.62+.25*beat); c = c*(1-mk)+h*mk; add = m*np.array([.55,.05,.04], 'f4')*(.30+.30*beat)
    img = img*(1-a)+c*a+add
    if muscle > 0:
        q, ma = load(s, 'muscle', f); low = sm((yy-tr['top'][1])/(tr['topfade'][1]-tr['top'][1]))[..., None]
        ma = ma*topf*low*muscle; sh = 1-.55*q[..., 1:2]
        col = sh*np.array([.95,.20,.17], 'f4')*(.75+.3*beat)
        img = img*(1-ma*.74)+col*ma*.74+blur(ma[..., 0], 24)[..., None]*np.array([.5,.05,.04], 'f4')*(.3+.4*beat)
    if nerve > 0:
        n, na = load(s, 'nerve', f); _, nv = load(s, 'nerve_vis', f); na = na*topf
        u, fac = n[..., :1], n[..., 1:2]; al = na*(.42+.58*np.clip(nv/np.maximum(na, 1e-3), 0, 1))*nerve
        pain = 1-sm((u-pf+.012)/.024); wave = np.clip(np.cos(2*np.pi*(u*3.2-t*1.1)), 0, 1)**6*pain; sh = 1-.55*fac
        base = np.array([.98,.72,.30], 'f4')*sh; red = np.array([1,.17,.14], 'f4')*sh+wave*np.array([.25,.55,.4], 'f4')
        img = img*(1-al)+(base*(1-pain)+red*pain)*al
        hd = np.exp(-((u-pf)/.02)**2)*(.07 < pf < 1.01)
        e = ((na*pain)[..., 0]*(.55+.45*wave[..., 0])+(na*hd)[..., 0]*1.6)*nerve
        img = img+(blur(e, 7)*.75+blur(e, 26)*1.5)[..., None]*np.array([1,.16,.12], 'f4')+blur((na*(1-pain))[..., 0]*nerve, 9)[..., None]*.18*np.array([1,.75,.3], 'f4')
    return img, tr
def final(img, dither=True):
    img = np.clip(img, 0, None); img = np.where(img > .8, .8+.2*np.tanh((img-.8)/.2), img)
    return Image.fromarray((np.clip(img, 0, 1)*255+rng.random((H, W, 1))*.9*dither).clip(0, 255).astype('u1')).convert('RGBA')
FL = font(34, 800)
def label(im, s, y, t, t0, t1, anchor=None, fill=(*NAVY, 235), col=WHITE, line=(*GOLD, 255), x=64, f=None):
    f = f or FL; q = (t-t0)/.4
    if q <= 0 or t > t1: return
    o = min(1, q*2, (t1-t)/.2); w = f.getbbox(s)[2]+52
    if anchor:
        ax, ay = anchor; r = ease(q); ov = Image.new('RGBA', (W, H), (255,255,255,0)); d = ImageDraw.Draw(ov); x0 = x+w+8
        d.line((x0, y, x0+(ax-x0)*r, y+(ay-y)*r), fill=(*GOLD, int(200*o)), width=3)
        if r > .9: d.ellipse((ax-9, ay-9, ax+9, ay+9), fill=(255,255,255,int(255*o)), outline=(*GOLD, int(255*o)), width=4)
        im.alpha_composite(ov)
    pill(im, x, y, s, f, fill, col, o, pop(q), line)
def badge(im, n, t, t0, t1, a, b, cb):
    """рақамли сарлавҳа"""
    if not t0 <= t <= t1: return
    q = (t-t0)/.4; o = min(1, q*2, (t1-t)/.25); sc = max(.05, pop(q)); P = 170
    l = Image.new('RGBA', (P*2, P*2), (0,0,0,0)); d = ImageDraw.Draw(l); d.rounded_rectangle((4, 4, P*2-4, P*2-4), 70, fill=(*GOLD, 255))
    d.text((P, P), str(n), font=font(230, 900), fill=NAVY, anchor='mm'); l = l.resize((int(P*sc),)*2, Image.LANCZOS)
    l.putalpha(l.getchannel('A').point(lambda v: int(v*o))); im.alpha_composite(l, (int(64+(P-l.width)/2), int(196+(P-l.height)/2)))
    f = font(62, 900)
    for k, (s, c) in enumerate([(a, WHITE), (b, cb)]):
        e = ease((t-t0-.1-.12*k)/.45); oo = min(e, ease((t1-t)/.25))
        if oo <= 0: continue
        l = Image.new('RGBA', (W-260, 110), (*NAVY, 0)); ImageDraw.Draw(l).text((4, 14), s, font=f, fill=(*c, int(255*oo))); im.alpha_composite(l, (258, int(192+84*k+30*(1-e))))
def ctext(im, y, s, f, col, o):
    if o <= 0: return
    l = Image.new('RGBA', (W, 160), (*col, 0)); ImageDraw.Draw(l).text((W/2, 80), s, font=f, fill=(*col, int(255*o)), anchor='mm'); im.alpha_composite(l, (0, int(y-80)))
def pf_a(t): return .055
def pf_d(t): return .055+.97*sm((t-25.8)/3.7)
def shot(t, k):
    """k: a b c d; 3D тасвир + ёрлиқлар учун нуқталар"""
    if k == 'a':
        f = min(int(round(t*30)), 299); tr = T['a'][f]; ppm = abs(tr['panja'][1]-tr['l5'][1])/900
        return scene('a', f, t, pf_a(t), hot=[(*tr['l5'], 88*ppm, 1)], ghost=float(sm((t-2.3)/1.6)))
    if k == 'b':
        l = t-5.5; f = min(int(round(l*30)), 179); tr = T['b'][f]; ppm = abs(tr['tizzaL'][1]-tr['l5'][1])/510
        nv = 1-float(sm(l/1.2)); m = float(sm((l-.5)/1.0)); x = [(*tr['l5'], 88*ppm, 1-.55*m)]
        return scene('b', f, t, pf_a(t), nerve=nv if f <= 40 else 0, hot=x, muscle=m)
    if k == 'c':
        l = t-14.1; f = min(int(round(l*30)), 209); tr = T['c'][f]; ppm = abs(tr['tizza'][1]-tr['hip'][1])/398
        i = float(sm((l-1.6)/.8)); h = [(*tr['hip'], 62*ppm, i)]
        s1, s2 = float(sm((t-19.3)/.6)), float(sm((t-19.9)/.6)); hx, hy = tr['hip']; kx, ky = tr['tizza']
        for q in np.linspace(.2, .85, 6): h.append((hx+(kx-hx)*q+14*ppm, hy+(ky-hy)*q, 40*ppm, .42*s1*float(sm(s1*1.6-q*.6))))
        h.append((kx, ky, 46*ppm, .7*s2))
        return scene('c', f, t, nerve=0, hot=h, muscle=(1-float(sm(l/.6))) if False else 0)
    l = t-24.1; f = min(126+int(round(l*30)), 299); tr = T['a'][f]; ppm = abs(tr['panja'][1]-tr['l5'][1])/900
    return scene('a', f, t, pf_d(t), hot=[(*tr['l5'], 88*ppm, 1)])
CARDS = [('BEL MUSHAKLARI','BELDA','b',11.45,(330,470,1010,1530)), ('SON BOʻGʻIMI','CHOVDA','c',21.4,(330,470,1010,1530)), ('SIYATIKA','NERV YOʻLIDA','d',31.0,(400,470,1080,1640))]
def frame(n):
    t = n/FPS; cut = lambda a: sm((t-a)/.3)
    if t < 5.5: img, tr = shot(t, 'a')
    elif t < 14.1: img, tr = shot(t, 'b')
    elif t < 24.1: img, tr = shot(t, 'c')
    elif t < 38.9:
        img, tr = shot(t, 'd')
        if t < 24.4: img = img*cut(24.1)+shot(t, 'c')[0]*(1-cut(24.1))
        if t > 32.3:
            w = float(sm((t-32.3)/.5)); d = blur(img.astype('f4'), 14)*.30+np.array([.10,.0,.01], 'f4'); img = img*(1-w)+d*w
    elif t < 42.7: img = bg(t)
    else: img = None
    if img is None:
        g = np.clip(1-np.hypot((xx-540)/900, (yy-640)/1300), 0, 1)[..., None]
        im = final(np.array([.80,.89,.985], 'f4')*(1-g)+g*np.array([.79,.79,.79], 'f4')/.79*.99, False)
        g8 = np.array([214,230,250])*(1-g)+255*g; im = Image.fromarray(g8.clip(0, 255).astype('u1')).convert('RGBA')
        l = t-42.7; q = min(max((l-.1)/.5, 0), 1); sc = max(.05, pop(q)); z = int(720*sc)
        lg = LOGO.resize((z, z), Image.LANCZOS); lg.putalpha(lg.getchannel('A').point(lambda v: int(v*min(1, q*2)))); im.alpha_composite(lg, (540-z//2, 560-z//2))
        BLUE = (11,58,140); e = lambda a: ease((l-a)/.45)
        ctext(im, 985+30*(1-e(.5)), 'Fizioterapiya va reabilitatsiya', font(46, 700), BLUE, e(.5))
        if e(.9) > 0:
            o = e(.9); lay = Image.new('RGBA', (W, 170), (*BLUE, 0)); d = ImageDraw.Draw(lay); d.rounded_rectangle((90, 10, 990, 160), 75, fill=(*BLUE, int(255*o)))
            d.text((540, 84), '+998 93 963 10 95', font=font(76, 900), fill=(255,255,255,int(255*o)), anchor='mm'); im.alpha_composite(lay, (0, int(1070+30*(1-o))))
        ctext(im, 1310+30*(1-e(1.3)), 'Vobkent tumani, Ziyo koʻchasi', font(46, 700), BLUE, e(1.3))
        ctext(im, 1385+30*(1-e(1.5)), 'Telegram: t.me/HabibulloShams', font(40, 600), (30,115,216), e(1.5))
        ctext(im, 1560, 'Aniq tashxisni shifokor qoʻyadi', font(36, 700), (90,105,130), e(1.8))
        ctext(im, 1640, '3D model: BodyParts3D © DBCLS, CC BY-SA 2.1 JP (oʻzgartirilgan)', font(22, 500), (110,125,150), e(1.8))
        if l < .25: im = Image.blend(Image.new('RGBA', (W, H), (255,255,255,255)), im, float(l/.25))
        im.convert('RGB').save(f'{OUT}/{n:04d}.png', compress_level=1); return
    im = final(img)
    title(im, t, -.6, 2.7, 'BELINGIZ', 'OGʻRIYAPTIMI?', GOLD)
    title(im, t, 2.8, 5.5, 'OGʻRIQ QAYERGA', 'TARQALADI?', RED)
    badge(im, 1, t, 5.7, 14.1, 'BEL MUSHAKLARI', 'OGʻRIGʻI', GOLD)
    if 5.5 <= t < 14.1:
        label(im, 'ASOSAN BELDA', 700, t, 9.0, 14.1, tr['mL'])
        label(im, 'EGILGANDA KUCHAYADI', 800, t, 9.9, 14.1)
        ky = tr['tizzaL'][1]-10
        if t > 11.9:
            r = ease((t-11.9)/.6); o = min(1, (14.1-t)/.2); ov = Image.new('RGBA', (W, H), (0,0,0,0)); d = ImageDraw.Draw(ov)
            for x in range(64, int(64+966*r), 34): d.line((x, ky, x+20, ky), fill=(120,225,140,int(255*o)), width=5)
            im.alpha_composite(ov)
        label(im, 'ODATDA TIZZADAN PASTGA', ky+58, t, 11.9, 14.1)
        label(im, '× TUSHMAYDI', ky+140, t, 12.9, 14.1, fill=(*GREEN, 255), line=None)
    badge(im, 2, t, 14.4, 24.1, 'SON BOʻGʻIMI', 'ARTROZI', GOLD)
    if 14.1 <= t < 24.1:
        label(im, 'CHOVDA', 700, t, 18.1, 24.1, tr['chov']); label(im, 'SONGA', 960, t, 19.4, 24.1, tr['sonold']); label(im, 'TIZZAGA', 1290, t, 20.0, 24.1, tr['tizza'])
        label(im, 'PAYPOQ KIYISH QIYIN', 1660, t, 21.65, 24.1, fill=(*GOLD, 255), col=NAVY, line=None, x=250, f=font(42, 800))
    badge(im, 3, t, 24.4, 32.3, 'SIYATIKA:', 'NERV OGʻRIGʻI', RED)
    if 24.1 <= t < 32.3:
        for s, k, y, t0 in [('BEL','bel',600,25.7),('DUMBA','dumba',715,26.8),('SON ORQASI','son',890,27.35),('BOLDIR','boldir',1225,28.15),('PANJA','panja',1480,29.1)]: label(im, s, y, t, t0, 32.3, tr[k])
        G = dict(fill=(*GOLD, 255), col=NAVY, line=None)
        label(im, 'BIR TOMONDA', 1690, t, 26.7, 32.3, x=100, **G); label(im, 'UVISHISH', 1690, t, 29.5, 32.3, x=435, **G); label(im, 'SANCHISH', 1690, t, 30.3, 32.3, x=700, **G)
    if 32.3 <= t < 38.9:
        o = min(1, (t-32.3)/.3, (38.9-t)/.2); b = .55+.45*np.cos(2*np.pi*1.2*(t-32.7)); ov = Image.new('RGBA', (W, H), (0,0,0,0)); d = ImageDraw.Draw(ov)
        d.rounded_rectangle((24, 24, W-25, H-25), 60, outline=(230,40,40,int(255*o*(.65+.35*b))), width=14); im.alpha_composite(ov)
        title(im, t, 32.6, 38.9, 'DIQQAT!', 'XAVFLI BELGILAR', RED)
        for k, (s, t0) in enumerate([('Oyoq kuchsizligi',33.5),('Chov uvishishi',34.8),('Siydik tutilishi',36.0)]):
            q = (t-t0)/.45
            if q <= 0: continue
            oo = min(1, q*2, (38.9-t)/.2); dx = int(-80*(1-ease(q))); ov = Image.new('RGBA', (W, 200), (0,0,0,0)); d = ImageDraw.Draw(ov)
            d.rounded_rectangle((80, 8, W-80, 188), 44, fill=(70,12,20,int(235*oo)), outline=(255,92,84,int(255*oo)), width=4)
            d.ellipse((116, 44, 224, 152), fill=(230,40,40,int(255*oo))); d.text((170, 97), '!', font=font(76, 900), fill=(255,255,255,int(255*oo)), anchor='mm')
            d.text((262, 98), s, font=font(60, 800), fill=(255,255,255,int(255*oo)), anchor='lm'); im.alpha_composite(ov, (0, 540+240*k)) if dx == 0 else im.alpha_composite(ov.transform(ov.size, Image.AFFINE, (1,0,-dx,0,1,0)), (0, 540+240*k))
        q = (t-37.1)/.4
        if q > 0:
            sc = pop(q)*(1+.025*b); f = font(50, 900); s = 'DARHOL SHIFOKORGA!'; w = f.getbbox(s)[2]+110; l = Image.new('RGBA', (w, 130), (0,0,0,0)); d = ImageDraw.Draw(l)
            d.rounded_rectangle((0, 0, w-1, 129), 64, fill=(230,40,40,255)); d.text((w/2, 65), s, font=f, fill=WHITE, anchor='mm'); l = l.resize((int(w*sc), int(130*sc)), Image.LANCZOS)
            l.putalpha(l.getchannel('A').point(lambda v: int(v*min(1, q*2, (38.9-t)/.2)))); im.alpha_composite(l, (540-l.width//2, 1390-l.height//2))
    if 38.9 <= t < 42.7:
        e = lambda a: ease((t-a)/.45)
        ctext(im, 300+30*(1-e(39.0)), 'UCHTA OGʻRIQ,', font(76, 900), WHITE, e(39.0)); ctext(im, 395+30*(1-e(39.1)), 'UCHTA JOY', font(76, 900), GOLD, e(39.1))
        for k, (a, b, *_) in enumerate(CARDS):
            q = (t-39.0-.25*k)/.45
            if q <= 0: continue
            c = Image.open(f'{OUT}/card{k}.png').convert('RGBA'); sc = max(.05, pop(q)); c = c.resize((int(c.width*sc), int(c.height*sc)), Image.LANCZOS)
            c.putalpha(c.getchannel('A').point(lambda v: int(v*min(1, q*2)))); im.alpha_composite(c, (int(206+334*k-c.width/2), int(880-c.height/2)))
        ctext(im, 1370, 'Aniq tashxisni koʻrik koʻrsatadi', font(44, 700), WHITE, e(39.8))
        q = (t-41.4)/.4
        if q > 0:
            f = font(56, 900); s = 'VIDEONI SAQLANG'; w = f.getbbox(s)[2]+190; l = Image.new('RGBA', (w, 140), (0,0,0,0)); d = ImageDraw.Draw(l); d.rounded_rectangle((0, 0, w-1, 139), 70, fill=(*GOLD, 255))
            d.polygon([(62,34),(108,34),(108,106),(85,84),(62,106)], fill=NAVY); d.text((138, 70), s, font=f, fill=NAVY, anchor='lm'); sc = pop(q); l = l.resize((max(1, int(w*sc)), max(1, int(140*sc))), Image.LANCZOS)
            im.alpha_composite(l, (540-l.width//2, 1530-l.height//2))
        if t > 42.55: im = Image.blend(im, Image.new('RGBA', (W, H), (255,255,255,255)), float((t-42.55)/.17))
    im.convert('RGB').save(f'{OUT}/{n:04d}.png', compress_level=1)
def cards():
    for k, (a, b, s, t, box) in enumerate(CARDS):
        w, h = 316, 640; i = final(shot(t, s)[0]).crop(box); r = max(w/i.width, h/i.height); i = i.resize((int(i.width*r)+1, int(i.height*r)+1), Image.LANCZOS); x = (i.width-w)//2; i = i.crop((x, 0, x+w, h))
        d = ImageDraw.Draw(i); d.rectangle((0, 0, w, 92), fill=(*NAVY, 255)); d.rectangle((0, h-90, w, h), fill=(214,40,44,255))
        d.text((w/2, 47), a, font=font(29, 800), fill=WHITE, anchor='mm'); d.text((w/2, h-45), b, font=font(34, 900), fill=WHITE, anchor='mm')
        m = Image.new('L', (w*2, h*2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w*2-1, h*2-1), 72, fill=255); i.putalpha(m.resize((w, h), Image.LANCZOS))
        ImageDraw.Draw(i).rounded_rectangle((1, 1, w-2, h-2), 36, outline=(*GOLD, 255), width=4); i.save(f'{OUT}/card{k}.png')
LOGO = Image.open(HERE+'/logo.png').convert('RGBA')
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); cards(); fr = [int(x) for x in sys.argv[3:]] or range(1440)
    with Pool(4) as p: p.map(frame, fr, chunksize=8 if len(fr) > 40 else 1)
