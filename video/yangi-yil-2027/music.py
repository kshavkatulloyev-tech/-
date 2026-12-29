"""Synthesises the soundtrack: "Jingle Bells" (J. Pierpont, 1857, public domain). 120 bpm, 50 s."""
import numpy as np, wave, sys
SR=48000; DUR=50.0; N=int(SR*DUR); B=.5
rng=np.random.default_rng(5); L=np.zeros(N); R=np.zeros(N)
hz=lambda m:440*2**((m-69)/12)
def add(t,s,g,pan=.5):
    i=int(t*SR); j=min(N,i+len(s))
    if i>=N: return
    L[i:j]+=s[:j-i]*g*np.sqrt(1-pan)*1.41; R[i:j]+=s[:j-i]*g*np.sqrt(pan)*1.41
def T(d): return np.arange(int(d*SR))/SR
def bell(m,d=1.6):
    t=T(d); f=hz(m)
    return (np.sin(2*np.pi*f*t+1.4*np.exp(-t/.12)*np.sin(2*np.pi*3.5*f*t))*np.exp(-t/.45)+.25*np.sin(2*np.pi*4*f*t)*np.exp(-t/.09))*np.minimum(1,t/.002)
def pluck(m,d=.4):
    t=T(d); f=hz(m); return sum(np.sin(2*np.pi*f*h*t)/h**1.3*np.exp(-t*(6+3*h)) for h in range(1,7))*np.minimum(1,t/.003)
def pad(ms,d):
    t=T(d+.3); s=0
    for m in ms:
        for dt in(-.07,.07): 
            f=hz(m+dt); s=s+sum(np.sin(2*np.pi*f*h*t+h+dt*9)/h**1.8 for h in(1,2,3,4))
    return s*np.minimum(1,t/.15)*np.minimum(1,(d+.3-t)/.3)
def sleigh(d=.16):
    t=T(d); x=rng.standard_normal(len(t)); X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=(f>5500)*(f<13000); x=np.fft.irfft(X,len(t))
    for q in(6200,7350,8900): x+=.35*np.sin(2*np.pi*q*t+q)
    return x*np.exp(-t/.05)*np.minimum(1,t/.004)
def kick():
    t=T(.28); return np.sin(2*np.pi*(48*t+9*(1-np.exp(-t/.03))*.35))*np.exp(-t/.09)
def clap():
    t=T(.18); x=rng.standard_normal(len(t)); x=x-np.roll(x,3); return x*np.exp(-t/.045)
C,F_,G,D7,A=[48,60,64,67],[41,60,65,69],[43,59,62,67],[50,60,62,66],[45,60,64,69]
E,D,Cn,Gn,Fn=76,74,72,79,77
P1=[(E,1),(E,1),(E,2),(E,1),(E,1),(E,2),(E,1),(Gn,1),(Cn,1.5),(D,.5),(E,4),(Fn,1),(Fn,1),(Fn,1.5),(Fn,.5),(Fn,1),(E,1),(E,1),(E,.5),(E,.5)]
mel=P1+[(E,1),(D,1),(D,1),(E,1),(D,2),(Gn,2)]+P1+[(Gn,1),(Gn,1),(Fn,1),(D,1),(Cn,4)]
ch=[C,C,C,C,F_,C,D7,G]+[C,C,C,C,F_,C,G,C]
def bar(t,c,k,full=True):
    add(t,pad([m+k for m in c[1:]],2),.016)
    for b in(0,2): add(t+b*B,pluck(c[0]-0+k,.7),.17)
    for b in(1,3):
        for j,m in enumerate(c[1:]): add(t+b*B,pluck(m+k,.25),.05,.25+.25*j)
    if full:
        for b in(0,2): add(t+b*B,kick(),.30)
        for b in(1,3): add(t+b*B,clap(),.035)
    for e in range(8): add(t+e*B/2,sleigh(),.10 if e%2==0 else .055,.62)
def melody(t,ns,k,g=.13):
    for m,d in ns:
        add(t,bell(m+k),g,.45); add(t,bell(m+12+k,.9),g*.35,.65); add(t,pluck(m-12+k,.45),g*.5,.35); t+=d*B
# intro 0-4
bar(0,C,0,False); bar(2,G,0,False)
for i,m in enumerate([72,76,79,84,79,76,79,84,71,74,79,83,86,83,79,74]): add(i*B/2,bell(m),.08,.3+.4*(i%2))
t=4
for c in ch: bar(t,c,0); t+=2
melody(4,mel,0)
# 36-44: last phrase a tone up
for c in [F_,C,G,C]: bar(t,c,2); t+=2
melody(36,P1[11:]+[(Gn,1),(Gn,1),(Fn,1),(D,1),(Cn,4)],2,.15)
# outro 44-50
add(44,kick(),.35); add(44,pad([m+2 for m in(48,60,64,67,72)],4.2),.016)
for i,m in enumerate([72,76,79,84,88,91,96]): add(44+i*.25,bell(m+2,3),.085,.2+.1*i)
for i in range(12): add(44+i*.25,sleigh(),.08*(1-i/13),.6)
for m in(60,72,76,79,84): add(46.5,bell(m+2,3.4),.07)
# reverb
n=int(1.4*SR); ir=np.exp(-np.arange(n)/SR/.32); M=1<<int(np.ceil(np.log2(N+n)))
def rev(x):
    h=rng.standard_normal(n)*ir; h/=np.sqrt((h**2).sum()); return np.fft.irfft(np.fft.rfft(x,M)*np.fft.rfft(h,M),M)[:N]
L,R=L+.16*rev(L),R+.16*rev(R)
o=np.stack([L,R],1); o=np.tanh(o/np.percentile(np.abs(o),99.9)*.9)*.8
fade=np.minimum(1,(DUR-np.arange(N)/SR)/1.2); o*=fade[:,None]
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o*32767).astype('<i2').tobytes())
