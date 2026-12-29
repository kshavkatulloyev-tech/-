import sys,json,os,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1080,1920;S=.76;OX,OY=130,270;N=270
an=json.load(open('anch.json'))
y,x=np.mgrid[0:H,0:W];d=np.clip(np.hypot((x-540)/800,(y-960)/1100),0,1)[...,None]
bg0=Image.fromarray((np.array([30,52,68])*(1-d)+np.array([7,12,19])*d+np.random.default_rng(1).normal(0,1,(H,W,1))).clip(0,255).astype('u1')).convert('RGBA')
F=lambda s,w='SemiBold':ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
D=ImageDraw.Draw(bg0);D.text((60,92),'Tizza boʻgʻimi',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',74),fill=(245,240,230))
D.text((60,1846),'3D model: Z-Anatomy / BodyParts3D (DBCLS), CC BY-SA 4.0, oʻzgartirilgan',font=F(21,'Regular'),fill=(135,155,168))
n=int(H*S);fade=np.ones(n);fade[:220]=np.linspace(0,1,220)**1.3;fade[-310:]=np.linspace(1,0,310)**1.3
sm=lambda v:max(0,min(1,v))**2*(3-2*max(0,min(1,v)))
G=(236,205,150);BL=(70,165,205);CA=(214,232,240)
# text,key,x,y,colour,start,end
L=[('Togʻay','cart0',50,700,CA,.25,1.9),('Tashqi\nmenisk','lm0',50,930,BL,.4,1.9),('Tizza\nqopqogʻi','pat',868,800,G,.55,1.9),
('Oldingi\nxochsimon pay','acl',822,760,G,4.1,6.55),('Tashqi\nmenisk','lm',868,960,BL,4.25,6.55),('Orqa\nxochsimon pay','pcl',50,1230,G,4.4,6.55),('Ichki\nmenisk','mm',50,1000,BL,4.55,6.55)]
subs=[('Oʻng tizza, oldi-yon tomondan',-1,2.2),('Oʻng tizza, orqa tomondan',3.7,6.8),('Oʻng tizza, oldi-yon tomondan',8.1,99)]
def frame(i,src=None):
    t=i/30;im=bg0.copy();r=Image.open(src or f'fr/{i:04d}.png').convert('RGBA').resize((int(W*S),n),3)
    A=np.array(r).astype('f4');A[...,3]*=fade[:,None];im.alpha_composite(Image.fromarray(A.astype('u1')),(OX,OY))
    for s,a,b in subs:
        al=sm((t-a)/.3)*sm((b-t)/.3)
        if al>0:
            o=Image.new('RGBA',(W,60));ImageDraw.Draw(o).text((64,4),s,font=F(31,'Regular'),fill=(160,190,205,int(255*al)));im.alpha_composite(o,(0,186))
    for tx,k,X,Y,c,a,b in L:
        p=sm((t-a)/.35);q=sm((b-t)/.25)
        if p*q<=0: continue
        f=F(31);ov=Image.new('RGBA',(W,H));O=ImageDraw.Draw(ov);bb=O.multiline_textbbox((0,0),tx,font=f,spacing=8)
        ax=OX+an[k][i][0]*S;ay=OY+an[k][i][1]*S;sx=X+bb[2]+14 if X<300 else X-14;sy=Y+bb[1]/2+bb[3]/2
        ex=ax+(sx-ax)*p;ey=ay+(sy-ay)*p
        O.line([(ax,ay),(ex,ey)],fill=(0,0,0,170),width=7);ov=ov.filter(ImageFilter.GaussianBlur(3));O=ImageDraw.Draw(ov)
        O.line([(ax,ay),(ex,ey)],fill=(255,255,255,235),width=3);R=9*min(1,p*1.6);O.ellipse([ax-R,ay-R,ax+R,ay+R],fill=c,outline=(255,255,255),width=3)
        ta=int(255*sm(p*2-1));O.multiline_text((X,Y),tx,font=f,fill=(250,248,242,ta),spacing=8,stroke_width=3,stroke_fill=(10,18,26,ta))
        if q<1: ov.putalpha(ov.getchannel('A').point(lambda v:int(v*q)))
        im.alpha_composite(ov)
    return im.convert('RGB')
if sys.argv[1]=='test':
    a=frame(35,'fr/0000.png');b=frame(152,'t2/0002.png');o=Image.new('RGB',(2160,1920));o.paste(a,(0,0));o.paste(b,(1080,0));o.resize((1620,1440)).save('ct.jpg')
else:
    P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','v.mp4'],stdin=subprocess.PIPE)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex:
        for z in ex.map(frame,range(N)): P.stdin.write(z.tobytes())
    P.stdin.close();P.wait()
    ev=[('whoosh_1',1.9,.30),('whoosh_2',6.5,.30)]+[('pop_1',l[5],.35) for l in L]
    inp=[];fc=[]
    for j,(f,t,v) in enumerate(ev): inp+=['-i',f'sfx/{f}.mp3'];fc.append(f'[{j+1}]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={int(t*1000)}:all=1[a{j}]')
    fc=';'.join(fc)+';'+''.join(f'[a{j}]' for j in range(len(ev)))+f'amix={len(ev)}:normalize=0,alimiter=limit=0.7,apad,atrim=0:9[a]'
    subprocess.run(['ffmpeg','-v','error','-y','-i','v.mp4',*inp,'-filter_complex',fc,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',sys.argv[2]],check=True)
