"""Original score + foley. LIB=~/lemo-opuscar; run with its .venv python: score.py CLIPS_DIR OUT.wav"""
import os,sys,json,glob,subprocess as sp
LIB=os.path.expanduser(os.environ.get('LIB','~/lemo-opuscar'));sys.path.insert(0,LIB)
import numpy as np,soundfile as sf
from core.audio import sampler as S
from core.audio.sfx import SR,add,limit,hp,lp,whoosh,pop,ding,thump,noise,bp
HERE=os.path.dirname(os.path.abspath(__file__));CL,OUT=sys.argv[1:3];S.seed(5)
B=2.6;b=B/4;DUR=52.5;N=int(DUR*SR);ev=[]
CH={'D':(38,[62,66,69,74]),'A':(33,[61,64,69,73]),'Bm':(35,[62,66,71,74]),'G':(31,[62,67,71,74]),'Em':(40,[64,67,71,76])}
bars=['D','A','D','Bm','G','A','D','G','Em','A','Bm','-','D','Em','A','G','A','D','G','D']
for i,c in enumerate(bars):
    t=i*B
    if c=='-': continue
    root,ns=CH[c];ring=6<=i<11;gift=12<=i<15;fin=i>=16
    lo=root+12 if root<38 else root
    ev.append((t,'harp',lo,2.4,.6,-.1,.8))
    arp=[ns[0]-12,ns[1]-12,ns[2]-12,ns[3]-12,ns[1],ns[3]-12,ns[2]-12,ns[1]-12]
    if i<19:
        for k,n in enumerate(arp): ev.append((t+k*b/2,'harp',n,1.2,.42+.08*(k%4==0),-.35+.08*k,.6))
    if ring or gift or fin and i<19:
        for q in(0,2): ev.append((t+q*b,'cellos_pizz',lo,.6,.6,.2,.7))
        for q in(1,3):
            for n in ns[:3]: ev.append((t+q*b,'violins_pizz',n,.4,.45,.35,.32))
        for k in range(8): ev.append((t+k*b/2,'sleighbells',None,.3,.5 if k%2==0 else .28,.5,.16))
    if i>=2 and not ring:
        g=.26 if not fin else .5
        for n in ns[:3]: ev.append((t,'violins',n,B*1.02,.45,.25,g*.5))
        ev.append((t,'cellos',lo+12,B*1.02,.45,-.25,g*.55))
# melody: (beats, midi or None) — original tune
M={0:[(1,78),(1,81),(1,86),(1,85)],1:[(1.5,83),(.5,81),(2,76)],
2:[(1,78),(.5,79),(.5,81),(2,86)],3:[(1,83),(.5,81),(.5,78),(2,74)],4:[(1,79),(.5,81),(.5,83),(1,86),(1,83)],5:[(1.5,81),(.5,79),(2,76)],
6:[(.5,78),(.5,81),(.5,78),(.5,81),(1,86),(1,81)],7:[(.5,79),(.5,83),(.5,79),(.5,83),(1,88),(1,86)],8:[(.5,79),(.5,83),(.5,88),(.5,86),(1,83),(1,79)],9:[(.5,81),(.5,85),(.5,88),(.5,85),(2,81)],10:[(1,78),(1,83),(2,86)],
12:[(1,86),(.5,85),(.5,83),(2,81)],13:[(1,79),(.5,83),(.5,81),(2,79)],14:[(1,81),(.5,83),(.5,85),(2,88)],15:[(1,86),(1,83),(2,79)],
16:[(.5,81),(.5,83),(.5,85),(.5,88),(2,93)],17:[(1,90),(.5,91),(.5,93),(2,98)],18:[(1,95),(.5,93),(.5,91),(1,90),(1,88)],19:[(4,86)]}
for i,m in M.items():
    t=i*B
    for d,n in m:
        ev.append((t,'glockenspiel',n,1.6,.42,.1,.34));ev.append((t,'harp',n-12,1.4,.62,-.05,.7))
        if i>=16: ev.append((t,'flute',n-12,d*b*.95,.5,-.2,.33))
        t+=d*b
for k,n in enumerate([62,66,69,74,78,81,86,90,93,98]): ev.append((19*B+k*.09,'harp',n,3,.55,-.3+.06*k,.6))
ev+=[(17*B,'triangle','open',2,.5,.4,.3),(19*B,'tubular_bells',62,4,.45,0,.4),(17*B,'tubular_bells',62,4,.45,0,.35)]
mus=S.render(ev,DUR+2)[:N];mus=S.room(mus,size=.55,mix=.2)[:N]
fx=np.zeros((N,2),np.float32)
def F(x,t,g,p=0): 
    if t<DUR: add(fx,np.asarray(x,np.float32),max(0,t),g,p)
def file(n): 
    r=sp.run(['ffmpeg','-v','error','-i',f'{HERE}/sfx/{n}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout;return np.frombuffer(r,np.float32)
sw,pp,s1,s2,ch=[file(n) for n in('swoosh_transition_1','pop_1','sparkle_1','sparkle_2','chime_1')]
def paper(d): x=bp(noise(d),1800,7500);k=np.abs(lp(noise(d),28));k/=k.max();return x*k*np.hanning(len(x))
def light(v=1): return ding(v)
# snowy wind bed on the house scenes
w=lp(noise(DUR),420)*(.6+.4*np.sin(np.arange(N)/SR*.7));w=w[:N]/np.abs(w).max();env=np.interp(np.arange(N)/SR,[0,14.8,15.8,38.6,39.4,52,52.5],[1,1,.1,.1,1,1,0]);fx+=(w*env*.05)[:,None]
for x in(.5,.75,1,1.125,1.25,1.375,1.5,1.625): F(light(),x*B,.05,(x-1)*.6);F(pp,x*B,.16)
F(s2,1.75,.22);F(paper(.5),2.4,.3)
for t in(4.8,7.35,9.95,12.55): F(whoosh(.8),t,.10)
for t in(5.35,7.95,10.55,13.15,39.45,15.95,21.15,31.3): F(paper(.45),t,.34);F(pp,t+.12,.2)
for c in(15.6,28.6,39.0): F(sw,c-.45,.34);F(paper(.6),c-.4,.5);F(thump(1,95),c-.03,.28);F(paper(.5),c+.08,.35)
for k in range(1,5): F(paper(.7),(6+k)*B-.7,.26,.3);F(pp,(6+k)*B-.02,.14)
o=11*B+2*b                              # silence, a rattle, then the box opens
for k in range(7): F(thump(1,150),11*B+.55+k*.1,.05+.01*k);F(paper(.12),11*B+.55+k*.1,.12)
F(thump(1,70),o,.5);F(ch,o,.5);F(s2,o+.1,.45)
for i in range(3): t=(11.75+i)*B;F(whoosh(.7),t-.4,.22,(-1)**i*.3);F(s1,t+.35,.2);F(thump(1,120),t+.4,.12)
F(ch,46.2,.4);F(s1,46.45,.35);F(paper(.5),47.6,.3)
rg=np.random.default_rng(3)
for x,p in((17.35,-.5),(17.6,.5),(17.95,-.6),(18.2,.6),(18.6,-.3),(18.95,.4),(19.25,-.6)):   # distant fireworks
    F(lp(thump(1,60),900),x*B,.24,p);n=noise(1.1);F(hp(n,3500)*np.exp(-np.arange(len(n))/SR/.3)*(rg.random(len(n))>.985),x*B+.12,.22,p)
# quiet room sound under each clip
rm=np.zeros((N,2),np.float32);C=json.load(open(HERE+'/clips.json'))
use=[('w0',0,5,.8),('w1',5.3,2.1,.5),('w2',8,2.4,.5),('w3',10.6,2.4,.5),('w4',13.2,2.2,.5),('r1',7*B,2.5,.9),('r2',8*B,2.5,1),('r3',9*B,1.5,1),('r4',10*B,2.4,1),('g1',12.75*B,2,.6),('g2',13.75*B,2,.8),('w5',39.2,3.3,1.2)]
for k,t,d,g in use:
    c,ss,D=C[k];r=sp.run(['ffmpeg','-v','error','-ss',str(ss),'-t',str(min(d,D)),'-i',glob.glob(f'{CL}/{c}*.mp4')[0],'-ac','1','-ar',str(SR),'-af','highpass=f=160,lowpass=f=7000','-f','f32le','-'],capture_output=True,check=True).stdout
    x=np.frombuffer(r,np.float32).copy();x=np.clip(x*(.1/max(1e-4,np.sqrt((x**2).mean()))),-.5,.5);n=int(.25*SR);x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n);add(rm,x,t,.17*g,0)
if os.environ.get('STORY'):   # 20 s cut: whole bars of the same score, foley placed again on the new cuts
    SEG=[(0,0,5.2),(5.2,18.2,2.6),(7.8,28.6,5.2),(13,44.2,7)];DUR=20.0;M=int(DUR*SR);k=int(.05*SR)
    def cut(x):
        y=np.zeros((M,2),np.float32)
        for a,f,d in SEG:
            i,j,n=int(a*SR),int(f*SR),int(d*SR);p=k if a else 0;q=x[j-p:j+n].copy()
            if p:q[:p]*=np.linspace(0,1,p)[:,None]
            q=q[:M-(i-p)];
            if a+d<DUR:q[-k:]*=np.linspace(1,0,k)[:,None]
            y[i-p:i-p+len(q)]+=q
        return y
    mus,rm=cut(mus),cut(rm);N=M;fx=np.zeros((N,2),np.float32);wb=w[:N];fx+=(wb*np.interp(np.arange(N)/SR,[0,4.8,5.2,12.9,13.4,19.5,20],[1,1,.1,.1,1,1,0])*.05)[:,None]
    for x in(.5,.75,1,1.125,1.25,1.375,1.5,1.625):F(light(),x*B,.05,(x-1)*.6);F(pp,x*B,.16)
    F(s2,1.75,.22);F(paper(.5),2.4,.3)
    for c in(5.2,7.8,13):F(sw,c-.45,.34);F(paper(.6),c-.4,.5);F(thump(1,95),c-.03,.28);F(paper(.5),c+.08,.35)
    for j in range(7):F(thump(1,150),8.35+j*.1,.05+.01*j);F(paper(.12),8.35+j*.1,.12)
    F(thump(1,70),9.1,.5);F(ch,9.1,.5);F(s2,9.2,.45)
    for i,t in enumerate((9.75,11.05)):F(whoosh(.7),t-.4,.22,(-1)**i*.3);F(s1,t+.35,.2);F(thump(1,120),t+.4,.12)
    F(ch,15,.4);F(s1,15.25,.35);F(paper(.5),16.4,.3)
    for x,p in((17.35,-.5),(17.6,.5),(17.95,-.6),(18.2,.6),(18.6,-.3),(18.95,.4)):F(lp(thump(1,60),900),x*B-31.2,.24,p)
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
mus*=10**((-19-rms(mus))/20);print('music',rms(mus),'fx',rms(fx),'room',rms(rm))
mix=mus+fx*.75+rm;mix*=np.minimum(1,(DUR-np.arange(N)/SR)/.9)[:,None]
sf.write(OUT,limit(mix,.9) if mix.ndim==1 else np.stack([limit(mix[:,0],.9),limit(mix[:,1],.9)],1),SR)
