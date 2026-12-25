"""Nylon guitar, pen-on-paper sound and the shared narration -> mix.wav. Run with the lemo-opuscar .venv python; LIB = library folder."""
import json,os,sys,numpy as np,soundfile as sf
LIB=os.environ.get('LIB',os.path.expanduser('~/lemo-opuscar')); sys.path.insert(0,LIB+'/core/audio')
import sfx; from pluck import pluck; from scipy.signal import butter,sosfilt
from scipy.ndimage import gaussian_filter1d as gf
D=os.path.dirname(os.path.abspath(__file__)); SR=sfx.SR; N=int(SR*13.5); t=np.arange(N)/SR
voice,sr=sf.read(D+'/../audio/voice.wav'); 
if sr!=SR:
    import soxr; voice=soxr.resample(voice,sr,SR)
voice=voice[:N]; voice=np.pad(voice,((0,N-len(voice)),(0,0)))
# melody: minor and halting while the knot tightens, a rest, then opening in major as it loosens
mus=np.zeros((N,2))
for at,p,v,d in [(0.0,'A3',.55,1.2),(.42,'C4',.5,.9),(.85,'E4',.55,.7),(1.35,'F4',.6,.5),(1.75,'E4',.6,.45),(2.12,'G#3',.75,1.6),
  (3.05,'A3',.5,1.0),(3.7,'C4',.45,.9),(4.35,'B3',.5,.9),(5.0,'F3',.55,1.0),(5.6,'E3',.6,.55),
  (6.45,'C4',.5,.6),(6.75,'E4',.5,.6),(7.05,'G4',.55,.6),(7.35,'C5',.6,1.2),(7.95,'B4',.5,.6),(8.25,'G4',.5,.6),(8.6,'A4',.55,.9),(9.05,'E4',.5,.6),(9.4,'F4',.5,.6),(9.75,'G4',.6,.8),
  (10.1,'C3',.7,3.2),(10.16,'G3',.55,3.1),(10.22,'E4',.55,3.1),(10.3,'C5',.65,3.0)]:
    sfx.add(mus,pluck('nylon_guitar',p,d,v),at,1.0,-.1)
# pen: band-passed noise that follows the nib's speed, with paper ticks
ev=json.load(open(D+'/events.json')); ev=[e for e in ev['ev'] if e['type']=='pen']
sp=gf(np.interp(t,[e['t'] for e in ev],[e['v'] for e in ev]),SR*.03); a=np.sqrt(np.clip(sp,0,3000)/1500)
rng=np.random.default_rng(3); n=rng.standard_normal(N); bp=lambda x,l,h:sosfilt(butter(2,[l,h],'band',fs=SR,output='sos'),x)
k=np.clip(sp/2500,0,1); pen=(bp(n,900,3200)*(1-k)+bp(n,2200,7500)*k)*a*(.75+.5*gf(rng.standard_normal(N),SR*.012)*np.sqrt(SR*.012*3.5))
tick=np.zeros(N); w=rng.random(N)<sp/1500*60/SR; tick[w]=rng.random(w.sum()); pen=pen*.05+bp(tick,1500,6000)*.10
pan=np.clip(np.interp(t,[e['t'] for e in ev],[(e['x']-540)/900 for e in ev]),-.4,.4); pen=np.stack([pen*np.sqrt(1-pan),pen*np.sqrt(1+pan)],1)
fx=np.zeros((N,2)); sfx.add(fx,sfx.whoosh(.7),6.2,.10,0); sfx.add(fx,sfx.thump(.5),2.12,.25,0)
env=gf((np.abs(voice).max(1)>.012).astype(float),SR*.12)[:,None]
vm=voice[:,0]; vm=sfx.compress(vm/np.abs(vm).max()); voice=np.stack([vm,vm],1); act=np.abs(vm)>.02
rms=lambda x:np.sqrt((x**2).mean()); voice*=.12/rms(vm[act]); mus*=.052/rms(mus)*(1-.45*env); pen*=(1-.37*env)
m=voice+mus+pen+fx; m[-int(.6*SR):]*=np.linspace(1,0,int(.6*SR))[:,None]; m*=.9/np.abs(m).max(); sf.write(sys.argv[1],m,SR); print('ok',rms(pen),rms(mus))
