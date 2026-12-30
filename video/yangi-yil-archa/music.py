# original synth arrangement of "Jingle Bells" (J. Pierpont 1857, public domain); wraps so the loop is seamless
import numpy as np,wave
SR=44100;D=20.0;BARS=16;bt=D/(BARS*4);N=int(SR*D);L=np.zeros((N+SR*4,2))
rng=np.random.default_rng(1);hz=lambda m:440*2**((m-69)/12)
def put(t,s,g,pan=0):
    i=int(t*SR);L[i:i+len(s),0]+=s*g*(1-pan)**.5;L[i:i+len(s),1]+=s*g*(1+pan)**.5
def bell(m,d=1.6):
    t=np.arange(int(SR*d))/SR;f=hz(m);return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r,a,k in[(1,1,3.2),(2,.45,4.5),(3.01,.28,7),(4.2,.18,10),(6.8,.08,16)])*np.minimum(1,t/.002)
def pad(m,d):
    t=np.arange(int(SR*d))/SR;f=hz(m);e=np.minimum(1,t/.08)*np.minimum(1,(d-t)/.12);return sum(np.sin(2*np.pi*f*r*t+p)/r**1.6 for r in(1,2,3,4)for p in(0,))*e+np.sin(2*np.pi*f*1.004*t)*e*.6
def bass(m,d):
    t=np.arange(int(SR*d))/SR;return (np.sin(2*np.pi*hz(m)*t)+.35*np.sin(4*np.pi*hz(m)*t))*np.exp(-t*4)*np.minimum(1,t/.004)
def sleigh():
    t=np.arange(int(SR*.16))/SR;return sum(np.sin(2*np.pi*f*t+rng.uniform(0,6)) for f in(5200,6350,7480,8800,9900))*np.exp(-t*32)*.25+rng.normal(size=len(t))*np.exp(-t*50)*.15
E,F,G,C,Dn,A=76,77,79,72,74,81
mel=[(E,1),(E,1),(E,2),(E,1),(E,1),(E,2),(E,1),(G,1),(C,1.5),(Dn,.5),(E,4),(F,1),(F,1),(F,1.5),(F,.5),(F,1),(E,1),(E,1),(E,.5),(E,.5),(E,1),(Dn,1),(Dn,1),(E,1),(Dn,2),(G,2)]
mel+=mel[:11]+[(F,1),(F,1),(F,1.5),(F,.5),(F,1),(E,1),(E,1),(E,.5),(E,.5),(G,1),(G,1),(F,1),(Dn,1),(C,4)]
if __name__=='__main__':
    m2=[];t=0
    for m,d in mel: put(t*bt,bell(m),.30,.1);put(t*bt,bell(m+12,.9),.07,-.3);t+=d
    print('beats',t,'of',BARS*4)
    ch=['C','C','C','C','F','C','D','G','C','C','C','C','F','C','G','C'];T={'C':(60,64,67,48),'F':(60,65,69,53),'D':(62,66,69,50),'G':(59,62,67,43)}
    for b,c in enumerate(ch):
        for m in T[c][:3]: put(b*4*bt,pad(m,4*bt+.1),.028,.2*(m%3-1))
        put(b*4*bt,bass(T[c][3],.6),.3);put((b*4+2)*bt,bass(T[c][3]-5 if c!='G' else 50,.6),.24)
        for q in range(8): put((b*4+q*.5)*bt,sleigh(),.2 if q%2==0 else .12,.35)
        for q in(1,3):
            for m in T[c][:3]: put((b*4+q)*bt,bell(m+12,.4),.035,-.35)
    L[:SR*4]+=L[N:N+SR*4];x=L[:N]
    y=x.copy()
    for dl,g in((.11,.22),(.19,.16),(.31,.11),(.47,.07)): y+=np.roll(x,int(dl*SR),0)[:,::-1]*g
    y=np.tanh(y/np.abs(y).max()*1.5)*.8
    w=wave.open('music.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype('<i2').tobytes())
