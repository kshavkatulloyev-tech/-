from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
W,H=1080,1920
y,x=np.mgrid[0:H,0:W];d=np.clip(np.hypot((x-560)/800,(y-960)/1100),0,1)[...,None]
bg=Image.fromarray((np.array([30,52,68])*(1-d)+np.array([7,12,19])*d+np.random.default_rng(1).normal(0,1,(H,W,1))).clip(0,255).astype('u1')).convert('RGBA')
S=.80;OX,OY=170,240
r=Image.open('r2.png').resize((int(W*S),int(H*S)),3)
A=np.array(r).astype(float);n=A.shape[0];f=np.ones(n);f[:230]=np.linspace(0,1,230)**1.3;f[-330:]=np.linspace(1,0,330)**1.3;A[...,3]*=f[:,None];r=Image.fromarray(A.astype('u1'))
bg.alpha_composite(r,(OX,OY));
F=lambda s,w='SemiBold':ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
SF=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',s)
D=ImageDraw.Draw(bg)
D.text((60,92),'Tizza boʻgʻimi',font=SF(74),fill=(245,240,230));D.text((64,190),'Oʻng tizza, oldi-yon tomondan koʻrinishi',font=F(31,'Regular'),fill=(160,190,205))
# text, text pos (left/right align), anchor in render px, accent
L=[('Son suyagi','l',430,(480,430),0),('Togʻay','l',700,(380,900),(214,232,240)),('Tashqi\nmenisk','l',905,(330,992),(70,165,205)),('Tashqi\nyon pay','l',1090,(205,1130),0),('Kichik boldir\nsuyagi','l',1330,(240,1400),0),
('Toʻrt boshli\nmushak payi','r',470,(700,420),0),('Tizza\nqopqogʻi','r',800,(775,890),0),('Tizza\nqopqogʻi\npayi','r',1130,(700,1200),0),('Katta boldir\nsuyagi','r',1440,(590,1600),0)]
ov=Image.new('RGBA',(W,H),(0,0,0,0));O=ImageDraw.Draw(ov);T=[]
for t,s,ty,(ax,ay),c in L:
    f=F(31);c=c or (236,205,150);ax=OX+ax*S;ay=OY+ay*S
    bb=O.multiline_textbbox((0,0),t,font=f,spacing=8);w=bb[2];h=bb[3]
    tx=50 if s=='l' else 862
    sx=tx+w+14 if s=='l' else tx-14;sy=ty+bb[1]/2+h/2
    O.line([(sx,sy),(ax,ay)],fill=(0,0,0,170),width=7);T.append((t,tx,ty,sx,sy,ax,ay,c,f))
ov=ov.filter(ImageFilter.GaussianBlur(3));O=ImageDraw.Draw(ov)
for t,tx,ty,sx,sy,ax,ay,c,f in T:
    O.line([(sx,sy),(ax,ay)],fill=(255,255,255,235),width=3);O.ellipse([ax-9,ay-9,ax+9,ay+9],fill=c,outline=(255,255,255),width=3)
    O.multiline_text((tx,ty),t,font=f,fill=(250,248,242),spacing=8,stroke_width=3,stroke_fill=(10,18,26))
bg.alpha_composite(ov)
D.text((60,1846),'3D model: Z-Anatomy / BodyParts3D (DBCLS), CC BY-SA 4.0, oʻzgartirilgan',font=F(21,'Regular'),fill=(135,155,168))
bg.convert('RGB').save('/home/user/-/video/tizza-3d/tizza-3d-sinov.png')
