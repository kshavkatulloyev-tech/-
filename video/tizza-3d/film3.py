import math,sys,json,os,subprocess,bisect,re,functools
VAR=os.environ.get('VAR','B')
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from job import A
W,H=1080,1920;FPS=30;DUR=45.5;N=int(DUR*FPS);OFF=.3;D=1.9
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
    b_=min(fade[3],y0+h-4);t_=max(fade[0],y0+4);fade=(t_,max(fade[1],t_+130),min(fade[2],b_-190),b_)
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
CAP=[];g=[];FIRST=next(i for i,z in enumerate(WD) if z['start']>2.75)
for i,(w,z) in enumerate(zip(TX,WD)):
    g.append((w,z['start']+OFF-(1.3 if i<FIRST else 0)))
    if len(' '.join(q[0] for q in g))>=22 or w[-1] in '.?!' or (w[-1]==',' and len(g)>1) or i==len(TX)-1 or len(' '.join([q[0] for q in g]+[TX[i+1]]))>30: CAP.append(g);g=[]
CS=[z[0][1] for z in CAP]
def caption(cv,t):
    i=bisect.bisect(CS,t+.05)-1
    if i<0: return
    e=CS[i+1] if i+1<len(CS) else WD[-1]['end']+OFF+.4
    if CS[i]<2.6 and e>2.9: e=WD[FIRST-1]['end']+OFF-1.3+.5
    def f(D,o):
        z=CAP[i];s=' '.join(q[0] for q in z);f_=fit(D,s,lambda k:F(k,'Bold'),56,960);X=540-D.textlength(s,font=f_)/2
        cur=max([k for k,q in enumerate(z) if q[1]<=t+.05] or [0])
        for k,q in enumerate(z): D.text((X,1570),q[0],font=f_,fill=GOLD if k==cur else (255,255,255),stroke_width=6,stroke_fill=(8,14,20));X+=D.textlength(q[0]+' ',font=f_)
    if t<e: layer(cv,sm((t-CS[i]+.08)/.1),f)
LOGO=Image.open('logo/logo-gold-spine.png').convert('RGBA')
def P(an,k,cx,cy,K): return (cx+(an[k][0]-.5)*.205*9/16*K,cy+(an[k][1]-.5)*.205*K)

EV=[('whoosh_1',5.0,.34),('pop_2',5.55,.3),('pop_1',9.2,.3),('pop_1',11.1,.3),('whoosh_2',13.9,.22),('pop_1',17.1,.3),('pop_1',24.2,.3),('pop_1',25.8,.3),('whoosh_1',29.3,.28),('pop_1',29.6,.3),('pop_1',30.5,.3),('pop_1',31.7,.3),('whoosh_2',33.5,.25),('pop_1',34.5,.3),('pop_1',35.6,.3),('pop_1',37.2,.3),('whoosh_1',39.9,.28),('chime_1',40.4,.16)]+([('pop_2',10.7,.2)] if VAR=='B' else [])
# ---- voice envelope and mouth shapes (film clock)
AU=np.fromfile('ovoz.f32','f4');E0=np.array([np.sqrt((AU[max(0,i*533-400):i*533+400]**2).mean()) for i in range(len(AU)//533)]);E0/=np.percentile(E0,95)
def aclock(t): return t-.9 if t<4.0 else t-2.2
def env(t):
    u=aclock(t);u=min(u,2.72) if t<4.0 else u
    i=int(u*30);return float(min(1,E0[i])) if 0<=i<len(E0) else 0.
VOW={'a':(1.,1.),'e':(.6,1.05),'i':(.42,1.08),'o':(.7,.72),'u':(.45,.66)}
MK=[]
for w,z in zip(TX,WD):
    L=[c for c in w.lower() if c.isalpha() or c=='ʻ'];n=max(1,len(L));dt=(z['end']-z['start'])/n
    for j,c in enumerate(L):
        v=VOW.get(c,(0.,1.) if c in 'mbp' else (.22,1.))
        if c!='ʻ': MK.append((z['start']+(j+.5)*dt,)+v)
MT=np.array([m[0] for m in MK]);MO=np.array([m[1] for m in MK]);MW=np.array([m[2] for m in MK])
def mouth(t):
    u=aclock(t);g=np.exp(-((MT-u)/.045)**2/2);k=g.sum()
    if k<.05: return 0.,1.
    return float(min(1,1.45*(g*MO).sum()/k*min(1,env(t)*2.4)*min(1,k))),float((g*MW).sum()/k)
AV=[cv2.cvtColor(cv2.imread(f'av/t{i}.png',-1),cv2.COLOR_BGRA2RGBA) for i in(0,1)]
MX,MYU,MYL=435.,491.,522.     # mouth centre, lower edge of the upper lip, upper edge of the lower lip
GY,GX=np.mgrid[0:1200,0:1088].astype('f4')
def ss(v): v=np.clip(v,0,1);return v*v*(3-2*v)
def avatar(t):
    m,wd=mouth(t);src=AV[1] if m>.1 else AV[0]
    # head tilt about the neck and a slow hand lift
    th=.022*math.sin(t*1.1)+.014*math.sin(t*2.3+1);wh=1-ss((GY-480)/170);wa=ss((GX-770)/190)*ss((1090-GY)/260)
    dx,dy=GX-440,GY-600;x=GX-wh*(-th*dy);y=GY-wh*(th*dx)-wh*3*math.sin(t*1.7)-wa*14*math.sin(t*1.5+.6);x=x-wa*8*math.sin(t*1.5)
    if m>.1:
        m=max(.16,min(1,m));ww=np.clip(1-((x-MX)/(78*wd))**2,0,1);G=(MYL-MYU)*ww;gp=G*m
        in_=(y>MYU)&(y<MYU+gp);bl=y>=MYU+gp
        tp=1-ss((y-(MYU+40))/110);jaw=np.clip(1-((x-MX)/170)**2,0,1)
        y=np.where(in_,MYU+(y-MYU)/m,np.where(bl,y+(G*(1-m))*tp,y)).astype('f4')
        if abs(wd-1)>.02:
            r=np.exp(-((x-MX)/95)**2-((y-506)/45)**2);x=(x+(x-MX)*(1/wd-1)*r).astype('f4')
    o=cv2.remap(src,x.astype('f4'),y.astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    b=t%3.7;bl=1-abs(b-.09)/.09 if b<.18 else 0
    if bl>.3:
        for ex,ey in((368,342),(510,345)):
            c=math.cos(th);s_=math.sin(th);qx=440+(ex-440)*c-(ey-600)*s_;qy=600+(ex-440)*s_+(ey-600)*c+3*math.sin(t*1.7)
            sk=tuple(int(v) for v in np.median(src[372:380,ex-20:ex+20,:3].reshape(-1,3),0))+(255,)
            cv2.ellipse(o,(int(qx),int(qy)),(37,19),0,0,360,sk,-1,cv2.LINE_AA);cv2.ellipse(o,(int(qx),int(qy)+2),(36,13),0,8,172,(42,28,26,255),5,cv2.LINE_AA)
    a=o[...,3].astype('f4')*np.clip((1200-GY)/130,0,1);o[...,3]=a.astype('u1');return Image.fromarray(o,'RGBA')
CW,CH=500,312
VZ=Image.open('/root/.claude/uploads/7baf9f74-60eb-5c10-8110-e16a4b3213ba/f011454d-image.png').convert('RGBA').resize((CW,CH),3)
_m=Image.new('L',(CW*3,CH*3));ImageDraw.Draw(_m).rounded_rectangle([0,0,CW*3-1,CH*3-1],66,fill=255);VZ.putalpha(_m.resize((CW,CH),3))
CX,CY=290,1350
def waves(cv,t,al):
    if al<=0: return
    o=Image.new('RGBA',(W,H));D=ImageDraw.Draw(o)
    for k in range(4):
        p=((t/1.5)+k/4)%1;e=env(max(0,t-p*.35));g=6+p*92;A_=int(255*al*(1-p)**1.1*min(1,.16+e*1.3))
        D.rounded_rectangle([CX-CW/2-g,CY-CH/2-g,CX+CW/2+g,CY+CH/2+g],22+g*.9,outline=(130,205,245,A_),width=max(3,int(9-5*p)))
    cv.alpha_composite(o)
FL0,FL1=5.35,6.0       # B: the card turns over into the avatar, which stays 5 s; A: the avatar opens the film
OUT0=10.7 if VAR=='B' else 4.75;IN1=DUR-5.0
AS=.46
def stand(cv,t,c):
    c=max(.02,c);im=avatar(t).resize((max(2,int(1088*AS*c)),int(1200*AS)),Image.LANCZOS)
    lay=Image.new('RGBA',(W,H));lay.paste(im,(int(CX-40-im.width/2),int(1562-1200*AS)));cv.alpha_composite(lay)
def presenter(cv,t):
    if t>=IN1-.02: return stand(cv,t,math.sin(math.pi/2*c01((t-IN1+.05)/.35)))
    if t>=OUT0+.35: return
    out=math.cos(math.pi/2*c01((t-OUT0)/.35))
    if VAR=='A': return stand(cv,t,out)
    f=c01((t-FL0)/(FL1-FL0));waves(cv,t,sm((t-.25)/.4)*(1-sm((t-FL0+.15)/.25)))
    if f<.5:
        q=sm((t-.1)/.4);c=max(.02,math.cos(math.pi*f));im=VZ.resize((max(2,int(CW*c)),CH),3)
        if q<1: im.putalpha(im.getchannel('A').point(lambda v:int(v*q)))
        cv.alpha_composite(im,(int(CX-im.width/2),int(CY-CH/2+40*(1-q))))
    else: stand(cv,t,min(-math.cos(math.pi*f),out))
PT=[0,1.9,2.6,5.3,7.0];PV=[0,2.6,4.2,9.95,10.]
def patient(t,s,cx,cy):
    i=int(max(1,min(241,round(np.interp(t,PT,PV)*24)+1)));im=cv2.cvtColor(cv2.imread(f'pf/{i:04d}.jpg'),cv2.COLOR_BGR2RGB)
    if s>1.001: im=cv2.warpAffine(im,np.float32([[s,0,cx-KX*s],[0,s,cy-KY*s]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return im
KX,KY=520,1075         # the knee under the hand in the last frames of the clip
YY,XX=np.mgrid[0:H,0:W]
VG=np.interp(np.arange(H),(1380,1700,1920),(1,.55,.45))[:,None,None]
def frame(n):
    T=n/FPS;t=T-D;cv=BG.copy();s0=c01((T-4.7)/1.75);dive=1+2.3*s0**2.2
    R_=1500*c01((T-5.25)/1.15)**1.7
    fr=sm((T-OUT0-.1)/.9) if VAR=='B' else 1.;K=mix(.88,1,fr)*(5956+1650*sm((t-3)/2.6)+1400*sm((t-4.4)/3)+350*sm((t-12)/14));cx,cy=mix(640,525,fr),mix(790,880,fr);s5=sm((t-27.4)/.7);s6=sm((t-31.6)/.7);end=sm((t-37.9)/.5)
    kx,ky=mix(KX,cx,sm((T-4.7)/1.6)),mix(KY,cy,sm((T-4.7)/1.6))
    if t<27.4:
        if T>5.2:
            kk=K*mix(.72,1,sm((T-5.2)/1.3))
            if t<4.95: paste(cv,spin(mix(2,A(4.95),1-(1-c01((t-3.3)/1.65))**1.7)),kx,ky,kk)
            if t>4.3: paste(cv,knee(t if t>=4.95 else 4.95+(t-4.95)*.35),kx,ky,kk,sm((t-4.3)/.6))
        if T<6.45:
            im=patient(T,dive,kx,ky).astype('f4')*VG
            if R_>0:
                d=np.hypot(XX-kx,(YY-ky)*.8);m=np.clip((d-R_)/(60+R_*.45)+.5,0,1)[...,None]*(1-sm((T-6.0)/.4))
                glow=np.exp(-((d-R_)/(30+R_*.12))**2)[...,None]*np.array([70,130,160])*(1-sm((T-5.7)/.5))
                im=np.asarray(cv.convert('RGB'))*(1-m)+im*m+glow
            cv=Image.fromarray(im.clip(0,255).astype('u1')).convert('RGBA')
        an=knee(t)[2] if t>4.9 else {}
        if an:
            q=lambda k:P(an,k,cx,cy,K)
            label(cv,t,7.2,12.0,'Togʻay',q('hcart'),60,500,(214,232,240));label(cv,t,9.1,12.0,'Menisk',q('men'),60,1230,(70,165,205))
            label(cv,t,15.1,20.8,'Suyak ochilib qolgan',q('cart'),650,520,RED,True)
            label(cv,t,22.2,27.3,'Oraliq toraygan',q('gap'),600,1260,RED);label(cv,t,23.8,27.3,'Oʻsimta',q('spur'),850,600,RED)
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
        def ec(D_,o):
            dy=int(30*(1-end));D_.rounded_rectangle([335,150+dy,745,560+dy],50,fill=(250,250,247));o.alpha_composite(LOGO.resize((370,370),3),(355,170+dy))
            D_.text((540,622+dy),'Fizioterapiya klinikasi',font=F(42),fill=SUB,anchor='mm')
            D_.text((540,720+dy),'+998 93 963 10 95',font=F(72,'Bold'),fill=GOLD,anchor='mm')
            D_.text((540,820+dy),'Buxoro viloyati, Vobkent tumani, Ziyo koʻchasi',font=F(37,'Medium'),fill='white',anchor='mm')
            D_.text((540,878+dy),'Moʻljal: Vobkent TTB, 888 Apteka',font=F(34,'Regular'),fill=SUB,anchor='mm')
            D_.text((540,950+dy),'t.me/HabibulloShams',font=F(38),fill=(130,190,235),anchor='mm')
        layer(cv,end,ec)
    title(cv,t,4.9,11.9,'Togʻay suyakni asraydi',('SOGʻLOM TIZZA',GRN));title(cv,t,12.2,15.4,'Togʻay yemiriladi',('ARTROZ',RED))
    title(cv,t,15.7,20.7,'Boshida ogʻrimasligi mumkin',('ARTROZ',RED),'Togʻayda ogʻriq sezuvchi nerv yoʻq');title(cv,t,21.0,27.3,'Suyaklar yaqinlashadi',('ARTROZ',RED))
    title(cv,t,27.7,31.6,'Xavfni nima oshiradi?');title(cv,t,31.9,35.9,'Eʼtibor bering');title(cv,t,36.1,37.9,'Shifokorga\nmurojaat qiling')
    presenter(cv,T);caption(cv,t)
    if T>5.2: layer(cv,sm((T-5.6)/.5),lambda D_,o:D_.text((60,1858),'3D model: Z-Anatomy / BodyParts3D (DBCLS), CC BY-SA 4.0, oʻzgartirilgan',font=F(20,'Regular'),fill=(120,140,153)))
    return cv.convert('RGB')
if __name__=='__main__':
    if sys.argv[1]=='t':
        ts=[float(v) for v in sys.argv[2].split(',')];o=Image.new('RGB',(405*len(ts),720))
        for i,t in enumerate(ts): o.paste(frame(int(t*FPS)).resize((405,720)),(405*i,0))
        o.save('ft.jpg')
    else:
        if sys.argv[1]!='mix':
            P_=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p',f'v5{VAR}.mp4'],stdin=subprocess.PIPE)
            from concurrent.futures import ProcessPoolExecutor
            with ProcessPoolExecutor(4) as ex:
                for z in ex.map(frame,range(N),chunksize=4): P_.stdin.write(z.tobytes())
            P_.stdin.close();P_.wait()
        inp=['-i','ovoz.mp3'];fc=['[1]aresample=48000,aformat=channel_layouts=stereo,volume=1.4,asplit[p][q];[p]atrim=0:2.72,afade=t=out:st=2.66:d=0.06,adelay=900:all=1[p1];[q]atrim=2.72,asetpts=PTS-STARTPTS,afade=t=in:d=0.03,adelay=4920:all=1[q1];[p1][q1]amix=2:normalize=0[v]']
        for j,(f,t,v) in enumerate(EV): inp+=['-i',f'sfx/{f}.mp3'];fc.append(f'[{j+2}]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={int(t*1000)}:all=1[a{j}]')
        fc=';'.join(fc)+';[v]'+''.join(f'[a{j}]' for j in range(len(EV)))+f'amix={len(EV)+1}:normalize=0,alimiter=limit=0.84:level=0,apad,atrim=0:{DUR}[a]'
        subprocess.run(['ffmpeg','-v','error','-y','-i',f'v5{VAR}.mp4',*inp,'-filter_complex',fc,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[2]],check=True)
