"""Final cut: hook -> doctor's greeting clip -> narrated film with the walking 3D avatar.
python3 film.py <workdir> out.mp4 [still frame numbers...]
workdir: fv/ (1110 film frames), fv2/ (frames 168-181 without caption), av/avr/ (avatar PNGs), cap0.png cap1.png, clip.mp4, vo/Charon.wav, bed.wav, sfx/"""
import sys,os,bisect,subprocess,math
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import acts,intro,cards
from acts import sm,c01
D,OUT=sys.argv[1:3];D=os.path.abspath(D);OUT=os.path.abspath(OUT);os.chdir(D)
W,H=1080,1920;CLIPS={'clip.mp4':(233,[(2.45,5.0),(5.03,7.7)]),'rentgen.mp4':(218,[(2.05,4.58),(4.6,7.2)]),'rentgen2.mp4':(234,[])}   # rentgen2 has its own burned-in captions
CF=os.environ.get('CLIP','rentgen.mp4');HV=os.environ.get('HOOKV')   # HOOKV: the doctor's own hook recording -> animated intro + photo cards
HOOK,CLIP,C0,END,X=round(intro.PRE*30) if HV else 66,CLIPS[CF][0],168,(round(acts.RT['len']*30) if acts.RT else 1110),8;FV=os.environ.get('FV','fv');VOICE=os.environ.get('VOICE','vo/Charon.wav');BED=os.environ.get('BED','bed.wav');FEET=1290;TOT=HOOK+CLIP+END-C0
AVD=os.environ.get('AVR','av/avr');AVF=sorted(int(f[:4]) for f in os.listdir(AVD) if f[4:]=='.png' and f[:4].isdigit())
CAPS=CLIPS[CF][1];cap=[Image.open(f'cap{i}.png').convert('RGBA') for i in(0,1)]
clip=subprocess.Popen(['ffmpeg','-v','error','-i',CF,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
def film(n): return Image.open(f'fv2/{n:05d}.jpg' if FV=='fv' and C0<=n<180 else f'{FV}/{n:05d}.jpg').convert('RGB')
def fadea(im,k):
    if k>=1: return im
    im=im.copy();im.putalpha(im.getchannel('A').point(lambda v:int(v*k)));return im
def disc(cv,x,k):
    if k<=0.01: return
    o=Image.new('RGBA',(W,H));d=ImageDraw.Draw(o);w=142*k
    d.ellipse([x-w,FEET-2,x+w,FEET+46],fill=(20,60,58,255));d.ellipse([x-w,FEET-18,x+w,FEET+30],fill=(52,112,106,255),outline=(178,226,214,255),width=4);cv.alpha_composite(o)
def doc(im,n):
    T=n/30;x=acts.pos(T);cv=im.convert('RGBA');q=acts.inv(30.275);a=c01(1-abs(T-q)/.3);T=acts.g(T)
    disc(cv,acts.LX,sm((T-6.7)/.25)*sm((13.15-T)/.25));disc(cv,acts.RX,sm((T-13.75)/.25))
    p=Image.open(f'{AVD}/{AVF[max(0,bisect.bisect(AVF,n)-1)]:04d}.png').convert('RGBA');s=0.94
    o=Image.new('RGBA',(W,H));ImageDraw.Draw(o).ellipse([x-118,FEET-22,x+118,FEET+20],fill=(0,10,10,150));cv.alpha_composite(o.filter(ImageFilter.GaussianBlur(11)))
    p=p.resize((int(600*s),int(666*s)),3);l=Image.new('RGBA',(W,H));l.paste(p,(int(x-300*s),int(FEET-630*s)));cv.alpha_composite(l)
    return Image.blend(cv.convert('RGB'),im,a) if a else cv.convert('RGB')
def frame(f,c=None):
    if f<HOOK: return intro.pre(f/30) if HV else film(f)
    if f<HOOK+CLIP:
        i=f-HOOK;t=i/30;im=c
        for (a,b),q in zip(CAPS,cap):
            if a<=t<b: v=im.convert('RGBA');v.alpha_composite(fadea(q,min(sm((t-a)/.16),sm((b-t)/.12))));im=v.convert('RGB')
        im=Image.blend(im,film(C0),sm((i-CLIP+X+1)/(X+1))) if i>=CLIP-X else im
        return intro.opening(im,i/30) if HV else im
    n=C0+f-HOOK-CLIP;im=doc(film(n),n);return cards.overlay(im,n/30) if HV else im
def nextclip():
    b=clip.stdout.read(W*H*3);return Image.frombytes('RGB',(W,H),b)
if len(sys.argv)>3:
    S=[int(v) for v in sys.argv[3:]];o=[]
    for f in range(max(S)+1):
        c=nextclip() if HOOK<=f<HOOK+CLIP else None
        if f in S: o.append(frame(f,c).resize((330,587)))
    k=8;g=Image.new('RGB',(330*min(k,len(o)),587*math.ceil(len(o)/k)))
    for i,m in enumerate(o): g.paste(m,(i%k*330,i//k*587))
    g.save(OUT);sys.exit()
v0=HOOK/30;v1=(HOOK+CLIP)/30;off=v1-C0/30;ms=lambda s:int(s*1000)
steps=[acts.inv(t)+off for a,b,u,v in acts.WALKS for t in np.arange(a+.12,b,(b-a)/(abs(v-u)/146))]
EV=[('whoosh_1',v0-.35,.35),('whoosh_2',v1-.4,.35)]+[('pop_1',acts.inv(t)+off,.16) for t in(8.2,14.3,15.7,21.0,26.8)]
if HV: EV=EV[1:]+[('pop_1',1.05,.35),('pop_2',intro.CLK-.02,.6),('whoosh_1',intro.IR0,.4)]+[('pop_1',c[5]+off,.3) for c in cards.CARDS]+[('pop_1',c[4]+off,.22) for c in cards.STICK]
inp=['-i',VOICE,'-i',CF,'-i',BED];fc=[
 '[1]aresample=48000,highpass=f=70,loudnorm=I=-15:TP=-2,aresample=48000,aformat=channel_layouts=stereo,asplit[h0][h1]',
 '[h0]anullsink;[%d]aresample=48000,atrim=2.33:5.2,asetpts=PTS-STARTPTS,highpass=f=80,afade=in:d=0.04,afade=out:st=2.75:d=0.12,volume=%sdB,aformat=channel_layouts=stereo,adelay=60:all=1[hk]'%(len(EV)+5,os.environ.get('HOOKDB','1')) if HV else f'[h0]atrim=0:2.15,afade=out:st=2.05:d=0.1,volume=-3dB[hk]',f'[h1]atrim=start={C0/30},asetpts=PTS-STARTPTS,adelay={ms(v1)}:all=1[na]',
 f'[2:a]aresample=48000,loudnorm=I=-15:TP=-2,aresample=48000,aformat=channel_layouts=stereo,afade=out:st={CLIP/30+(.03 if CF!="clip.mp4" else -.047)}:d=0.05,volume=-4dB,adelay={ms(v0)}:all=1[cl]',
 '[hk][cl][na]amix=3:normalize=0:duration=longest,apad,asplit[v][k]',
 '[3]aresample=48000,aformat=channel_layouts=stereo,asplit[b0][b1]',f'[b0]atrim=0:{v0+.25},afade=out:st={v0-.25}:d=0.5[m0]',f'[b1]atrim=start={C0/30},asetpts=PTS-STARTPTS,afade=in:d=0.6,adelay={ms(v1)}:all=1[m1]',
 '[m0][m1]amix=2:normalize=0:duration=longest,volume=0.28,apad[b]','[b][k]sidechaincompress=threshold=0.03:ratio=5:attack=30:release=350[d]']
for j,(f,t,v) in enumerate(EV): inp+=['-i',f'sfx/{f}.mp3'];fc.append(f'[{j+4}]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={ms(t)}:all=1[e{j}]')
# soft synthetic footsteps
sr=48000;st=np.zeros(int((TOT/30+1)*sr));g=np.random.default_rng(3)
for t in steps:
    u=np.arange(int(.12*sr))/sr;q=np.sin(2*np.pi*(95*u-180*u*u))*np.exp(-u*42)*.5+np.convolve(g.normal(size=len(u)),np.ones(14)/14,'same')*np.exp(-u*75)*.5;i=int(t*sr);st[i:i+len(q)]+=q
import wave
with wave.open('steps.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(st*.14,-1,1)*32767).astype('<i2').tobytes())
j=len(EV)+4;inp+=['-i','steps.wav']+(['-i',HV] if HV else []);fc.append(f'[{j}]aformat=channel_layouts=stereo[stp]')
fc.append('[v][d][stp]'+''.join(f'[e{i}]' for i in range(len(EV)))+f'amix={len(EV)+3}:normalize=0,volume=2.5dB,alimiter=limit=0.84:level=0,atrim=0:{TOT/30},afade=out:st={TOT/30-.6}:d=0.6[a]')
fc.append(f'[0]fade=out:st={TOT/30-.6}:d=0.6,format=yuv420p[p]')
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-']+inp+['-filter_complex',';'.join(fc),'-map','[p]','-map','[a]','-t',str(TOT/30),'-c:v','libx264','-crf','20','-preset','medium','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
from concurrent.futures import ThreadPoolExecutor
from collections import deque
with ThreadPoolExecutor(4) as ex:
    q=deque()
    for f in range(TOT):
        q.append(ex.submit(frame,f,nextclip() if HOOK<=f<HOOK+CLIP else None))
        if len(q)>12: enc.stdin.write(q.popleft().result().tobytes())
    while q: enc.stdin.write(q.popleft().result().tobytes())
enc.stdin.close();sys.exit(enc.wait())
