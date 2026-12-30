"""MakeHuman (CC0) асосидан 3D одам: src/body.json (нуқталар, скелет, оғирлик, мушак зоналари).
Манба: PyPI `anny` 0.6.2 ичидаги data/mpfb2 (LICENSE.md: CC0 1.0).
  python3 build_body.py <.../anny/data/mpfb2>"""
import sys, json, gzip, base64, os
import numpy as np
D=sys.argv[1]
V=[];F=[];g=None
for l in open(f'{D}/3dobjs/base.obj'):
    p=l.split()
    if not p: continue
    if p[0]=='v': V.append([float(x) for x in p[1:4]])
    elif p[0]=='g': g=p[1]
    elif p[0]=='f' and g in('body','helper-l-eye','helper-r-eye'): F.append([int(x.split('/')[0])-1 for x in p[1:]])
V=np.array(V); V0=V.copy()
def tgt(n,w):
    for l in gzip.open(f'{D}/targets/macrodetails/{n}.target.gz','rt'):
        p=l.split()
        if len(p)==4 and p[0].isdigit(): V[int(p[0])]+=w*np.array([float(x) for x in p[1:]])
tgt('universal-male-young-averagemuscle-averageweight',.65); tgt('universal-male-young-maxmuscle-averageweight',.35)
tgt('caucasian-male-young',.5); tgt('asian-male-young',.5)
V*=.1  # метр
rig=json.load(open(f'{D}/rigs/standard/rig.default.json')); W=json.load(open(f'{D}/rigs/standard/weights.default.json'))['weights']
# бўғим: rest ҳолатга энг яқин таяниш нуқталари силжиши
cubes={}
g=None
for l in open(f'{D}/3dobjs/base.obj'):
    p=l.split()
    if p and p[0]=='g': g=p[1]
    elif p and p[0]=='f' and g.startswith('joint'): cubes.setdefault(g,set()).update(int(x.split('/')[0])-1 for x in p[1:])
def pt(e):
    s=e.get('strategy')
    if s=='CUBE': return V[list(cubes[e['cube_name']])].mean(0)
    if s=='VERTEX': return V[e['vertex_index']]
    if s in('MEAN','XYZ'): return V[e.get('vertex_indices')].mean(0)
    raise Exception(e)
keep=['root','spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03','head']
for s in 'LR': keep+=[f'{n}.{s}' for n in('clavicle','shoulder01','upperarm01','upperarm02','lowerarm01','lowerarm02','wrist','pelvis','upperleg01','upperleg02','lowerleg01','lowerleg02','foot')]
def up(b):
    while b not in keep: b=rig[b]['parent']
    return b
order=[];
def add(b):
    if b in order: return
    q=rig[b]['parent']
    if q: add(q)
    order.append(b)
for b in keep: add(b)
assert set(order)==set(keep)
bones=[dict(n=b,p=order.index(rig[b]['parent']) if rig[b]['parent'] else -1,h=pt(rig[b]['head']).round(5).tolist(),t=pt(rig[b]['tail']).round(5).tolist()) for b in order]
WM=np.zeros((len(V),len(order)))
for b,l in W.items():
    if b in rig:
        for i,w in l: WM[i,order.index(up(b))]+=w
used=sorted({i for f in F for i in f}); mp={o:i for i,o in enumerate(used)}
P=V[used]; WM=WM[used]; WM/=np.maximum(WM.sum(1,keepdims=True),1e-9)
T=[]
for f in F:
    f=[mp[i] for i in f]; T.append(f[:3]); 
    if len(f)==4: T.append([f[0],f[2],f[3]])
T=np.array(T)
def nrm(P,T):
    n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); N=np.zeros_like(P)
    for k in range(3): np.add.at(N,T[:,k],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
N=nrm(P,T)
B={b['n']:np.array(b['h']) for b in bones}
floor=P[:,1].min()
ix=lambda *a:[order.index(x) for x in a]
arm=WM[:,ix(*[f'{n}.{s}' for s in 'LR' for n in('upperarm01','upperarm02','lowerarm01','lowerarm02','wrist')])].sum(1)
leg=WM[:,ix(*[f'{n}.{s}' for s in 'LR' for n in('upperleg02','lowerleg01','lowerleg02','foot')])].sum(1)
hip=B['upperleg01.L'][1]; waist=B['spine05'][1]+.065; knee=B['lowerleg01.L'][1]
hem=knee+.6*(hip-knee)*.62
# шорти
inS=(P[:,1]<waist)&(P[:,1]>hem)&(arm<.05)
st=inS[T].all(1)
S=T[st]
deep=(P[:,1]<waist-.035)&(P[:,1]>hem+.045)&(arm<.05); bodyT=T[~deep[T].all(1)]
# шорти усти ва четида терини бироз қолдирамиз
sv=np.unique(S); sm={o:i for i,o in enumerate(sv)}
low=np.clip((waist-P[sv,1])/(waist-hem),0,1)
SP=P[sv]+N[sv]*(.007+.012*low)[:,None]
ST=np.vectorize(sm.get)(S)
# Лаплас силлиқлаш (кийимга ўхшаши учун)
from collections import defaultdict
nb=defaultdict(set)
for t in ST:
    for a in range(3): nb[t[a]]|={t[(a+1)%3],t[(a+2)%3]}
e=defaultdict(int)
for t in ST:
    for a in range(3): e[tuple(sorted((t[a],t[(a+1)%3])))]+=1
edge={v for k,c in e.items() if c==1 for v in k}
for it in range(6):
    Q=SP.copy()
    for i in nb:
        if i not in edge: Q[i]=.5*SP[i]+.5*SP[list(nb[i])].mean(0)
    SP=Q
for i in edge:  # эт ва бел четини текислаш
    SP[i,1]=waist if SP[i,1]>(waist+hem)/2 else hem
def sm01(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
y=P[:,1]; x=np.abs(P[:,0]); back=sm01(-N[:,2],.05,.5); c7=B['neck01'][1]; l5=B['spine05'][1]
torso=(1-arm)*(1-leg)
# m1: умуртқа бўйлаб чуқур мушаклар, m2: орқа+думба+елка, m3: ён қорин
m1=torso*back*sm01(x,.075,.035)*sm01(y,l5-.02,l5+.05)*sm01(y,c7+.10,c7+.03)
glute=(1-arm)*back*sm01(y,hip-.12,hip-.05)*sm01(y,l5+.06,l5)
lat=torso*back*sm01(y,l5,l5+.06)*sm01(y,c7+.02,c7-.06)*sm01(x,.20,.13)
delt=WM[:,ix('shoulder01.L','upperarm01.L','shoulder01.R','upperarm01.R')].sum(1)*.8
m2=np.clip(np.maximum(np.maximum(lat,glute),delt),0,1)
side=sm01(np.abs(N[:,0]),.35,.8)
m3=torso*side*sm01(y,l5-.06,l5+.0)*sm01(y,B['spine02'][1]+.12,B['spine02'][1]-.0)
m3=np.where(P[:,0]>0,m3,-m3)
def pack(a,t): return base64.b64encode(np.asarray(a,t).tobytes()).decode()
def top4(M):
    i=np.argsort(-M,1)[:,:4]; w=np.take_along_axis(M,i,1); return i,w/w.sum(1,keepdims=True)
def mesh(P,T,M,ms):
    i,w=top4(M); return dict(p=pack(P,'<f4'),i=pack(T,'<u4'),bi=pack(i,'u1'),bw=pack(w,'<f4'),m=pack(np.stack(ms,1),'<f4'),n=len(P))
z=np.zeros(len(sv))
gl=glute[sv]
hand={}
for s_ in 'LR':
    f=lambda k:pt(rig[f'finger{k}-1.{s_}']['head'])
    w=B[f'wrist.{s_}']; d=(f(3)+f(4))/2-w; d/=np.linalg.norm(d); side_=f(5)-f(2); nn=np.cross(side_,d); nn/=np.linalg.norm(nn)
    if s_=='R': nn=-nn
    hand[s_]=dict(d=d.tolist(),n=nn.tolist())
print(hand)
ys=np.linspace(l5-.03,c7+.12,24); mid=[]
for yy in ys:
    q=(np.abs(P[:,1]-yy)<.02)&(x<.02)&(arm<.1); mid.append(float(P[q,2].min()))
print(np.round(mid,3))
json.dump(dict(hand=hand,midY=ys.tolist(),midZ=mid,floor=float(floor),bones=bones,body=mesh(P,bodyT,WM,[m1,m2,m3]),shorts=mesh(SP,ST,WM[sv],[z,gl,z])),open(os.path.join(os.path.dirname(__file__),'../src/body.json'),'w'))
print(len(P),len(bodyT),len(ST),'floor',floor,'top',P[:,1].max(),'waist',waist,hem)
for b in bones: print(b['n'],b['h'],end='; ')
