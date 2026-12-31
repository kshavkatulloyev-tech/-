"""Opening from the user's intro prompt: the word squeezes into its own full stop, the dot grows into a button,
a click, a six-blade iris closes and opens on the clip. Ported from the arthrosis film (tizza-3d/yuruvchi-avatar/film4.py)."""
import math,functools,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;PRE=3.0;CLK=2.6;IR0=2.66;OPEN=.55;Y=900
F=functools.lru_cache(None)(lambda s:ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf',s))
c01=lambda v:max(0.,min(1.,v));sm=lambda v:(lambda k:k*k*(3-2*k))(c01(v));mix=lambda a,b,k:a+(b-a)*k
SPR=lambda t,w=20,z=.78:0. if t<=0 else 1-math.exp(-z*w*t)*(math.cos(w*math.sqrt(1-z*z)*t)+z/math.sqrt(1-z*z)*math.sin(w*math.sqrt(1-z*z)*t))
CUR=[(0,0),(0,38),(9,30),(15,44),(22,41),(16,27),(28,27)];INK=(14,26,46)
def iris(cv,r,th,C=(540,900)):
    D=ImageDraw.Draw(cv);r=max(r,0.);far=3200;V=[(C[0]+r*math.cos(th+i*math.pi/3),C[1]+r*math.sin(th+i*math.pi/3)) for i in range(7)]
    u=lambda i:(math.cos(th+i*math.pi/3+math.pi/3),math.sin(th+i*math.pi/3+math.pi/3))
    for i in range(6):
        a,b=u(i),u(i+1);p0,p1=(V[i][0]+a[0]*far,V[i][1]+a[1]*far),(V[i+1][0]+b[0]*far,V[i+1][1]+b[1]*far);m=(C[0]+far*.8*(a[0]+b[0]),C[1]+far*.8*(a[1]+b[1]))
        D.polygon([V[i],V[i+1],p1,m,p0],fill=((13,24,42),(18,33,56),(23,41,68))[i%3])
    for i in range(6): a=u(i);D.line([V[i],(V[i][0]+a[0]*far,V[i][1]+a[1]*far)],fill=(120,155,200),width=4)
def pre1(u):
    cv=Image.new('RGBA',(W,H),(246,243,236,255));D=ImageDraw.Draw(cv);f=F(168);L='СКОЛИОЗ';w=[D.textlength(c,font=f)+2 for c in L];x0=540-(sum(w)+62)/2;dx=x0+sum(w)+36
    k=min(1.,max(0,SPR(u-.68,12,.95)));cx=mix(dx,540,sm((u-.88)/.3));x=x0
    if k<.985:
        for c,q in zip(L,w):
            a=cx-(dx-x)*(1-k);wd=q*(1-k);g=Image.new('RGBA',(int(q)+1,300));ImageDraw.Draw(g).text((1,150),c,font=f,fill=INK,anchor='lm')
            if wd>1: g=g.resize((max(1,round(wd)),300),3);cv.alpha_composite(g,(max(0,round(a)),Y-150))
            x+=q
    g=SPR(u-1.05,17,.72);press=1-.06*math.sin(math.pi*c01((u-CLK+.05)/.2));fa=F(62);la,lb='Физиотерапия ','керакми?';wa,wb=D.textlength(la,font=fa),D.textlength(lb,font=fa)
    r0=27+7*k*(1-c01(g));R=mix(r0,70,g)*press;hw=mix(r0,(wa+wb)/2+58,g)*press;by=mix(Y+46,Y,sm((u-.88)/.3));mc=c01(g);D=ImageDraw.Draw(cv)
    D.rounded_rectangle([cx-hw,by-R,cx+hw,by+R],R,fill=tuple(int(mix(p,q,mc)) for p,q in zip((226,62,46),INK)))
    if u>1.2:
        o=Image.new('RGBA',(W,H));Q=ImageDraw.Draw(o);X=540-(wa+wb)/2
        Q.text((X,by+92*(1-SPR(u-1.2,20,.85))),la,font=fa,fill='white',anchor='lm');Q.text((X+wa,by+92*(1-SPR(u-1.95,20,.85))),lb,font=fa,fill=(255,196,40),anchor='lm')
        m=Image.new('L',(W,H));ImageDraw.Draw(m).rounded_rectangle([540-hw+20,by-46,540+hw-20,by+46],10,fill=255);cv.paste(o,(0,0),Image.composite(o.getchannel('A'),Image.new('L',(W,H)),m))
    if u>IR0: q=c01((u-IR0)/(PRE-IR0));iris(cv,1500*(1-q)**1.6,-.9*(1-q))
    z=sm((u-1.5)/.9);X,Yc=mix(1010,800,z),mix(1560,915,z);cs=2*(1-.14*math.sin(math.pi*c01((u-CLK+.05)/.2)))
    if u<PRE-.02: ImageDraw.Draw(cv).polygon([(X+x*cs,Yc+y*cs) for x,y in CUR],fill='white',outline=INK,width=5)
    return cv
def pre(u): return Image.fromarray(np.mean([np.asarray(pre1(max(0,u+q/960)).convert('RGB')).astype('f4') for q in(-7,-5,-3,-1,1,3,5,7)],0).astype('u1'))
def opening(im,t):
    k=c01(t/OPEN)
    if k<1: im=im.copy();iris(im,1500*k**2+2,.95*k)
    return im
