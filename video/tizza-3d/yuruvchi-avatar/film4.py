import os,sys,math,json,subprocess,functools,bisect
os.environ['VAR']='B'
from film3 import *
import film3,acts
PRE=1.8;TOT=DUR+PRE;NF=int(TOT*FPS)
M7=functools.lru_cache(None)(lambda s:ImageFont.truetype('fonts/m700.ttf',s));M9=functools.lru_cache(None)(lambda s:ImageFont.truetype('fonts/m900.ttf',s));AR=functools.lru_cache(None)(lambda s:ImageFont.truetype('fonts/arch.ttf',s))
hw=lambda s:s.replace('ʻ','‘').replace('ʼ','’')
WHT=(231,240,249);S3,S4,S5,S6,S7=6.85,13.85,29.3,33.75,40.2
rng=np.random.default_rng(4)
def fbm(o=5,s=5):
    a=np.zeros((H,W),'f4')
    for k in range(o): n=2**k*s;a+=cv2.resize(rng.random((int(n*1.78)+2,n+2)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)/2**k
    a-=a.min();return a/a.max()
f1=fbm()[...,None];f2=fbm(6,9)[...,None];PAPER=np.array([24,46,104])*(1-f1)+np.array([40,86,160])*f1;PAPER+=(f2-.5)*26+rng.normal(0,2.2,(H,W,1))
for yy in range(0,H,60): PAPER[yy]+=9
for xx in range(0,W,60): PAPER[:,xx]+=9
for yy in(642,1281): PAPER[yy-2:yy+1]+=16;PAPER[yy+1:yy+3]-=12
PAPER[:,540:542]+=12;PAPER=PAPER.clip(0,255).astype('u1')
DEEP=BG
# ---- knee as a drawing: edges of the normal and part passes, 45 degree hatching on the shaded side
def art(k):
    n=np.asarray(Image.open(f'line_{k}_n.png').convert('RGBA').resize((1080,1920),3)).astype('f4');i=np.asarray(Image.open(f'line_{k}_i.png').convert('RGBA').resize((1080,1920),3)).astype('f4')
    n=cv2.GaussianBlur(n,(0,0),1.2);g=lambda c:np.hypot(cv2.Sobel(c,cv2.CV_32F,1,0),cv2.Sobel(c,cv2.CV_32F,0,1))
    e1=sum(g(n[...,c]) for c in range(3));e2=sum(g(cv2.GaussianBlur(i[...,c],(0,0),1)) for c in(0,1,3))
    L=np.clip((e2-60)/90,0,1);L=np.maximum(L,.85*np.clip((e1-(70 if k=='h' else 95))/90,0,1))
    sh=(n[...,0]/255*.75+n[...,1]/255*.4);Y_,X_=np.mgrid[0:1920,0:1080];ht=((X_+Y_)%13<1.6)*(n[...,3]>200)*np.clip((.52-sh)/.12,0,1)*.5
    return cv2.GaussianBlur(np.maximum(L,ht).astype('f4'),(0,0),.7)
ART={k:art(k) for k in 'hd'};LA={k:json.load(open(f'line_{k}.json')) for k in 'hd'}
AF,AY=.86,-60;AXK={'h':150,'d':-95}
def ln(D_,pts,k,w=4,col=WHT):
    if k<=0: return
    L=[math.dist(a,b) for a,b in zip(pts,pts[1:])];r=sum(L)*min(1,k)
    for (a,b),l in zip(zip(pts,pts[1:]),L):
        f=min(1,r/max(l,1e-6));D_.line([a,(mix(a[0],b[0],f),mix(a[1],b[1],f))],fill=col,width=w);r-=l
        if r<=0: break
def wr(D_,xy,txt,f,k,anchor='lm',col=WHT):
    txt=hw(txt);q=txt[:max(0,round(len(txt)*min(1,k)))];w=D_.textlength(txt,font=f);X=xy[0]-(w/2 if anchor[0]=='m' else 0);D_.text((X,xy[1]),q,font=f,fill=col,anchor='l'+anchor[1])
def capt(t):
    i=bisect.bisect(CS,t+.05)-1
    if i<0: return None
    e=CS[i+1] if i+1<len(CS) else WD[-1]['end']+OFF+.4
    if CS[i]<2.6 and e>2.9: e=WD[FIRST-1]['end']+OFF-1.3+.5
    return (i,CAP[i]) if t<e else None
def izoh(D_,T,n0):
    T=min(T,40.05)
    c=capt(T-D);D_.rectangle([68,1570,1012,1712],outline=WHT,width=5);D_.rectangle([80,1582,1000,1700],outline=WHT,width=2);D_.line([(262,1582),(262,1700)],fill=WHT,width=3)
    if c:
        i,z=c;s=hw(' '.join(q[0] for q in z));f=fit(D_,s,AR,58,700);wr(D_,(631,1641),s,f,(T-D-CS[i]+.05)/.35,'mm');D_.text((171,1641),f'IZOH {max(1,i-n0+1)}',font=AR(36),fill=WHT,anchor='mm')
def sheet(T,k,a0,ttl):
    im=PAPER.astype('f4').copy();A_=cv2.warpAffine(ART[k],np.float32([[AF,0,AXK[k]],[0,AF,AY]]),(W,H))
    p=c01((T-a0+.3)/1.25);yy=np.arange(H)[:,None]+60*np.sin(np.arange(W)/90)[None];rv=np.clip((p*1900-yy)/120,0,1);nib=np.exp(-((p*1900-60-yy)/50)**2)*(p<1)
    fd=np.interp(np.arange(H),(1330,1440),(1,0))[:,None]*np.interp(np.arange(H),(50,74),(0,1))[:,None];A_=A_*rv*fd*(1+nib);im=im*(1-A_[...,None].clip(0,1))+np.array(WHT)*A_[...,None]+(A_*nib*60)[...,None]
    cv=Image.fromarray(im.clip(0,255).astype('u1')).convert('RGBA');D_=ImageDraw.Draw(cv)
    ln(D_,[(34,60),(1046,60),(1046,1860),(34,1860),(34,60)],(T-a0+.25)/.8,5);return cv,D_
AP=lambda k,n:(LA[k][n][0]*1080*AF+AXK[k],LA[k][n][1]*1920*AF+AY)
def ball(D_,T,a,p,c,num,txt):
    k=(T-a)/.4
    if k<=0: return
    D_.ellipse([p[0]-8,p[1]-8,p[0]+8,p[1]+8],fill=WHT);d=math.dist(p,c);e=(c[0]-(c[0]-p[0])*40/d,c[1]-(c[1]-p[1])*40/d);ln(D_,[p,e],k,4)
    if k>.8: D_.ellipse([c[0]-40,c[1]-40,c[0]+40,c[1]+40],outline=WHT,width=5);D_.text(c,str(num),font=AR(44),fill=WHT,anchor='mm')
    wr(D_,(c[0],c[1]+(-72 if num==1 else 72)),txt,AR(46),k-.8,'mm')
def bp1(T):
    cv,D_=sheet(T,'h',S3,'');ball(D_,T,8.6,AP('h','hcart'),(968,330),1,'togʻay');ball(D_,T,10.4,AP('h','men'),(640,1215),2,'menisk')
    wr(D_,(540,1512),'1-CHIZMA: SOGʻLOM TIZZA',AR(60),(T-S3-.5)/.7,'mm');izoh(D_,T,bisect.bisect(CS,S3-D+.1)-1);return cv
def box(D_,x,y,T,a,b,txt,red=False):
    if T<a: return
    D_.rectangle([x,y,x+62,y+62],fill=(30,62,126))
    ln(D_,[(x,y),(x+62,y),(x+62,y+62),(x,y+62),(x,y)],(T-a)/.25,5);wr(D_,(x+84,y+31),txt,AR(40),(T-a-.1)/.35)
    ln(D_,[(x+10,y+30),(x+27,y+50),(x+72,y-12)],(T-b)/.2,9)
STAMP=None
def stamp():
    global STAMP
    if STAMP is None:
        im=Image.new('RGBA',(900,230));D_=ImageDraw.Draw(im);R_=(232,62,48,255);D_.rounded_rectangle([8,8,891,221],22,outline=R_,width=13);D_.rounded_rectangle([30,30,869,199],12,outline=R_,width=4);D_.text((450,116),'SHIFOKORGA!',font=M9(108),fill=R_,anchor='mm')
        a=np.asarray(im).copy();n=cv2.resize(np.random.default_rng(2).random((115,450)).astype('f4'),(900,230),interpolation=cv2.INTER_CUBIC);a[...,3]=(a[...,3]*np.clip(1.25-np.clip(n-.62,0,1)*3,.35,1)).astype('u1');STAMP=Image.fromarray(a,'RGBA').resize((702,180),3).rotate(9,expand=True,resample=3)
    return STAMP
def bp2(T):
    im,D_=sheet(T,'d',S5,'');sw=T>=S6
    if not sw:
        wr(D_,(540,1512),'2-CHIZMA: XAVF OMILLARI',AR(60),(T-S5-.4)/.6,'mm')
        for j,(s,a) in enumerate((('Yosh',29.6),('Ortiqcha vazn',30.55),('Eski jarohat',31.7))): box(D_,668,215+j*92,T,a,a+.35,s)
    else:
        wr(D_,(540,1512),'3-CHIZMA: BELGILAR',AR(60),(T-S6)/.5,'mm')
        for j,(s,a) in enumerate((('Tez-tez ogʻriq',34.5),('Ertalab qotish',35.7),('Shish',37.2))): box(D_,668,215+j*92,T,a,a+.35,s)
        g,q=AP('d','gap');z=.5+.5*math.sin(T*6);r=46+14*z
        for w,al in((14,70),(6,230)): D_.ellipse([g-r-w/2,q-r-w/2,g+r+w/2,q+r+w/2],outline=(232,62,48),width=w//2+2)
    izoh(D_,T,bisect.bisect(CS,S5-D+.1)-1-0)
    if T>38.75:
        k=c01((T-38.75)/.14);s=mix(2.1,1,k);st=stamp();st=st.resize((int(st.width*s),int(st.height*s)),2);
        if k<1: st.putalpha(st.getchannel('A').point(lambda v:int(v*k)))
        im.alpha_composite(st.crop((max(0,st.width//2-440),0,min(st.width,st.width//2+600),st.height)) if s>1.05 else st,(max(0,int(420-st.width/2)),max(0,int(1190-st.height/2))))
    return im
# ---- dark 3D scene
PR=np.random.default_rng(7).random((90,5))
def dust(cv,T,al=1):
    o=Image.new('RGBA',(W,H));D_=ImageDraw.Draw(o)
    for a,b,c,d,e in PR:
        X=(a*W+T*(8+20*d))%W;Y=(b*H-T*(10+25*c))%H;r=1.5+4*c*c;D_.ellipse([X-r,Y-r,X+r,Y+r],fill=(150,200,225,int(al*(30+70*d))))
    cv.alpha_composite(o.filter(ImageFilter.GaussianBlur(1.2)))
def word(cv,T,k,a,b,cx,cy,s=1.):
    if not a<=T<b: return
    i=min(59,int((T-a)*30));im=Image.open(f'let/{k}/{i:03d}.png');q=sm((b-T)/.18);s*=.6+.4*q
    if q<1: im.putalpha(im.getchannel('A').point(lambda v:int(v*q)))
    im=im.resize((int(1000*s),int(300*s)),3);y=cy+(4*math.sin((T-a)*2.2) if i==59 else 0);cv.alpha_composite(sh_(im),(max(0,int(cx-im.width/2-20)),int(y-im.height/2-20)))
def sh_(im,o=(6,12),bl=9,al=.6):
    b=Image.new('RGBA',(im.width+40,im.height+40));s=Image.new('L',b.size);s.paste(im.getchannel('A'),(20+o[0],20+o[1]));s=s.filter(ImageFilter.GaussianBlur(bl)).point(lambda v:int(v*al));b.paste((4,8,14,255),(0,0),s);b.putalpha(s);b.alpha_composite(im,(20,20));return b
AVF=sorted(int(f[:4]) for f in os.listdir('avr') if f[4:]=='.png' and f[:4].isdigit())
def doc(cv,T,y=None,s=1.,c=1.,x=None):
    p=where(T);x=p[0] if x is None else x;y=p[1] if y is None else y
    if not AVF: return
    n=round(T*30);i=max(0,bisect.bisect(AVF,n)-1);im=Image.open(f'avr/{AVF[i]:04d}.png').convert('RGBA')
    o=Image.new('RGBA',(W,H));ImageDraw.Draw(o).ellipse([x-135*s*c,y-26*s,x+135*s*c,y+22*s],fill=(0,4,14,150));cv.alpha_composite(o.filter(ImageFilter.GaussianBlur(12)))
    w,h=max(2,int(600*s*c)),int(666*s);im=im.resize((w,h),3) if (w,h)!=im.size else im;lay=Image.new('RGBA',(W,H));lay.paste(im,(int(x-w/2),int(y-630*s)));cv.alpha_composite(lay)
UPY,DNY=1245,1430
def where(T):       # x, feet height, on-ledge amount
    x=acts.pos(T);X=170+(x-215)*735/647
    if T<13.95: return 170,UPY
    if T>=S7: return x,1400
    def hop(a,y0,y1,k): return mix(y0,y1,sm(k))-70*math.sin(math.pi*c01(k))
    if T<15.65: return X,hop(0,DNY,UPY,(T-15.3)/.32) if T>15.3 else DNY
    if T<22.62: return X,UPY
    if T<22.94: return X,hop(0,UPY,DNY,(T-22.62)/.32)
    if T<24.95: return X,DNY
    if T<25.27: return X,hop(0,DNY,UPY,(T-24.95)/.32)
    return X,UPY
def ledge(cv,x,y,k,draw=False):
    if k<=.01: return
    o=Image.new('RGBA',(W,H));D_=ImageDraw.Draw(o);w=150*k
    if draw:
        D_.rectangle([x-w,y,x+w,y+26],fill=(30,62,126,255),outline=WHT+(255,),width=4)
        for q in range(int(-w)+8,int(w)-14,16): D_.line([(x+q,y+24),(x+q+14,y+3)],fill=WHT+(150,),width=2)
    else:
        D_.ellipse([x-w,y-4,x+w,y+48],fill=(24,52,74,255));D_.ellipse([x-w,y-20,x+w,y+32],fill=(58,104,134,255),outline=(170,215,238,255),width=4)
    cv.alpha_composite(o)
LX=lambda T:(170,sm((T-15.0)/.25)*sm((23.3-T)/.25)) if T<23.9 else (905,sm((T-24.6)/.25))
def sparks(cv,T,a,p,n=16,col=(255,170,70)):
    u=T-a
    if not 0<u<.9: return
    o=Image.new('RGBA',(W,H));D_=ImageDraw.Draw(o);g=np.random.default_rng(int(a*100))
    for an,v,z in g.random((n,3)):
        an*=6.283;d=(60+260*v)*(1-(1-u/.9)**2.5);X,Y=p[0]+math.cos(an)*d,p[1]+math.sin(an)*d+70*u*u;r=(5+11*z)*(1-u/.9);D_.polygon([(X,Y-r*1.7),(X+r*.4,Y-r*.4),(X+r*1.7,Y),(X+r*.4,Y+r*.4),(X,Y+r*1.7),(X-r*.4,Y+r*.4),(X-r*1.7,Y),(X-r*.4,Y-r*.4)],fill=col+(255,))
    cv.alpha_composite(o)
def pulse(cv,T,p,al,col=(235,60,45)):
    if al<=0: return
    o=Image.new('RGBA',(W,H));D_=ImageDraw.Draw(o);D_.ellipse([p[0]-70,p[1]-60,p[0]+70,p[1]+60],fill=col+(int(120*al),));o=o.filter(ImageFilter.GaussianBlur(28));D_=ImageDraw.Draw(o)
    for k in(0,.5):
        q=(T*1.3+k)%1;r=24+90*q;D_.ellipse([p[0]-r,p[1]-r,p[0]+r,p[1]+r],outline=col+(int(230*al*(1-q)),),width=6)
    cv.alpha_composite(o)
def dark(T):
    t=T-D;cv=DEEP.copy();dust(cv,T);mv=sm((T-22.7)/2.0);K=7600+900*sm((t-12)/4)-1100*mv+500*sm((t-24)/3);cx,cy=mix(610,405,mv),mix(850,775,mv)
    im=knee(t);paste(cv,im,cx,cy,K,1,(120,320,1330,1530));q=lambda k:P(im[2],k,cx,cy,K)
    pulse(cv,T,q('cart'),IN(T,16.6,18.6));pulse(cv,T,q('gap'),IN(T,27.2,29.4))
    al=lambda *a,**k:label(cv,t,*a,**k)
    al(13.5,16.4,'Togʻay yupqalashadi',q('hcart'),600,330,RED,True);al(22.3,27.2,'Oraliq toraygan',q('gap'),60,430,RED);al(23.8,27.2,'Oʻsimta',q('spur'),730,350,RED)
    sparks(cv,T,17.0,q('cart'));sparks(cv,T,25.75,q('spur'),18,(255,120,70));sparks(cv,T,27.6,q('gap'),18,(255,80,60))
    lx,lk=LX(T);ledge(cv,lx,UPY,lk);doc(cv,T)
    for k,a,b in(('w2',14.0,16.3),('w3',16.75,18.5),('w4',18.95,20.6),('w5',24.0,25.6),('w6',25.7,27.25),('w7',27.35,29.3)): word(cv,T,k,a,b,540,1500 if k!='x' else 0,.86)
    return cv
VG0=np.interp(np.arange(H),(1250,1700,1920),(1,.45,.35))[:,None,None]
CX,CY=278,262;film3.CX,film3.CY=CX,CY;_S=.96
def intro(T):       # patient, card with sound waves, dive into the knee, the card turns into the doctor
    s0=c01((T-4.7)/1.75);dive=1+2.3*s0**2.2;R_=1500*c01((T-5.25)/1.15)**1.7;t=T-D
    kx,ky=mix(KX,565,sm((T-4.7)/1.6)),mix(KY,850,sm((T-4.7)/1.6));cv=DEEP.copy()
    if T>5.2: dust(cv,T);paste(cv,spin(mix(2,32,sm((T-5.2)/1.7))),kx,ky,7600*mix(.72,1,sm((T-5.2)/1.3)),1,(120,320,1330,1530))
    if T<6.45:
        im=patient(T,dive,kx,ky).astype('f4')*VG0
        if R_>0:
            d=np.hypot(XX-kx,(YY-ky)*.8);m=np.clip((d-R_)/(60+R_*.45)+.5,0,1)[...,None]*(1-sm((T-6.0)/.4));glow=np.exp(-((d-R_)/(30+R_*.12))**2)[...,None]*np.array([70,130,160])*(1-sm((T-5.7)/.5));im=np.asarray(cv.convert('RGB'))*(1-m)+im*m+glow
        cv=Image.fromarray(im.clip(0,255).astype('u1')).convert('RGBA')
    pk=sm((T-2.7)/1.9);pulse(cv,T,(mix(395,KX,pk),mix(1340,KY,pk)),IN(T,2.6,5.0))
    f=c01((T-FL0)/(FL1-FL0));waves(cv,T,sm((T-.25)/.4)*(1-sm((T-FL0+.15)/.25)));word(cv,T,'w1',2.0,5.0,540,1475,.95)
    fx=c01(f*2)**2*1.
    if f<.5:
        q=sm((T+.05)/.35);c=max(.02,math.cos(math.pi*f));im=VZ.resize((max(2,int(CW*c)),CH),3)
        if q<1: im.putalpha(im.getchannel('A').point(lambda v:int(v*q)))
        cv.alpha_composite(im,(int(mix(CX,170,fx)-im.width/2) if CX>im.width/2 else 28,int(mix(CY,560,fx)-CH/2-40*(1-q))))
    else: g=c01((T-5.67)/.36);yy=mix(850,UPY,g*g)-(26*math.sin(math.pi*c01((T-6.03)/.22)));ledge(cv,170,UPY,sm((T-5.7)/.25));doc(cv,T,yy,1,min(1,-math.cos(math.pi*f)+.02),170)
    if f>.45: sparks(cv,T,6.03,(170,UPY),20,(150,215,250))
    return cv
def contact(T):
    cv=DEEP.copy();dust(cv,T);a=(T-S7)*16-40;paste(cv,spin(max(-55,min(55,a))),840,560,4200,.95,(90,240,820,1000));k=sm((T-S7)/.4)
    o=Image.new('RGBA',(W,H));D_=ImageDraw.Draw(o);D_.rounded_rectangle([70,120,410,460],44,fill=(250,250,247));o.alpha_composite(LOGO.resize((306,306),3),(87,137))
    D_.text((70,505),'HABIBULLO SHAMS',font=M9(44),fill=GOLD,anchor='ls' if 0 else 'lm');D_.text((70,560),'Fizioterapiya klinikasi',font=M7(38),fill='white',anchor='lm')
    if k<1:o.putalpha(o.getchannel('A').point(lambda v:int(v*k)))
    cv.alpha_composite(o)
    rows=(('+998 93 963 10 95',GOLD,M9(58)),('Vobkent tumani, Ziyo koʻchasi',(255,255,255),M7(38)),('Moʻljal: Vobkent TTB, 888 Apteka',(255,255,255),M7(36)),('t.me/HabibulloShams',(150,205,245),M7(38)))
    for j,(s,c,f_) in enumerate(rows):
        q=sm((T-40.6-j*.28)/.3)
        if q<=0: continue
        o=Image.new('RGBA',(W,H));D_=ImageDraw.Draw(o);Y=1480+[0,100,178,256][j];h=[96,70,70,70][j];s=hw(s);w=D_.textlength(s,font=f_);X=540-w/2+int(50*(1-q));D_.rounded_rectangle([X-34,Y-h/2+4,X+w+34,Y+h/2-4],h//2-4,fill=(12,34,52,235),outline=(70,110,140),width=2);D_.text((X,Y),s,font=f_,fill=c,anchor='lm')
        o.putalpha(o.getchannel('A').point(lambda v:int(v*q)));cv.alpha_composite(o)
    doc(cv,T);return cv
def wipe(a,b,k):    # slanted edge with a bright line, as a sheet pulled aside
    e=mix(-260,W+260,k);m=((XX+(YY-960)*.16)<e)[...,None];im=np.where(m,np.asarray(b.convert('RGB')),np.asarray(a.convert('RGB'))).astype('f4');l=np.exp(-((XX+(YY-960)*.16-e)/5)**2)[...,None];return Image.fromarray((im*(1-l)+np.array([225,240,255])*l).astype('u1')).convert('RGBA')
CUR=[(0,0),(0,38),(9,30),(15,44),(22,41),(16,27),(28,27)]
SPR=lambda t,w=20,z=.78:0. if t<=0 else 1-math.exp(-z*w*t)*(math.cos(w*math.sqrt(1-z*z)*t)+z/math.sqrt(1-z*z)*math.sin(w*math.sqrt(1-z*z)*t))     # closed-form spring
CLK=1.38;IR0=1.46
def iris(cv,r,th,C):     # six blades round a hexagonal opening
    D_=ImageDraw.Draw(cv);r=max(r,0.);V=[(C[0]+r*math.cos(th+i*math.pi/3),C[1]+r*math.sin(th+i*math.pi/3)) for i in range(7)];far=3200
    u=lambda i:(math.cos(th+i*math.pi/3+math.pi/6*0+math.pi/2-math.pi/6+0),math.sin(th+i*math.pi/3+math.pi/2-math.pi/6))
    for i in range(6):
        d0,d1=u(i),u(i+1);p0,p1=(V[i][0]+d0[0]*far,V[i][1]+d0[1]*far),(V[i+1][0]+d1[0]*far,V[i+1][1]+d1[1]*far);m=(C[0]+far*1.6*(d0[0]+d1[0])/2,C[1]+far*1.6*(d0[1]+d1[1])/2)
        g=i%3;D_.polygon([V[i],V[i+1],p1,m,p0],fill=((13,24,42),(18,33,56),(23,41,68))[g])
    for i in range(6): d0=u(i);D_.line([V[i],(V[i][0]+d0[0]*far,V[i][1]+d0[1]*far)],fill=(120,155,200),width=4)
def pre1(u):        # the word squeezes into its own full stop, the dot grows into a button, a click, the iris closes
    cv=Image.new('RGBA',(W,H),(246,243,236,255));D_=ImageDraw.Draw(cv);Y=900;f=M9(250);L='TIZZA';ink=(14,26,46);w=[D_.textlength(c,font=f)+6 for c in L];tot=sum(w)+74;x0=540-tot/2;dx=x0+sum(w)+42
    k=min(1.,max(0,SPR(u-.32,12,.95)));cx_=mix(dx,540,sm((u-.55)/.35));x=x0
    if k<.985:
        for c,q in zip(L,w):
            a=cx_-(dx-x)*(1-k);wd=q*(1-k);g=Image.new('RGBA',(int(q),330));ImageDraw.Draw(g).text((3,165),c,font=f,fill=ink,anchor='lm')
            if wd>1: g=g.resize((max(1,round(wd)),330),3);cv.alpha_composite(g,(max(0,round(a)),Y-165))
            x+=q
    g=SPR(u-.78,17,.72);pr=1-.06*math.sin(math.pi*c01((u-CLK+.05)/.2));fa,la,lb=M9(66),hw('Tizzangiz '),hw('ogʻriyaptimi?');wa,wb=D_.textlength(la,font=fa),D_.textlength(lb,font=fa)
    r0=33+9*k*(1-c01(g));R=mix(r0,68,g)*pr;hwid=mix(r0,(wa+wb)/2+58,g)*pr;by=mix(Y+56,Y,sm((u-.6)/.3));mc=c01(g);D_=ImageDraw.Draw(cv);D_.rounded_rectangle([cx_-hwid,by-R,cx_+hwid,by+R],R,fill=tuple(int(mix(p,q,mc)) for p,q in zip((226,62,46),ink)))
    if u>.95:       # the label rises out of a mask line inside the button
        o=Image.new('RGBA',(W,H));Q=ImageDraw.Draw(o);X=540-(wa+wb)/2
        Q.text((X,by+92*(1-SPR(u-.95,20,.85))),la,font=fa,fill='white',anchor='lm');Q.text((X+wa,by+92*(1-SPR(u-1.03,20,.85))),lb,font=fa,fill=(255,196,40),anchor='lm')
        mk=Image.new('L',(W,H));ImageDraw.Draw(mk).rounded_rectangle([540-hwid+20,by-46,540+hwid-20,by+46],10,fill=255);cv.paste(o,(0,0),Image.composite(o.getchannel('A'),Image.new('L',(W,H)),mk))
    if u>IR0: iris(cv,1500*(1-c01((u-IR0)/(PRE-IR0)))**1.6,-.9*(1-c01((u-IR0)/(PRE-IR0))),(540,900))
    z=sm((u-.6)/.7);X,Yc=mix(1010,770,z),mix(1560,905,z);cs=2*(1-.14*math.sin(math.pi*c01((u-CLK+.05)/.2)));D_=ImageDraw.Draw(cv)
    if u<PRE-.02: D_.polygon([(X+x*cs,Yc+y_*cs) for x,y_ in CUR],fill='white',outline=ink,width=5)
    return cv
def pre(u): return Image.fromarray(np.mean([np.asarray(pre1(max(0,u+q/960)).convert('RGB')).astype('f4') for q in(-7,-5,-3,-1,1,3,5,7)],0).astype('u1'))
def opening(cv,T):
    k=c01(T/.55)
    if k<1: iris(cv,1500*k**2.0+2,.95*k,(540,900))
    return cv
def scene(T):
    if T<S3: return intro(T)
    if T<S4: return bp1(T)
    if T<S5: return dark(T)
    if T<S7: return bp2(T)
    return contact(T)
def caption4(cv,T):
    c=capt(T-D)
    if not c: return
    i,z=c;t=T-D;o=Image.new('RGBA',(W,H));D_=ImageDraw.Draw(o);s=hw(' '.join(q[0] for q in z));f_=fit(D_,s,M7,54,960);X=540-D_.textlength(s,font=f_)/2;cur=max([k for k,q in enumerate(z) if q[1]<=t+.05] or [0])
    for k,q in enumerate(z): w=hw(q[0]);D_.text((X,1640),w,font=f_,fill=GOLD if k==cur else (255,255,255),stroke_width=5,stroke_fill=(8,14,20),anchor='lm');X+=D_.textlength(w+' ',font=f_)
    a=sm((t-CS[i]+.08)/.1);o.putalpha(o.getchannel('A').point(lambda v:int(v*a)));cv.alpha_composite(o)
def frame(n):
    T=n/FPS-PRE
    if T<-.001: return pre(T+PRE)
    cv=None
    for c in(S3,S4,S5,S7):
        if c-.18<T<c+.22:
            k=sm((T-c+.18)/.4);A_=scene(min(T,c-.001));B_=scene(max(T,c+.001))
            if c==S3: ledge(A_,170,UPY,1);doc(A_,T);ledge(B_,170,UPY,1,True);doc(B_,T)
            if c==S5: ledge(B_,905,UPY,1,True);doc(B_,T)
            if c==S7: ledge(A_,905,UPY,1,True);doc(A_,T,UPY,x=905)
            if c==S4: ledge(A_,170,UPY,1,True);doc(A_,min(T,c+.0),UPY,x=170)
            cv=wipe(A_,B_,k);break
    if cv is None:
        cv=scene(T)
        if S3<=T<S4 or S5<=T<S7: ledge(cv,170 if T<S4 else 905,UPY,1,True);doc(cv,T)
    if T<S3-.1 or S4+.2<T<S5-.15 : caption4(cv,T)
    if T>5.6: ImageDraw.Draw(cv).text((540,1885 if S3<T<S4 or S5<T<S7 else 1858),'3D model: Z-Anatomy / BodyParts3D (DBCLS), CC BY-SA 4.0, oʻzgartirilgan',font=F(20,'Regular'),fill=(150,172,195),anchor='mm')
    return opening(cv,T).convert('RGB')
EV=[('whoosh_2',-1.40,.3),('pop_1',-1.12,.35),('pop_2',CLK-PRE-.03,.6),('whoosh_1',-.36,.45),('pop_1',2.0,.25),('whoosh_1',5.0,.36),('pop_2',5.65,.35),('whoosh_2',6.7,.28),('pop_1',8.9,.3),('pop_1',10.7,.3),('whoosh_1',13.7,.3),('pop_2',14.05,.3),('pop_1',16.8,.3),('pop_1',19.0,.3),('pop_1',24.05,.3),('pop_1',25.75,.35),('pop_2',27.4,.35),('whoosh_2',29.15,.28),('pop_1',29.95,.3),('pop_1',30.9,.3),('pop_1',32.05,.3),('pop_1',34.85,.3),('pop_1',36.05,.3),('pop_1',37.55,.3),('pop_2',38.8,.8),('whoosh_1',40.05,.3),('chime_1',40.7,.18),('pop_1',42.4,.2)]
if __name__=='__main__':
    if sys.argv[1]=='t':
        ts=[float(v) for v in sys.argv[2].split(',')];from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(4) as ex: r=list(ex.map(frame,[int((t+PRE)*FPS) for t in ts]))
        c=min(6,len(ts));o=Image.new('RGB',(405*c,720*-(-len(ts)//c)))
        for i,z in enumerate(r): o.paste(z.resize((405,720)),(405*(i%c),720*(i//c)))
        o.save('ft4.jpg')
    else:
        if sys.argv[1]!='mix':
            P_=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','v7.mp4'],stdin=subprocess.PIPE)
            from concurrent.futures import ProcessPoolExecutor
            with ProcessPoolExecutor(4) as ex:
                for z in ex.map(frame,range(NF),chunksize=4): P_.stdin.write(z.tobytes())
            P_.stdin.close();P_.wait()
        d1,d2=int((PRE+.9)*1000),int((PRE+4.92)*1000);inp=['-i','ovoz.mp3'];fc=[f'[1]aresample=48000,aformat=channel_layouts=stereo,volume=1.4,asplit[p][q];[p]atrim=0:2.72,afade=t=out:st=2.66:d=0.06,adelay={d1}:all=1[p1];[q]atrim=2.72,asetpts=PTS-STARTPTS,afade=t=in:d=0.03,adelay={d2}:all=1[q1];[p1][q1]amix=2:normalize=0[v]']
        for j,(f,t,v) in enumerate(EV): inp+=['-i',f'sfx/{f}.mp3'];fc.append(f'[{j+2}]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={int((t+PRE)*1000)}:all=1[a{j}]')
        inp+=['-stream_loop','-1','-i','mus/cfae1a.mp3'];m=len(EV)+2
        fc[0]=fc[0].replace('amix=2:normalize=0[v]','amix=2:normalize=0,apad,atrim=0:%s,asplit[v][sc]'%TOT)
        fc.append(f'[{m}]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{TOT},highpass=f=70,equalizer=f=2200:t=q:w=1:g=-4,volume=0.32,afade=t=in:d=0.4,afade=t=out:st={TOT-1.8}:d=1.8[mm];[mm][sc]sidechaincompress=threshold=0.02:ratio=2.2:attack=40:release=450[mus]')
        fc=';'.join(fc)+';[mus][v]'+''.join(f'[a{j}]' for j in range(len(EV)))+f'amix={len(EV)+2}:normalize=0,alimiter=limit=0.84:level=0,apad,atrim=0:{TOT}[a]'
        subprocess.run(['ffmpeg','-v','error','-y','-i','v7.mp4',*inp,'-filter_complex',fc,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[2]],check=True)
