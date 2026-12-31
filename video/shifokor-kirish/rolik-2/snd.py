import numpy as np,subprocess,sys
from scipy.signal import butter,sosfilt
SR=48000;D='sfx/assets/sfx/';SRC='/root/.claude/uploads/b9678fcb-cdfa-571c-95b2-706e4c7cca17/02918fea-IMG_38112.mp4'
def rd(p,*a):
    b=subprocess.run(['ffmpeg','-v','error',*a,'-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout
    return np.frombuffer(b,np.float32).reshape(-1,2).copy()
def lib(n,pk=1.):x=rd(D+n+'.mp3');return x/np.abs(x).max()*pk
rng=np.random.default_rng(0);T=lambda d:np.arange(int(d*SR))/SR
noise=lambda d:rng.normal(0,1,int(d*SR))
def f(x,lo=None,hi=None):
    if lo:x=sosfilt(butter(2,lo,'high',fs=SR,output='sos'),x)
    if hi:x=sosfilt(butter(2,hi,'low',fs=SR,output='sos'),x)
    return x
N=lambda x,p=1.:x/np.abs(x).max()*p
st=lambda x,p=0.:np.stack([x*(1-max(0,p)),x*(1+min(0,p))],1)
def boom(d=1.2,f0=95):t=T(d);return N(np.sin(2*np.pi*(38*t+(f0-38)*(1-np.exp(-t*14))/14))*np.exp(-t*4)+.5*f(noise(d),None,700)*np.exp(-t*18)/.2*.3)
def thunder(d,sharp):
    t=T(d);e=np.exp(-t*1.7)*(1+.7*np.abs(f(noise(d),None,5))/.01*.02);x=f(noise(d),25,170)*e*5
    for k in range(6):o=rng.uniform(0,.35);g=np.where(t>o,np.exp(-(t-o).clip(0)*14),0);x+=f(noise(d),200,5200)*g*sharp*rng.uniform(.3,1)
    return N(np.tanh(x*1.2))
def zap(d):
    t=T(d);g=np.repeat((rng.random(int(d*90)+1)>.5)*rng.random(int(d*90)+1),SR//90+1)[:len(t)];return N(f(noise(d)*g+.5*np.sign(np.sin(2*np.pi*100*t))*g,900,9000))
def mix(n,lv):
    vo=rd(SRC,'-ss','0.85');off=int(lv/30*SR);L=off+len(vo);S=np.zeros((L,2))
    def put(x,t,g=1.):
        if x.ndim==1:x=st(x)
        i=int(t*SR);x=x[:max(0,L-i)];S[i:i+len(x)]+=x*g
    if n=='pieces':
        put(lib('riser_2'),max(0,1.65-1.97),.35);put(lib('whoosh_1'),.12,.45);put(lib('whoosh_2'),.55,.4)
        for k in range(22):
            t0=.72+k*.04+rng.uniform(0,.02);t=T(.12);fr=rng.uniform(2200,5200);put(st((np.sin(2*np.pi*fr*t)+.5*np.sin(2*np.pi*fr*2.76*t))*np.exp(-t*60),rng.uniform(-.7,.7)),t0,.13)
        put(boom(.9),1.66,.6);put(lib('sparkle_1'),1.66,.4)
    if n=='curtain':
        t=T(.85);h=np.zeros_like(t)
        for k in range(26):o=k*.031;h+=np.where(t>o,np.exp(-(t-o).clip(0)*45),0)*(.35+.65*k/26)*rng.uniform(.8,1)
        put(N(f(noise(.85),160,2600)*h),0,.4);put(boom(1.,120),.85,.35)
        d=1.5;t=T(d);c=f(noise(d),3500)*np.exp(-t*3.2);put(N(c),.85,.28)
        d=1.4;t=T(d);put(N(f(noise(d),250,1800)*np.sin(np.pi*t/d)**1.5*(1+.3*np.sin(t*60))),.7,.22)
        a=lib('applause_2');a=a[:int(1.7*SR)]*np.minimum(1,np.minimum(np.linspace(0,8,int(1.7*SR)),np.linspace(5,0,int(1.7*SR))))[:,None];put(a,.95,.5)
    if n=='lightning':
        put(N(f(noise(3),None,300)),0,.05);put(thunder(1.6,.25),.32,.45);put(thunder(3.2,2.2),.89,.6);put(boom(1.4),.89,.4);put(zap(.7),.95,.3)
        put(lib('click_1'),1.47,.5)
    if n=='ambulance':
        d=3.0;t=T(d);sw=np.floor(t/.33)%2;fq=np.where(sw>0,960,770)*np.where(t<.8,1.03,np.where(t>1.8,.95,1.));ph=2*np.pi*np.cumsum(fq)/SR
        x=f(np.sin(ph)+.35*np.sin(3*ph)+.2*np.sin(5*ph),300,4500);g=np.interp(t,[0,.7,1.1,1.7,2.3,3.],[.25,1,.6,.55,.15,0]);p=np.interp(t,[0,.8,1.7,2.3],[-.8,0,0,.9])
        x=N(x)*g;put(np.stack([x*(1-p.clip(0)),x*(1+p.clip(None,0))],1),0,.27)
        for a,dd in((.15,.75),(1.68,.9)):
            t=T(dd);put(N(f(noise(dd),50,420)*np.sin(np.pi*t/dd)),a,.35)
        t=T(.4);put(N(f(noise(.4),1200,3600)*(.4+np.sin(2*np.pi*(1900*t-500*t*t)))*np.sin(np.pi*t/.4)),.52,.15)
        put(lib('whoosh_2'),1.0,.3);put(lib('pop_1'),1.2,.5);put(lib('swoosh_transition_1'),1.9,.4)
    if n=='sky':
        d=1.25;t=T(d);put(N(f(noise(d),250,1500))*(.3+.7*t/d),0,.3);put(lib('swoosh_transition_2'),1.0,.5)
        d=1.35;t=T(d);ph=2*np.pi*np.cumsum(1900-1250*(t/d)**1.4+18*np.sin(t*38))/SR;put(np.sin(ph)*np.minimum(1,t*12)*(1-.3*t/d),.33,.10)
        put(boom(1.3,130),1.7,1.);put(N(f(noise(.35),80,1500)*np.exp(-T(.35)*16)),1.7,.5)
        for o,g in((1.88,.28),(2.02,.16),(2.12,.09)):put(N(f(noise(.05),900,5000)*np.exp(-T(.05)*90)),o,g)
        d=1.1;t=T(d);put(N(f(noise(d),600,3000)*np.exp(-t*4)),1.74,.12)
    tone=lambda fr,d,dec=6,h=(1,.3,.1):(lambda t:sum(a*np.sin(2*np.pi*fr*(i+1)*t) for i,a in enumerate(h))*np.exp(-t*dec)*np.minimum(1,t*400))(T(d))
    if n=='rentgen':
        for o in(.07,.17,.24):put(N(zap(.05)),o,.25)
        t=T(2.2);hum=(np.sin(2*np.pi*50*t)+.6*np.sin(2*np.pi*100*t)+.35*np.sin(2*np.pi*150*t));put(N(hum)*np.minimum(1,t*5)*np.interp(t,[0,1.9,2.2],[1,1,0]),.2,.16)
        put(boom(.8,80),.24,.45)
        d=1.4;t=T(d);fq=420+520*np.sin(np.pi*t/d*.5)**2;x=np.sin(2*np.pi*np.cumsum(fq)/SR)*(.7+.3*np.sin(2*np.pi*23*t))+.5*N(f(noise(d),1500,6000));put(N(x)*np.sin(np.pi*t/d)**.5,.7,.16)
        put(lib('whoosh_1'),.75,.3);put(tone(1318,.9,5),1.98,.16);put(tone(1760,.9,5),2.06,.16)
    if n=='hologram':
        d=.5;t=T(d);put(N(np.sin(2*np.pi*np.cumsum(90+700*(t/d)**2)/SR)*np.sin(np.pi*t/d)),.12,.25);put(boom(.7,110),.33,.3)
        t=T(2.);x=np.sin(2*np.pi*110*t)+.6*np.sin(2*np.pi*165.6*t)+.4*np.sin(2*np.pi*220.7*t);put(N(x*(.75+.25*np.sin(2*np.pi*7*t)))*np.minimum(1,t*4)*np.interp(t,[0,1.6,2],[1,1,0]),.33,.13)
        sc=[523,622,784,932,1047,1245,1568,1865]
        for k in range(19):put(st(tone(sc[(k*3)%8]*(1+(k>9)),.14,28,(1,.2)),(-.6,.6)[k%2]),.42+k*.05,.10)
        for fr in(18,27,33,41,46):put(st(np.sign(np.sin(2*np.pi*rng.uniform(80,900)*T(.07)))*np.repeat(rng.random(25),135)[:len(T(.07))],rng.uniform(-.5,.5)),fr/30,.09)
        put(tone(1047,1.,4),1.66,.17);put(tone(1568,1.,4),1.75,.17);put(lib('sparkle_1'),1.8,.3)
    if n=='qongiroq':
        mel=[(0,784),(.12,988),(.24,1175),(.42,988),(.54,1319),(.72,1175)]
        for b0 in(.05,.79):
            for o,q in mel:
                if b0+o<1.4:put(tone(q,.45,9,(1,.12,.28,.05)),b0+o,.2)
        for o in(0,22/30):
            t=T(.43 if o+.43<1.4 else 1.4-o);put(N(np.tanh(3*np.sin(2*np.pi*165*t))+.5*f(noise(len(t)/SR),100,900)[:len(t)])*np.minimum(1,np.minimum(t*60,(t[-1]-t)*60)),o,.13)
        put(lib('click_1'),1.4,.6);put(tone(660,.25,12),1.47,.2);put(tone(990,.4,9),1.57,.2);put(lib('swoosh_transition_1'),1.55,.4)
    sp=off/SR+1.15;tt=np.arange(L)/SR;S*=np.interp(tt,[sp-.25,sp+.1,sp+1.6],[1,.3,0])[:,None]
    for x in(2.08,3.36,4.91,6.61):put(lib('pop_2'),x,.12)
    V=np.zeros((L,2));V[off:]=vo*np.minimum(1,np.arange(len(vo))/(.15*SR))[:,None]
    pk=np.abs(vo).max();V*=.8/pk;m=S*.75+V;m=np.tanh(m*1.05)*.93
    m.astype(np.float32).tofile(f'out/{n}.f32')
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'out/{n}_v.mp4','-f','f32le','-ar',str(SR),'-ac','2','-i',f'out/{n}.f32','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',f'out/{n}.mp4'],check=True)
    print(n,'speech rms',np.sqrt((vo**2).mean()),'peak',np.abs(m).max(),L/SR)
if __name__=='__main__':
    for a in sys.argv[1:]:n,l=a.split(':');mix(n,int(l))
