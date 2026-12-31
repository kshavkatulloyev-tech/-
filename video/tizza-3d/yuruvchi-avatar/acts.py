import math,json
c01=lambda v:max(0.,min(1.,v));sm=lambda v:c01(v)**2*(3-2*c01(v))
A0=dict(on=0,fwd=0,out=9,tw=0,el=12,eo=0,wx=0,wy=0,wz=0,h='fist')
A=lambda **k:{**A0,'on':1,**k}
B0=dict(yaw=0,lean=0,tilt=0,hp=0,hr=0,hy=0,ep=0,ey=0,bw=0,armL=A0,armR=A0)
Q=lambda **k:{**B0,**k}
UPL=lambda o=118,**k:A(out=o,el=8,h='point',**k);TALK=A(out=24,el=62,fwd=14,eo=22,h='open')
WALKS=[(13.95,15.35,-160,215),(22.9,25.0,215,862),(40.35,42.45,1240,540)]
# (film time, pose): armL is the picture's right
KEYS=[(0,Q()),(6.0,Q(yaw=18,armL=A(out=62,el=30,eo=20,h='open'),hy=12,bw=.6)),(7.0,Q(yaw=12)),(7.5,Q(yaw=20,armL=UPL(112),hy=18,hp=-4,bw=.6)),(9.6,Q(yaw=12,armL=TALK)),(10.7,Q(yaw=20,armL=UPL(84),hy=18)),(12.2,Q(yaw=6,armL=TALK,armR=TALK,hr=3)),(13.4,Q(yaw=12)),
 (15.3,Q(yaw=22,armL=UPL(112),hy=18,hp=-3,bw=.3)),(17.6,Q(yaw=8,armR=A(out=30,el=70,fwd=20,eo=20,h='open'),hr=-3)),(18.7,Q(yaw=6,armL=A(out=42,el=20,eo=100,h='point'),bw=.9)),(20.5,Q(yaw=16,armR=A(fwd=52,out=-6,el=108,eo=30),hp=5,hr=5,ep=-8,ey=-10,bw=.3)),(22.6,Q()),
 (25.0,Q(yaw=-22,armR=UPL(100),hy=-18,bw=.4)),(27.3,Q(yaw=-10,armL=TALK,armR=TALK,hr=-4,bw=-.5)),(29.2,Q(yaw=-18,armR=UPL(112),hy=-15)),(31.0,Q(yaw=-14,armL=TALK,hy=-6)),(32.0,Q(yaw=-20,armR=UPL(92),hy=-15)),(33.6,Q(yaw=-6,armR=TALK)),(34.6,Q(yaw=-20,armR=UPL(108),hy=-16)),(36.9,Q(yaw=-16,armR=UPL(84),hy=-14)),
 (38.1,Q(armL=A(out=42,el=20,eo=105,h='point'),bw=1,hp=2)),(39.9,Q()),
 (42.3,Q(armR=A(out=88,el=0,eo=68,h='open'),bw=.7)),(44.9,Q(armR=A(out=20,el=70,fwd=25,eo=10,h='open'),hp=6))]
def lerp(a,b,k):
    if isinstance(a,dict): return {q:lerp(a[q],b[q],k) for q in a}
    if isinstance(a,str): return a if k<.5 else b
    return a+(b-a)*k
def pos(T):
    x=215
    for a,b,u,v in WALKS:
        if T>=a: k=c01((T-a)/(b-a));x=u+(v-u)*(k+ (0 if True else 0))
        elif T<a and a==WALKS[0][0] and T<a: return 215
    return x
def state(T,mouth):
    i=max(j for j,(t,_) in enumerate(KEYS) if t<=T);p=lerp(KEYS[max(0,i-1)][1],KEYS[i][1],sm((T-KEYS[i][0])/.38));p=json.loads(json.dumps(p))
    w=0;ph=0;yw=0
    for a,b,u,v in WALKS:
        if a-.25<T<b+.25: k=sm((T-a+.25)/.3)*sm((b+.2-T)/.35);w=sm((T-a+.05)/.15)*sm((b+.05-T)/.25);ph=(T-a)/(b-a)*abs(v-u)/146*math.pi;yw=(72 if v>u else -72);p['yaw']=p['yaw']*(1-k)+yw*k
    m,mw=mouth(T);b=(T+1.1)%3.4
    if 42.5<T<44.9: p['armR']['eo']+=20*math.sin((T-42.5)*9)
    p['hy']+=3*math.sin(T*1.3)+(9*math.sin((T-18.9)*7)*sm((T-18.8)/.2)*sm((20.2-T)/.3));p['hp']+=2.5*math.sin(T*2.1+1)-3*m;p['hr']+=1.5*math.sin(T*.9)
    p.update(walk=w,ph=ph,br=.004*math.sin(T*2.4),m=m,mw=mw,bl=max(0,1-abs(b-.08)/.09) if b<.17 else 0)
    return p
def frames():
    o=[]
    for n in range(int(5.6*30),int(45.5*30)):
        T=n/30
        if n%2==0 or any(a-.3<T<b+.3 for a,b,*_ in WALKS): o.append(n)
    return o
if __name__=='__main__':
    import os;os.environ['VAR']='B'
    from film3 import mouth
    J=[[f'{n:04d}',state(n/30,mouth)] for n in frames()];print(len(J))
    for i in range(4): json.dump(J[i::4],open(f'avj{i}.json','w'))
