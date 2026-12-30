from PIL import Image,ImageDraw,ImageFont
import numpy as np
W,H=1080,1920
y,x=np.mgrid[0:H,0:W];d=np.clip(np.hypot((x-540)/800,(y-800)/1100),0,1)[...,None]
im=Image.fromarray((np.array([30,52,68])*(1-d)+np.array([7,12,19])*d+np.random.default_rng(1).normal(0,1,(H,W,1))).clip(0,255).astype('u1')).convert('RGBA')
F=lambda s,w='SemiBold':ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
SF=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',s)
for i,f in enumerate(('h.png','o.png')):
    r=Image.open(f).convert('RGBA');w=r.width;r=r.crop((int(w*.08),int(w*.30),int(w*.92),int(w*1.40)));r=r.resize((530,int(530*r.height/r.width)),3)
    A=np.array(r).astype('f4');n=A.shape[0];fd=np.ones(n);fd[:110]=np.linspace(0,1,110)**1.3;fd[-150:]=np.linspace(1,0,150)**1.3;A[...,3]*=fd[:,None];im.alpha_composite(Image.fromarray(A.astype('u1')),(5+i*540,470))
D=ImageDraw.Draw(im)
D.text((60,92),'Tizza artrozi',font=SF(74),fill=(245,240,230));D.text((64,190),'Oʻng tizza, old tomondan (tizza qopqogʻi olingan)',font=F(31,'Regular'),fill=(160,190,205))
for cx,t,c in((270,'Sogʻlom',(70,150,105)),(810,'Artroz',(190,70,55))):
    f=F(38,'Bold');w=D.textlength(t,font=f);D.rounded_rectangle([cx-w/2-30,330,cx+w/2+30,398],34,fill=c);D.text((cx,364),t,font=f,fill='white',anchor='mm')
D.line([(540,420),(540,1190)],fill=(90,120,135),width=2)
P=eval(open('pts.txt').read())
for k,(a,b,tx,ty) in enumerate(P,1):
    D.line([(a,b),(tx,ty)],fill='white',width=3);D.ellipse([tx-6,ty-6,tx+6,ty+6],fill='white')
    D.ellipse([a-19,b-19,a+19,b+19],fill=(190,70,55),outline='white',width=3);D.text((a,b),str(k),font=F(24,'Bold'),fill='white',anchor='mm')
for k,(t,s) in enumerate((('Togʻay yemirilgan','suyak ochilib qolgan'),('Boʻgʻim oraligʻi toraygan','suyak suyakka yaqinlashgan'),('Suyak oʻsimtalari','boʻgʻim chetida (osteofit)')),1):
    Y=1290+(k-1)*160;D.ellipse([64,Y,116,Y+52],fill=(190,70,55));D.text((90,Y+26),str(k),font=F(30,'Bold'),fill='white',anchor='mm')
    D.text((146,Y-4),t,font=F(38),fill=(250,248,242));D.text((146,Y+46),s,font=F(29,'Regular'),fill=(160,190,205))
D.text((60,1846),'3D model: Z-Anatomy / BodyParts3D (DBCLS), CC BY-SA 4.0, oʻzgartirilgan',font=F(21,'Regular'),fill=(135,155,168))
im.convert('RGB').save('/home/user/-/video/tizza-3d/artroz-solishtirma.png')
