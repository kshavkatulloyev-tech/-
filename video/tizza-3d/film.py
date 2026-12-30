import sys,json,os,subprocess,bisect,re,functools
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from job import A
W,H=1080,1920;FPS=30;DUR=43.6;N=int(DUR*FPS);OFF=.3
c01=lambda v:max(0.,min(1.,v));sm=lambda v:c01(v)**2*(3-2*c01(v));mix=lambda a,b,k:a+(b-a)*k
IN=lambda t,a,b,f=.3:sm((t-a)/f)*sm((b-t)/f)
F=functools.lru_cache(None)(lambda s,w='SemiBold':ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s))
SF=functools.lru_cache(None)(lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',s))
y,x=np.mgrid[0:H,0:W];d=np.clip(np.hypot((x-540)/800,(y-860)/1100),0,1)[...,None]
BG=Image.fromarray((np.array([30,52,68])*(1-d)+np.array([7,12,19])*d+np.random.default_rng(1).normal(0,1,(H,W,1))).clip(0,255).astype('u1')).convert('RGBA')
GOLD=(245,205,120);RED=(190,70,55);GRN=(70,150,105);SUB=(165,195,210)
angs=json.load(open('angs.json'));UA=[(a-360 if a>180 else a,i) for i,a in enumerate(angs)];UA=sorted(u for u in UA if -60<u[0]<60);UK=[u[0] for u in UA]
AN=json.load(open('an3/an.json')) if os.path.exists('an3/an.json') else {}
def avail(): return sorted(f[:-4] for f in os.listdir('an3') if re.fullmatch(r'\d{5}\.png',f))
KEYS=avail();KT=[int(k)/1000 for k in KEYS]
@functools.lru_cache(4)
def load(p): 
    a=np.asarray(Image.open(p).convert('RGBA')).astype('f4');a=a.copy();a[...,:3]*=a[...,3:]/255;return a
def blend(p,q,k):
    a=load(p) if k<.98 else load(q)
    if .02<k<.98: a=a*(1-k)+load(q)*k
    b=a.copy();al=np.maximum(b[...,3:],1e-3);b[...,:3]=b[...,:3]/al*255;return Image.fromarray(b.clip(0,255).astype('u1'),'RGBA')
def spin(a):
    i=max(1,min(len(UK)-1,bisect.bisect(UK,a)));k=c01((a-UK[i-1])/(UK[i]-UK[i-1]));return blend(f'fr/{UA[i-1][1]:04d}.png',f'fr/{UA[i][1]:04d}.png',k),5224.
def knee(t):
    t=max(KT[0],min(KT[-1],t));i=max(1,min(len(KT)-1,bisect.bisect(KT,t)));k=c01((t-KT[i-1])/(KT[i]-KT[i-1]));u=AN.get(KEYS[i-1]);v=AN.get(KEYS[i],u)
    an={n:[mix(u[n][j],v[n][j],k) for j in(0,1)] for n in u} if u else {}
    return blend(f'an3/{KEYS[i-1]}.png',f'an3/{KEYS[i]}.png',k),1440/.205,an
def paste(cv,src,cx,cy,K,al=1,fade=(230,430,1400,1600),clip=None):
    im,pm=src[:2];s=K/pm;w,h=im.width*s,im.height*s;x0,y0=cx-w/2,cy-h/2
    r=im.transform((W,H),Image.AFFINE,(1/s,0,-x0/s,0,1/s,-y0/s),Image.BICUBIC)
    a=np.asarray(r).copy();yy=np.arange(H);m=np.interp(yy,fade[:2],(0,1))**1.3*np.interp(yy,fade[2:],(1,0))**1.3*al
    a[...,3]=(a[...,3]*m[:,None]).astype('u1')
    if clip: a[:,:max(0,clip[0]),3]=0;a[:,clip[1]:,3]=0
    cv.alpha_composite(Image.fromarray(a,'RGBA'))
def layer(cv,al,fn):
    if al<=.01: return
    o=Image.new('RGBA',(W,H));fn(ImageDraw.Draw(o),o)
    if al<1: o.putalpha(o.getchannel('A').point(lambda v:int(v*al)))
    cv.alpha_composite(o)
ST=dict(stroke_width=4,stroke_fill=(10,18,26))
def fit(D,t,f,s,mx):
    while D.textlength(t,font=f(s))>mx: s-=2
    return f(s)
def title(cv,t,a,b,txt,chip=None,sub=None):
    al=IN(t,a,b)
    def f(D,o):
        yy=110-int(18*(1-sm((t-a)/.35)))
        if chip:
            w=D.textlength(chip[0],font=F(32,'Bold'));D.rounded_rectangle([60,yy,60+w+52,yy+58],29,fill=chip[1]);D.text((86,yy+29),chip[0],font=F(32,'Bold'),fill='white',anchor='lm');yy+=78
        for l in txt.split('\n'): D.text((60,yy),l,font=fit(D,l,SF,70,960),fill=(247,242,232),**ST);yy+=88
        if sub: D.text((62,yy+6),sub,font=F(38,'SemiBold'),fill=(255,250,240),**ST)
    layer(cv,al,f)
def label(cv,t,a,b,txt,pt,X,Y,col,left=False):
    p=sm((t-a)/.4);al=sm((t-a)/.1)*sm((b-t)/.25)
    def f(D,o):
        f_=F(38);w=D.textlength(txt,font=f_);sx=X-16 if left else X+w+16;sy=Y+22;ex,ey=mix(pt[0],sx,p),mix(pt[1],sy,p)
        D.line([pt,(ex,ey)],fill=(10,18,26,200),width=8);D.line([pt,(ex,ey)],fill='white',width=4);r=11;D.ellipse([pt[0]-r,pt[1]-r,pt[0]+r,pt[1]+r],fill=col,outline='white',width=3)
        q=int(255*sm(p*2-1));D.text((X,Y),txt,font=f_,fill=(255,252,245,q),stroke_width=5,stroke_fill=(10,18,26,q))
    layer(cv,al,f)
# captions: script spelling, recognizer timing
TX=' '.join(l.split('|')[2].strip() for l in open('ssenariy.md') if l.startswith('| ') and 'Ovoz' not in l).split()
WD=json.load(open('vt.words.json'));assert len(TX)==len(WD),(len(TX),len(WD))
CAP=[];g=[]
for i,(w,z) in enumerate(zip(TX,WD)):
    g.append((w,z['start']+OFF))
    if len(' '.join(q[0] for q in g))>=22 or w[-1] in '.?!' or (w[-1]==',' and len(g)>1) or i==len(TX)-1 or len(' '.join([q[0] for q in g]+[TX[i+1]]))>30: CAP.append(g);g=[]
CS=[z[0][1] for z in CAP]
def caption(cv,t):
    i=bisect.bisect(CS,t+.05)-1
    if i<0: return
    e=CS[i+1] if i+1<len(CS) else WD[-1]['end']+OFF+.4
    def f(D,o):
        z=CAP[i];s=' '.join(q[0] for q in z);f_=fit(D,s,lambda k:F(k,'Bold'),56,960);X=540-D.textlength(s,font=f_)/2
        cur=max([k for k,q in enumerate(z) if q[1]<=t+.05] or [0])
        for k,q in enumerate(z): D.text((X,1570),q[0],font=f_,fill=GOLD if k==cur else (255,255,255),stroke_width=6,stroke_fill=(8,14,20));X+=D.textlength(q[0]+' ',font=f_)
    if t<e: layer(cv,sm((t-CS[i]+.08)/.1),f)
LOGO=Image.open('logo/logo-gold-spine.png').convert('RGBA')
def P(an,k,cx,cy,K): return (cx+(an[k][0]-.5)*.205*9/16*K,cy+(an[k][1]-.5)*.205*K)
EV=[('whoosh_1',3.2,.28),('pop_1',7.3,.3),('pop_1',9.2,.3),('whoosh_2',12.0,.22),('pop_1',15.2,.3),('pop_1',22.3,.3),('pop_1',23.9,.3),('whoosh_1',27.4,.28),('pop_1',27.7,.3),('pop_1',28.6,.3),('pop_1',29.8,.3),('whoosh_2',31.6,.25),('pop_1',32.6,.3),('pop_1',33.7,.3),('pop_1',35.3,.3),('whoosh_1',38.0,.28),('chime_1',38.5,.16)]
def frame(n):
    t=n/FPS;cv=BG.copy()
    K=5956+1650*sm(t/3.8)+1400*sm((t-3.0)/3.6)+350*sm((t-12)/14);cx,cy=525,880;s5=sm((t-27.4)/.7);s6=sm((t-31.6)/.7);end=sm((t-37.9)/.5)
    if t<27.4:
        if t<3.95:
            u=c01(t/3.65);a=-20+40*(1-(1-u)**2.0*1.0) if t<3.65 else 20
            v=A(max(t,3.2)) if t>3.2 else None
            # join the two rotations smoothly
            a=mix(-22,A(3.95),1-(1-c01(t/3.95))**1.7)
            paste(cv,spin(a),cx,cy,K)
        if t>3.35:
            # the patella-free knee is shown at the matching angle
            tt=t if t>=3.95 else 3.95+(t-3.95)*.35
            paste(cv,knee(max(3.2,tt)),cx,cy,K,sm((t-3.35)/.6))
        an=knee(t)[2]
        if an:
            label(cv,t,7.2,12.0,'Togʻay',P(an,'hcart',cx,cy,K),70,560,(214,232,240));label(cv,t,9.1,12.0,'Menisk',P(an,'men',cx,cy,K),60,1230,(70,165,205))
            label(cv,t,15.1,20.8,'Suyak ochilib qolgan',P(an,'cart',cx,cy,K),650,520,RED,True)
            label(cv,t,22.2,27.3,'Oraliq toraygan',P(an,'gap',cx,cy,K),600,1260,RED);label(cv,t,23.8,27.3,'Oʻsimta',P(an,'spur',cx,cy,K),850,600,RED)
    elif t<38.6:
        k=5956+1650+1400+350;fd=(mix(230,300,s5),mix(430,420,s5),mix(1400,1130,s5),mix(1600,1290,s5))
        if s6<1: paste(cv,knee(max(3.2,min(12.3,11.8-(t-27.4)*.9))),mix(-300,268,s5)-600*s6,mix(cy,800,s5),4650,1-s6,fd,(0,540))
        paste(cv,knee(t),mix(mix(cx,808,s5),540,s6),mix(cy,mix(800,740,s6),s5),mix(mix(k,4650,s5),6000,s6),(1-.35*s6)*(1-end),fd)
        def two(D,o):
            for X,T_,C in((270,'Sogʻlom',GRN),(810,'Artroz',RED)):
                w=D.textlength(T_,font=F(38,'Bold'));D.rounded_rectangle([X-w/2-30,262,X+w/2+30,330],34,fill=C);D.text((X,296),T_,font=F(38,'Bold'),fill='white',anchor='mm')
            D.line([(540,350),(540,1250)],fill=(90,120,135),width=2)
        layer(cv,IN(t,27.8,31.8),two)
        for j,(T_,a) in enumerate((('Yosh',27.7),('Ortiqcha vazn',28.6),('Eski jarohat',29.8))):
            def r(D,o,j=j,T_=T_):
                ws=[180,330,300];X=[60,270,630][j]+0;D.rounded_rectangle([X+15,1330,X+15+ws[j],1410],40,fill=(16,34,46),outline=GOLD,width=3);D.text((X+15+ws[j]/2,1370),T_,font=F(37,'Bold'),fill='white',anchor='mm')
            layer(cv,IN(t,a,31.7,.25),r)
        for j,(T_,a) in enumerate((('Tez-tez ogʻriq',32.5),('Ertalab qotib qolish',33.7),('Shish',35.2))):
            def r(D,o,j=j,T_=T_,a=a):
                Y=1130+j*125;X=170-30*(1-sm((t-a)/.3));D.rounded_rectangle([X,Y,X+740,Y+102],26,fill=(16,34,46,235),outline=(90,120,135),width=2);D.ellipse([X+28,Y+25,X+80,Y+77],fill=RED);D.text((X+54,Y+51),'!',font=F(38,'Bold'),fill='white',anchor='mm');D.text((X+112,Y+51),T_,font=F(44),fill='white',anchor='lm')
            layer(cv,IN(t,a,38.0,.25),r)
    if end>0:
        def ec(D,o):
            dy=int(30*(1-end));D.rounded_rectangle([250,300+dy,830,880+dy],60,fill=(250,250,247));l=LOGO.resize((500,500),3);o.alpha_composite(l,(290,340+dy))
            D.text((540,985+dy),'Fizioterapiya klinikasi',font=F(44),fill=SUB,anchor='mm')
            D.text((540,1100+dy),'+998 93 963 10 95',font=F(72,'Bold'),fill=GOLD,anchor='mm')
            D.text((540,1215+dy),'Buxoro viloyati, Vobkent tumani, Ziyo koʻchasi',font=F(37,'Medium'),fill='white',anchor='mm')
            D.text((540,1275+dy),'Moʻljal: Vobkent TTB, 888 Apteka',font=F(34,'Regular'),fill=SUB,anchor='mm')
            D.text((540,1365+dy),'t.me/HabibulloShams',font=F(38),fill=(130,190,235),anchor='mm')
        layer(cv,end,ec)
    title(cv,t,-1,4.5,'Tizzangiz\nogʻriydimi?');title(cv,t,4.9,11.9,'Togʻay suyakni asraydi',('SOGʻLOM TIZZA',GRN));title(cv,t,12.2,15.4,'Togʻay yemiriladi',('ARTROZ',RED))
    title(cv,t,15.7,20.7,'Boshida ogʻrimasligi mumkin',('ARTROZ',RED),'Togʻayda ogʻriq sezuvchi nerv yoʻq');title(cv,t,21.0,27.3,'Suyaklar yaqinlashadi',('ARTROZ',RED))
    title(cv,t,27.7,31.6,'Xavfni nima oshiradi?');title(cv,t,31.9,35.9,'Eʼtibor bering');title(cv,t,36.1,37.9,'Shifokorga\nmurojaat qiling')
    caption(cv,t)
    ImageDraw.Draw(cv).text((60,1858),'3D model: Z-Anatomy / BodyParts3D (DBCLS), CC BY-SA 4.0, oʻzgartirilgan',font=F(20,'Regular'),fill=(120,140,153))
    return cv.convert('RGB')
if __name__=='__main__':
    if sys.argv[1]=='t':
        ts=[float(v) for v in sys.argv[2].split(',')];o=Image.new('RGB',(405*len(ts),720))
        for i,t in enumerate(ts): o.paste(frame(int(t*FPS)).resize((405,720)),(405*i,0))
        o.save('ft.jpg')
    else:
        P_=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','v3.mp4'],stdin=subprocess.PIPE)
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(4) as ex:
            for z in ex.map(frame,range(N),chunksize=4): P_.stdin.write(z.tobytes())
        P_.stdin.close();P_.wait()
        inp=['-i','ovoz.mp3'];fc=[f'[1]aresample=48000,aformat=channel_layouts=stereo,volume=1.4,adelay={int(OFF*1000)}:all=1[v]']
        for j,(f,t,v) in enumerate(EV): inp+=['-i',f'sfx/{f}.mp3'];fc.append(f'[{j+2}]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={int(t*1000)}:all=1[a{j}]')
        fc=';'.join(fc)+';[v]'+''.join(f'[a{j}]' for j in range(len(EV)))+f'amix={len(EV)+1}:normalize=0,alimiter=limit=0.84:level=0,apad,atrim=0:{DUR}[a]'
        subprocess.run(['ffmpeg','-v','error','-y','-i','v3.mp4',*inp,'-filter_complex',fc,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[2]],check=True)
