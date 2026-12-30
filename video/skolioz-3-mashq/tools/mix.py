"""Овоз + SFX (assets/sfx, CC0) + ўзимиз синтез қилган мусиқа -> public/audio/mix*.m4a"""
import numpy as np, subprocess, os
H=os.path.dirname(os.path.abspath(__file__))+'/..'; SFX=H+'/../../assets/sfx/'; SR=44100; DUR=1185/30; N=int(SR*DUR)
def load(p,trim=False):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p]+(['-af','silenceremove=start_periods=1:start_threshold=-45dB'] if trim else [])+['-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32); return a.copy()
CUT=[0,5.0,12.7,20.75,29.4,99]; LEAD,GAP=.25,.45
def T(s): return s+LEAD+GAP*max(i for i,c in enumerate(CUT) if s>=c)
S=[0,5.55,13.7,22.2,31.3]
v=load(H+'/audio/voice.mp3'); voice=np.zeros(N)
for i in range(5):
    a,b=int(CUT[i]*SR),min(int(CUT[i+1]*SR),len(v)); seg=v[a:b].copy(); f=min(300,len(seg)); seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f); o=int((CUT[i]+LEAD+GAP*i)*SR); voice[o:o+len(seg)]+=seg[:N-o]
fx=np.zeros(N); C={}
def put(n,t,g):
    if n not in C: x=load(SFX+n,True); C[n]=x/max(1e-6,np.abs(x).max())
    x=C[n]; o=int(t*SR); m=min(len(x),N-o); fx[o:o+m]+=x[:m]*g
put('whoosh_1.mp3',.0,.22); put('click_1.mp3',.9+.3,.4); put('riser_1.mp3',T(3.75)-1.2,.10); put('pop_1.mp3',T(3.28),.3); put('swoosh_transition_1.mp3',T(3.28)+.52,.22); put('chime_1.mp3',T(4.7),.2)
for s in S[1:]: put('whoosh_2.mp3',s-.2,.3); put('pop_1.mp3',s+.22,.26)
for t in (6.2,7.84,13.88,15.04,23.12,24.16,29.6,31.16): put('pop_2.mp3',T(t),.24)
for t in (9.64,10.52,17.8,25.24,26.32): put('click_1.mp3',T(t)+.45,.38)
for t in (11.48,19.2,27.24): put('ding_success_1.mp3',T(t),.2)
put('pop_1.mp3',T(33.6),.32); put('sparkle_1.mp3',T(33.6)+.4,.22)
# мусиқа: 92 bpm, юмшоқ пад + арпеджио + енгил зарб
rng=np.random.default_rng(7); B=60/92; mus=np.zeros(N)
hz=lambda m:440*2**((m-69)/12)
ch=[[57,60,64,67],[53,57,60,64],[48,55,60,64],[55,59,62,67]]
def add(x,t,g):
    o=int(t*SR); m=min(len(x),N-o)
    if m>0: mus[o:o+m]+=x[:m]*g
bar=0
while bar*4*B<DUR:
    c=ch[bar%4]; t0=bar*4*B; tt=np.arange(int(4.6*B*SR))/SR; env=np.minimum(tt/.5,1)*np.minimum((tt[-1]-tt)/.6,1)
    add(sum(np.sin(2*np.pi*hz(n)*tt*(1+d))+.3*np.sin(4*np.pi*hz(n)*tt) for n in c for d in(-.0016,.0016))*env,t0,.018)
    add((np.sin(2*np.pi*hz(c[0]-12)*tt)+.25*np.sin(4*np.pi*hz(c[0]-12)*tt))*env*np.exp(-tt*.5),t0,.09)
    for k in range(8):
        n=[c[0],c[2],c[3],c[1]+12,c[2]+12,c[3],c[2],c[1]+12][k]+12; q=np.arange(int(.9*SR))/SR
        add((np.sin(2*np.pi*hz(n)*q)+.35*np.sin(6*np.pi*hz(n)*q)*np.exp(-q*14))*np.exp(-q*5.5)*np.minimum(q/.004,1),t0+k*B/2,.05*(1 if k%2==0 else .7))
    if t0>S[1]-.5 and t0<S[4]:
        for k in range(4):
            q=np.arange(int(.3*SR))/SR
            if k%2==0: add(np.sin(2*np.pi*(48*q+22*(1-np.exp(-q*28))/28*4))*np.exp(-q*13),t0+k*B,.22)
            h=np.arange(int(.05*SR))/SR; add(np.diff(rng.standard_normal(len(h)+1))*np.exp(-h*90),t0+(k+.5)*B,.022)
    bar+=1
mus*=np.minimum(np.arange(N)/SR/.4,1)*np.minimum((DUR-np.arange(N)/SR)/1.6,1)
# овоз пайтида мусиқа пасаяди
w=int(.25*SR); lv=np.sqrt(np.convolve(voice**2,np.ones(w)/w,'same')); on=(lv>.012).astype(float); k=int(.35*SR); on=np.convolve(on,np.hanning(k)/np.hanning(k).sum(),'same'); mus*=1-.42*on
voice/=np.sqrt((voice[np.abs(voice)>.01]**2).mean())/.16
for nm,m in(('mix',1),('mix-musiqasiz',0)):
    x=voice+fx*.8+mus*m*1.15
    raw=x.astype(np.float32).tobytes(); G=0
    for _ in range(3):  # -14 LUFS га етгунча ўлчаб мослаймиз
        e=subprocess.run(['ffmpeg','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'volume={G}dB,alimiter=limit=0.82:attack=4:release=60:level=false,aformat=channel_layouts=stereo,ebur128','-f','null','-'],input=raw,capture_output=True).stderr.decode()
        G+=-14-float(e.rsplit('I:',1)[1].split('LUFS')[0])
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'volume={G}dB,alimiter=limit=0.82:attack=4:release=60:level=false','-ac','2','-c:a','aac','-b:a','192k',f'{H}/public/audio/{nm}.m4a'],input=x.astype(np.float32).tobytes(),check=True)
r=lambda x:20*np.log10(np.sqrt((x**2).mean())); print('voice',r(voice),'mus',r(mus),'fx',r(fx))
