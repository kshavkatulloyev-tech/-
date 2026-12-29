"""Yangi yil kechasi 2027 — 50 s, 1080x1920@30.
usage: render.py CLIPS_DIR WORK_DIR OUT.mp4 [still t1 t2 ...]"""
import sys,os,glob,subprocess as sp,math,random
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
H0=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(H0))
CL,WK,OUT=sys.argv[1:4]
W,H,FPS,END=1080,1920,30,50
NAVY=(10,42,94); GOLD=(240,200,110); DG=(196,146,46)
# clip, in, out-duration, speed
SH=[('b6e0',35.9,2,1),('a298',44.5,2,1),
('1fec',3.2,2,1),('1fec',6.4,2,.9),('b889',35.2,2,1),
('a298',1,2,1),('4a67',2.1,2,1),('b889',56.6,2,1),('c13a',16.3,2,1),
('64de',.3,2,1),('b6e0',40.2,2,1),
('e899',23.6,2,1),('81b3',1.6,2,1),('e899',105,2,1),('7e64',107,2,1),('7e64',39.8,2,1),
('5f78',129.2,2,1),('31ec',7,2,1),('31ec',9.2,2,1),('64de',117.2,2,1),
('a298',41.2,4,.8)]
LOW={'c13a','e899','81b3','7e64','5f78','31ec','151c','9101'}   # 360p sources -> framed card
SEC=[(4,10,'Bir dasturxon atrofida'),(10,18,'Samimiy tilaklar'),(18,22,'Qorbobo va Qorqiz'),(22,32,'Quvnoq oʻyinlar'),(32,40,'Sovgʻalar ulashildi'),(40,44,'Doimo birga boʻlaylik!')]
starts=[];t=0
for s in SH: starts.append(t); t+=s[2]
CARD=t
F=lambda n,s:ImageFont.truetype(f'{H0}/fonts/{n}.ttf',s)
ease=lambda x:1-(1-min(1,max(0,x)))**3
def back(x):
    x=min(1,max(0,x)); return 1+2.2*(x-1)**3+1.2*(x-1)**2
def flake(sz,col,a=255):
    k=4;im=Image.new('RGBA',(sz*k,)*2,col+(0,));d=ImageDraw.Draw(im);c=sz*k/2;r=c*.92;w=max(2,int(sz*k*.045))
    for i in range(6):
        q=i*math.pi/3;ux,uy=math.cos(q),math.sin(q);d.line((c,c,c+ux*r,c+uy*r),fill=col+(a,),width=w)
        for f,l in((.5,.3),(.75,.2)):
            for s in(-1,1):
                p=q+s*math.pi/4;x,y=c+ux*r*f,c+uy*r*f;d.line((x,y,x+math.cos(p)*r*l,y+math.sin(p)*r*l),fill=col+(a,),width=w)
    return im.resize((sz,sz),Image.LANCZOS)
rnd=random.Random(4); SN=[(rnd.random()*W,rnd.random()*H,rnd.uniform(70,190),rnd.choice([5,6,8,10,13,26,34]),rnd.random()*6.3) for _ in range(70)]
def dot(s,c):
    im=Image.new('RGBA',(s*3,)*2,c+(0,));ImageDraw.Draw(im).ellipse((s,s,2*s,2*s),fill=c+(215,));return im.filter(ImageFilter.GaussianBlur(s*.14))
SP={}
def snow(im,t,col):
    for x,y,v,s,p in SN:
        if (s,col) not in SP: SP[s,col]=flake(s,col,190) if s>20 else dot(s,col)
        q=SP[s,col];im.alpha_composite(q,(int(min(W-1,max(0,(x+18*math.sin(t*1.1+p))%W))),int((y+v*t)%H)))
def fade(l,a):
    if a>=1: return l
    l=l.copy();l.putalpha(l.getchannel('A').point(lambda v:int(v*max(0,a))));return l
def put(im,l,cx,cy,a=1,sc=1):
    if a<=0: return
    if abs(sc-1)>.004: l=l.resize((max(1,int(l.width*sc)),max(1,int(l.height*sc))),Image.BICUBIC)
    l=fade(l,a);x,y=int(cx-l.width/2),int(cy-l.height/2)
    im.alpha_composite(l,(max(0,x),max(0,y)),(max(0,-x),max(0,-y)))
def text(s,f,col,sh=None,track=0,pad=50):
    w=int(sum(f.getlength(c)+track for c in s)-track) if track else int(f.getlength(s)); a,d=f.getmetrics()
    im=Image.new('RGBA',(w+2*pad,a+d+2*pad),col+(0,))
    def dr(q,c):
        if track:
            x=pad
            for ch in s: q.text((x,pad),ch,font=f,fill=c);x+=f.getlength(ch)+track
        else: q.text((pad,pad),s,font=f,fill=c)
    if sh:
        b=Image.new('RGBA',im.size,sh+(0,));dr(ImageDraw.Draw(b),sh+(230,));b=b.filter(ImageFilter.GaussianBlur(10));im=Image.alpha_composite(b,b)
    dr(ImageDraw.Draw(im),col+(255,));return im
def pill(s):
    f=F('Playfair-800',66);w=int(f.getlength(s))+190;im=Image.new('RGBA',(w+40,190),NAVY+(0,))
    d=ImageDraw.Draw(im);d.rounded_rectangle((20,30,w+20,160),65,fill=NAVY+(232,),outline=GOLD+(255,),width=4)
    for x in(40,w-60+4): im.alpha_composite(flake(56,GOLD),(x,67))
    d.text(((w+40)/2,95),s,font=f,fill=(255,255,255),anchor='mm');return im
A={}
def assets():
    if A: return
    A['pill']=[pill(s[2]) for s in SEC]
    A['t1']=text('Yangi yil',F('GreatVibes',250),GOLD,NAVY,pad=70)
    A['t2']=text('KECHASI',F('Montserrat-700',74),(255,255,255),NAVY,24)
    A['t3']=text('2027',F('Playfair-800',150),(255,255,255),NAVY)
    y=np.linspace(0,1,H)[:,None]; g=np.clip((y-.35)/.65,0,1)**1.2*190
    m=Image.fromarray(np.repeat(g,W,1).astype('uint8'));A['scrim']=Image.new('RGBA',(W,H),(6,22,54,0));A['scrim'].putalpha(m)
    A['vig']=A['scrim'].copy();A['vig'].putalpha(m.point(lambda v:int(v*.55)))
    x=np.linspace(-1,1,W)[None];yy=np.linspace(-1,1,H)[:,None];r=np.clip(np.sqrt(x**2+(yy*1.2)**2)/1.5,0,1)[...,None]
    A['bg']=Image.fromarray((np.array([255,253,247])*(1-r)+np.array([205,224,244])*r).astype('uint8')).convert('RGBA')
    A['logo']=Image.open(ROOT+'/assets/logos/logo-gold-spine.png').convert('RGBA').resize((500,500),Image.LANCZOS)
    A['e1']=text('Yangi yilingiz',F('GreatVibes',185),DG,pad=70);A['e2']=text('muborak!',F('GreatVibes',185),DG,pad=70)
    A['e3']=text('Sizga sogʻlik, baxt va omad tilaymiz',F('Montserrat-700',43),NAVY)
    f=F('Montserrat-700',42);p=Image.new('RGBA',(860,250),NAVY+(0,));d=ImageDraw.Draw(p);d.rounded_rectangle((0,0,859,249),44,fill=NAVY+(255,),outline=DG+(255,),width=5)
    d.text((430,82),'+998 93 963 10 95',font=F('Montserrat-700',60),fill=GOLD,anchor='mm');d.text((430,172),'t.me/HabibulloShams',font=f,fill=(255,255,255),anchor='mm');A['e4']=p
    k=2;CW,CHh=918,1632;m=Image.new('L',(CW*k,CHh*k));ImageDraw.Draw(m).rounded_rectangle((0,0,CW*k-1,CHh*k-1),44*k,fill=255);A['cm']=m.resize((CW,CHh),Image.LANCZOS)
    b=Image.new('RGBA',(CW*k,CHh*k));ImageDraw.Draw(b).rounded_rectangle((3,3,CW*k-4,CHh*k-4),44*k,outline=GOLD+(255,),width=6*k);A['cb']=b.resize((CW,CHh),Image.LANCZOS)
def src(c): return glob.glob(f'{CL}/{c}*.mp4')[0]
def overlay(im,t):
    if t<4:
        o=ease((4-t)/.3);im.alpha_composite(fade(A['scrim'],o));snow(im,t,(255,255,255))
        u=(t+.25)/.6;put(im,A['t1'],540,1190,ease(u)*o,.8+.2*back(u))
        u=(t-.35)/.5;put(im,A['t2'],540,1375+30*(1-ease(u)),ease(u)*o)
        u=(t-.7)/.5;put(im,A['t3'],540,1500,ease(u)*o,.7+.3*back(u))
    elif t<CARD:
        im.alpha_composite(A['vig']);snow(im,t,(255,255,255))
        for i,(a,b,_) in enumerate(SEC):
            if a<=t<b:
                u=(t-a-.12)/.45;o=min(1,(b-t)/.2);put(im,A['pill'][i],540,1500+60*(1-ease(u)),ease(u)*o,.85+.15*back(u))
    for a in[s[0] for s in SEC]:      # soft flash at section changes
        if 0<=t-a<.3: im.alpha_composite(Image.new('RGBA',(W,H),(255,250,235,int(170*(1-(t-a)/.3)**2))))
def endcard(t):
    u=t-CARD;im=A['bg'].copy();snow(im,t,(150,185,225))
    put(im,A['logo'],540,430,ease(u/.6),.85+.15*back(u/.7))
    for k,y,d in(('e1',850,.5),('e2',1040,.75)): put(im,A[k],540,y,ease((u-d)/.6),.85+.15*back((u-d)/.6))
    put(im,A['e3'],540,1225+25*(1-ease((u-1.2)/.5)),ease((u-1.2)/.5))
    pu=1+.018*math.sin(max(0,u-2.2)*4) if u<5.4 else 1
    put(im,A['e4'],540,1440+40*(1-ease((u-1.6)/.5)),ease((u-1.6)/.5),pu)
    if u<.35: im.alpha_composite(Image.new('RGBA',(W,H),(255,255,255,int(255*(1-u/.35)))))
    return im
GR="eq=contrast=1.06:brightness=0.03:saturation=1.16,colorbalance=rm=0.02:bm=-0.03:rh=0.01:bh=-0.02"
def shot(i,only=None,stills=False):
    """render one shot (i==len(SH): end card). Returns encoded part path or stills."""
    assets(); n0=round((starts[i] if i<len(SH) else CARD)*FPS);n=round((SH[i][2] if i<len(SH) else END-CARD)*FPS);low=False
    if i<len(SH):
        c,ss,d,sp_=SH[i];low=c in LOW;w,h=(918,1632) if low else (W,H)
        den='hqdn3d=2:1.5:4:4,' if low else ''
        r=sp.Popen(['ffmpeg','-v','error','-threads','2','-ss',str(ss),'-i',src(c),'-an','-vf',f"setpts=(PTS-STARTPTS)/{sp_},fps={FPS},{den}scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},unsharp=5:5:0.5,{GR}",'-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE)
    res=[]
    if not stills:
        p=f'{WK}/p{i:02d}.mp4';e=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','2','-preset','fast','-crf','19','-pix_fmt','yuv420p',p],stdin=sp.PIPE)
    last=None
    for k in range(n):
        t=(n0+k)/FPS
        if i<len(SH):
            b=r.stdout.read(w*h*3)
            if len(b)==w*h*3: last=b
            if only is not None and k not in only: continue
            fr=Image.frombytes('RGB',(w,h),last)
            z=1+.045*(k/n) if i%2==0 else 1.045-.045*(k/n);cw,chh=w/z,h/z;fr=fr.resize((w,h),Image.BICUBIC,box=((w-cw)/2,(h-chh)/2,(w+cw)/2,(h+chh)/2))
            if low:
                bg=fr.resize((54,96),Image.BOX).filter(ImageFilter.GaussianBlur(4)).resize((W,H),Image.BICUBIC);im=Image.blend(bg,Image.new('RGB',(W,H),NAVY),.62).convert('RGBA')
                pos=(81,120);im.paste(fr,pos,A['cm']);im.alpha_composite(A['cb'],pos)
            else: im=fr.convert('RGBA')
            overlay(im,t)
        else:
            if only is not None and k not in only: continue
            im=endcard(t)
        im=im.convert('RGB')
        if stills: res.append((t,im.resize((360,640),Image.LANCZOS)))
        else: e.stdin.write(im.tobytes())
    if i<len(SH): r.stdout.close();r.terminate();r.wait()
    if stills: return res
    e.stdin.close();assert e.wait()==0;return p
def audio(out):
    sp.run([sys.executable,H0+'/music.py',WK+'/music.wav'],check=True)
    inp=['-i',WK+'/music.wav'];fc=['[0]volume=0.85[m]'];lab='[m]';k=1
    # natural room sound: quiet bed, louder for games and toasts
    for i,(c,ss,d,v) in enumerate(SH):
        g=-24 if (22<=starts[i]<32 or starts[i]>=40 or i==1) else -34
        inp+=['-ss',str(ss),'-t',str(d*v),'-i',src(c)]
        fc.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,atempo={v},highpass=f=140,loudnorm=I={g}:TP=-6,aresample=48000,afade=t=in:d=0.12,afade=t=out:st={d-.15}:d=0.15,adelay={int(starts[i]*1000)}:all=1[a{k}]');lab+=f'[a{k}]';k+=1
    ev=[('sparkle_2',0.0,.5),('riser_1',2.1,.35),('chime_1',44.0,.5),('sparkle_1',45.0,.45),('pop_1',45.65,.5),('camera_shutter_1',2.0,.3)]
    for a,_,_ in SEC: ev+=[('swoosh_transition_1',max(0,a-.25),.4),('pop_1',a+.2,.45)]
    ev+=[('whoosh_1',43.6,.4),('sparkle_1',32.3,.4)]
    for f,at,g in ev:
        inp+=['-i',f'{H0}/sfx/{f}.mp3'];fc.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g},adelay={int(at*1000)}:all=1[a{k}]');lab+=f'[a{k}]';k+=1
    fc.append(f'{lab}amix=inputs={k}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[o]')
    sp.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',';'.join(fc),'-map','[o]','-t',str(END),'-c:a','aac','-b:a','192k',out],check=True)
if __name__=='__main__':
    os.makedirs(WK,exist_ok=True); n=len(SH)+1
    if len(sys.argv)>4:
        ts=[float(x) for x in sys.argv[5:]]; jobs={}
        for t in ts:
            i=max(j for j,s in enumerate(starts+[CARD]) if s<=t);jobs.setdefault(i,set()).add(int((t-(starts+[CARD])[i])*FPS))
        with ProcessPoolExecutor(4) as ex: r=[x for l in ex.map(shot,jobs,jobs.values(),[True]*len(jobs)) for x in l]
        c=7;sh=Image.new('RGB',(c*360,(len(r)+c-1)//c*640))
        for j,(t,im) in enumerate(r): sh.paste(im,(j%c*360,j//c*640))
        sh.save(OUT)
    else:
        with ProcessPoolExecutor(4) as ex:
            au=ex.submit(audio,WK+'/a.m4a');ps=list(ex.map(shot,range(n)));au.result()
        open(WK+'/l.txt','w').write(''.join(f"file '{p}'\n" for p in ps))
        sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',WK+'/l.txt','-i',WK+'/a.m4a','-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',OUT],check=True)
