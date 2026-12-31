"""Avatar poses for the narrated scoliosis film. Times are narration times (voice-charon.wav).
python3 acts.py words.json voice.wav outdir -> outdir/j0..j3.json for avatar3d.py"""
import json,math,os,sys,wave
import numpy as np
RT=json.load(open(os.environ['RETIME'])) if os.environ.get('RETIME') else None
g=lambda T:float(np.interp(T,RT['new'],RT['old'])) if RT else T   # narration time -> time in KEYS/WALKS
inv=lambda T:float(np.interp(T,RT['old'],RT['new'])) if RT else T
c01=lambda v:max(0.,min(1.,v));sm=lambda v:c01(v)**2*(3-2*c01(v))
A0=dict(on=0,fwd=0,out=9,tw=0,el=12,eo=0,wx=0,wy=0,wz=0,h='fist')
A=lambda **k:{**A0,'on':1,**k}
B0=dict(yaw=0,lean=0,tilt=0,hp=0,hr=0,hy=0,ep=0,ey=0,bw=0,armL=A0,armR=A0)
Q=lambda **k:{**B0,**k}
PT=lambda o=100,**k:A(out=o,el=8,h='point',**k);TALK=A(out=24,el=62,fwd=14,eo=22,h='open');FLEX=A(out=78,el=0,eo=112)
FINGER=A(out=42,el=20,eo=100,h='point');HIP=A(out=52,el=25,eo=-88)
LX,RX,START,END=165,915,5.6,(RT['len']-.01 if RT else 36.99)
WALKS=[(5.65,7.05,-150,LX),(12.75,14.25,LX,RX)]
# armL is the picture's right. Left stand: points with armL; right stand: points with armR.
KEYS=[(0,Q()),(7.2,Q(yaw=8,armR=TALK,bw=.6,hp=3)),(8.2,Q(yaw=20,armL=PT(104),hy=18,bw=.4)),(9.7,Q(yaw=14,armL=PT(80),hy=14,tilt=7,hr=6)),(10.8,Q(yaw=10,armL=TALK,armR=TALK,hr=-4)),(11.7,Q(yaw=22,armL=PT(92),hy=18)),(12.6,Q()),
 (14.3,Q(yaw=-8,armR=FINGER,bw=.9)),(15.7,Q(armL=FLEX,armR=FLEX,bw=.7,hp=-4)),(17.2,Q(yaw=-20,armR=PT(108),hy=-16,hp=-3)),(19.2,Q(yaw=-6,armL=TALK,armR=TALK,hr=3)),(21.0,Q(yaw=-20,armR=PT(96),hy=-18,bw=.5)),(22.6,Q(yaw=-12,armR=TALK,hy=-8)),(24.3,Q(yaw=-4,armL=TALK,armR=TALK,hp=4)),
 (25.5,Q(yaw=-10,armR=A(out=50,el=10,eo=36,h='open',wy=30),hp=8,hy=-14,ep=6)),(26.8,Q(armR=FINGER,bw=1)),(28.1,Q(armL=HIP,armR=HIP,bw=.3,hr=3)),
 (30.2,Q(armR=A(out=60,el=20,eo=70,h='open'),bw=.8)),(31.3,Q(yaw=-8,armL=TALK,armR=TALK,hr=-3)),(33.7,Q(armR=A(out=88,el=0,eo=68,h='open'),bw=.8)),(36.0,Q(armR=A(out=20,el=70,fwd=25,eo=10,h='open'),hp=6))]
def lerp(a,b,k):
    if isinstance(a,dict): return {q:lerp(a[q],b[q],k) for q in a}
    if isinstance(a,str): return a if k<.5 else b
    return a+(b-a)*k
def pos(T):
    T=g(T)
    x=-400
    for a,b,u,v in WALKS:
        if T>=a: x=u+(v-u)*c01((T-a)/(b-a))
    return x
def mouths(words,wav):
    W_=wave.open(wav);sr=W_.getframerate();x=np.frombuffer(W_.readframes(W_.getnframes()),'<i2').astype(float)/32768
    if W_.getnchannels()>1: x=x[::W_.getnchannels()]
    V=dict(a=(1,1),o=(.75,.72),e=(.6,1.05),i=(.38,1.1),u=(.42,.62));P=[]
    for q in json.load(open(words)):
        vs=[c for c in q['latin'].lower() if c in V]
        for i,c in enumerate(vs): P.append((q['start']+(i+.5)/len(vs)*(q['end']-q['start']),*V[c]))
    P=np.array(P);top=np.percentile(np.abs(x),97)
    def f(T):
        s=x[max(0,int((T-.03)*sr)):int((T+.03)*sr)]
        if len(s)<10: return 0.,1.
        e=min(1,math.sqrt((s**2).mean())/top*1.7);w=np.exp(-((P[:,0]-T)/.055)**2/2);k=w.sum()
        if k<.03 or e<.08: return 0.,1.
        return float(min(1,1.25*(w*P[:,1]).sum()/k*e*min(1,k*1.3))),float((w*P[:,2]).sum()/k)
    return f
def state(T,mouth):
    m,mw=mouth(T);T=g(T)
    i=max(j for j,(t,_) in enumerate(KEYS) if t<=T);p=json.loads(json.dumps(lerp(KEYS[max(0,i-1)][1],KEYS[i][1],sm((T-KEYS[i][0])/.38))));w=ph=0
    for a,b,u,v in WALKS:
        if a-.25<T<b+.25: k=sm((T-a+.25)/.3)*sm((b+.2-T)/.35);w=sm((T-a+.05)/.15)*sm((b+.05-T)/.25);ph=(T-a)/(b-a)*abs(v-u)/146*math.pi;p['yaw']=p['yaw']*(1-k)+72*k
    b=(T+1.1)%3.4
    if 33.9<T<36: p['armR']['eo']+=20*math.sin((T-33.9)*9)*sm((T-33.9)/.3)
    if 30.5<T<31.3: p['armR']['eo']+=16*math.sin((T-30.5)*11)
    if 15.95<T<17.1:
        for s in('armL','armR'): p[s]['eo']+=9*math.sin((T-15.95)*11)
    p['hy']+=3*math.sin(T*1.3);p['hp']+=2.5*math.sin(T*2.1+1)-3*m;p['hr']+=1.5*math.sin(T*.9)
    p.update(walk=w,ph=ph,br=.004*math.sin(T*2.4),m=m,mw=mw,bl=max(0,1-abs(b-.08)/.09) if b<.17 else 0);return p
if __name__=='__main__':
    W,V,O=sys.argv[1:4];f=mouths(W,V);J=[[f'{n:04d}',state(n/30,f)] for n in range(round(START*30),int(END*30)) if n%2==0 or any(a-.3<g(n/30)<b+.3 for a,b,*_ in WALKS)];os.makedirs(O,exist_ok=True)
    for i in range(4): json.dump(J[i::4],open(f'{O}/j{i}.json','w'))
    json.dump([j for j in J if int(j[0]) in(195,260,300,350,400,440,490,540,620,680,770,820,870,925,1025)],open(f'{O}/test.json','w'));print(len(J))
