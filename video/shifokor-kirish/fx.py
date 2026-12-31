import cv2,numpy as np,subprocess,sys,os
from scipy.spatial import cKDTree
cv2.setNumThreads(1)
W,H,FPS=1080,1920,30
SRC='/root/.claude/uploads/b9678fcb-cdfa-571c-95b2-706e4c7cca17/bec4f675-IMG_3810.MOV'
F0=cv2.imread('work/f0000.jpg').astype(np.float32);PL=cv2.imread('plate.png').astype(np.float32)
A=cv2.imread('matte.png',0).astype(np.float32)/255
A=np.clip((A-.12)/.86,0,1)
P=np.dstack([F0*A[...,None],A])            # premultiplied person
XX,YY=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
ln=np.interp(np.arange(W),[0,270,335,860,980,1080],[1735,1742,1732,1766,1778,1790]).astype(np.float32)
ABOVE=np.clip((ln[None]-YY)/2+.5,0,1)[...,None]   # person only visible above laptop edge
NL=len([f for f in os.listdir('work') if f.startswith('f0')])
live=lambda i:cv2.imread(f'work/f{min(max(i,0),NL-1):04d}.jpg').astype(np.float32)
cl=lambda x,a=0.,b=1.:max(a,min(b,x))
def ss(a,b,x):x=cl((x-a)/(b-a));return x*x*(3-2*x)
def back(x,s=1.4):x=cl(x)-1;return 1+(s+1)*x**3+s*x*x
def over(bg,l,m=None):
    if m is not None:l=l*m
    return bg*(1-l[...,3:])+l[...,:3]
def warp(l,M,bv=0):return cv2.warpAffine(l,np.float32(M),(W,H),flags=cv2.INTER_LINEAR,borderValue=(0,0,0,0))
def aff(cx,cy,sx,sy,rot,dx,dy):
    c,s=np.cos(rot),np.sin(rot);R=np.array([[c*sx,-s*sy],[s*sx,c*sy]]);t=np.array([cx+dx,cy+dy])-R@np.array([cx,cy])
    return np.column_stack([R,t])
def glow(m,s):   # soft glow on a small copy
    k=cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_AREA);return cv2.resize(cv2.GaussianBlur(k,(0,0),s/4),(W,H))
def shake(im,x,y,z=1.):return cv2.warpAffine(im,np.float32(aff(W/2,H/2,z,z,0,x,y)),(W,H),borderMode=cv2.BORDER_REFLECT)
def fbm(h,w,seed,o=6,base=4):
    r=np.random.default_rng(seed);out=np.zeros((h,w),np.float32);a=1;t=0
    for k in range(o):
        n=base*2**k;g=r.random((max(2,int(n*h/w))+1,n+1)).astype(np.float32);out+=a*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC);t+=a;a*=.52
    out/=t;return (out-out.min())/(out.max()-out.min())

# ---------- 1. pieces ----------
def pieces():
    N=62;r=np.random.default_rng(5)
    ys,xs=np.where(A>.3);bx=(xs.min(),xs.max(),ys.min(),ys.max())
    pts=[];                                   # poisson-ish seeds, smaller over the face
    while len(pts)<70:
        k=r.integers(len(xs));p=np.array([xs[k],ys[k]],float);d=165 if p[1]<790 else 112
        if all(np.hypot(*(p-q))>d for q in pts) or r.random()<.0002:pts.append(p)
    pts=np.array(pts);jit=np.dstack([XX,YY]).reshape(-1,2)
    lab=cKDTree(pts).query(jit)[1].reshape(H,W)
    e=((lab!=np.roll(lab,1,0))|(lab!=np.roll(lab,1,1))).astype(np.float32)
    seam=cv2.dilate(e,np.ones((3,3)))*A;SG=glow(seam,14)*2.2+seam
    S=[]
    for i,c in enumerate(pts):
        m=((lab==i)).astype(np.float32);yy,xx=np.where(m*A>.02)
        if len(xx)<50:continue
        x0,x1,y0,y1=xx.min(),xx.max()+1,yy.min(),yy.max()+1
        t=P[y0:y1,x0:x1]*m[y0:y1,x0:x1,None];ed=seam[y0:y1,x0:x1,None]*m[y0:y1,x0:x1,None]
        ang=r.uniform(0,6.283);dist=r.uniform(900,1700)
        order=1-(c[1]-bx[2])/(bx[3]-bx[2])
        S.append(dict(t=t,e=ed,x0=x0,y0=y0,c=c,dx=np.cos(ang)*dist,dy=np.sin(ang)*dist*1.1,rot=r.uniform(-4,4),spin=r.uniform(3,8),a=4+order*20+r.uniform(0,7),d=r.uniform(15,21),z=r.uniform(.4,1.6) if c[1]>790 else r.uniform(.05,.25)))
    S.sort(key=lambda s:s['z'])
    def draw(bg,f):
        out=bg.copy()
        for s in S:
            u=cl((f-s['a'])/s['d'])
            if f<s['a']-6:continue
            k=1-(1-u)**3;q=1-k
            cx,cy=s['c'];sc=1+q*s['z']*1.1;fx=np.cos(s['spin']*q);sx=sc*(abs(fx)*.9+.1)
            M=aff(cx,cy,sx,sc,s['rot']*q,s['dx']*q,s['dy']*q)
            M=np.array(M);M[:,2]+=M[:,:2]@np.array([s['x0'],s['y0']])
            h,w=s['t'].shape[:2];co=(M[:,:2]@np.array([[0,w,0,w],[0,0,h,h]]))+M[:,2:]
            X0,Y0=np.floor(co.min(1)).astype(int)-1;X1,Y1=np.ceil(co.max(1)).astype(int)+2
            X0,Y0,X1,Y1=max(0,X0),max(0,Y0),min(W,X1),min(H,Y1)
            if X1-X0<2 or Y1-Y0<2:continue
            M[:,2]-=[X0,Y0]
            lit=.75+.45*abs(fx) if u<1 else 1
            tt=np.dstack([s['t'][...,:3]*(1-.55*s['e']*min(1,q*6))+np.float32([255,225,150])*s['e']*.55*min(1,q*6),s['t'][...,3]])
            if u<1:
                gl=min(1,q*5)*.88;Lm=tt[...,:3].mean(-1,keepdims=True);tt[...,:3]=tt[...,:3]*(1-gl)+gl*(Lm*np.float32([1.35,1.02,.62])+22*tt[...,3:])
                tt[...,:3]*=1+(lit-1)*min(1,q*4);tt=tt*(1-.25*gl)
            g=cv2.warpAffine(tt.astype(np.float32),M.astype(np.float32),(X1-X0,Y1-Y0),borderValue=(0,0,0,0))
            if u>=1 or q<.02:g=g*ABOVE[Y0:Y1,X0:X1]
            out[Y0:Y1,X0:X1]=over(out[Y0:Y1,X0:X1],g)
        return out
    LV=46+4      # live start
    for f in range(LV+NL):
        dim=1-.6*ss(0,8,f)*(1-ss(50,60,f))
        if f<LV:
            b=PL*dim
            fr=draw(b,f) if f>44 else (draw(b,f)+draw(b,f+.33)+draw(b,f+.66))/3
        else:
            fr=live(f-LV)
            if dim<1:fr=over(fr*dim,np.dstack([fr*A[...,None],A]))
        g=ss(40,50,f)*(1-ss(51,62,f))
        if g>0:fr=fr+SG[...,None]*np.float32([255,215,120])*g*.6
        if f>=50:                                   # shock ring
            q=(f-50)/12
            if q<1:
                d=np.hypot(XX-540,YY-950);ring=np.exp(-((d-q*1300)/60)**2)*(1-q)
                fr=fr*(1+.6*ring[...,None])+ring[...,None]*np.float32([120,95,50])+60*(1-q)**4
        yield fr
pieces.lv=50

# ---------- 2. curtain ----------
def curtain():
    LV=34;fold=lambda u:.5+.28*np.sin(u*6.283/62)+.14*np.sin(u*6.283/31+1.3)+.1*np.sin(u*6.283/143+.4)
    nz=fbm(H,W,3,7,24)
    def side(xf,o,f):           # xf: distance from outer edge
        yy=YY/H;lag=.10*np.sin(yy*2.4)*np.sin(o*3.1416);open_=np.clip(o-lag*1.2,0,1.2)
        wob=9*np.sin(yy*7+f*.28)*np.sin(min(1,o*1.5)*3.1416)
        edge=545*(1-open_)+wob-ss(.9,1,o)*140
        u=xf/np.maximum(edge,1)*545
        s=np.clip(fold(u+10*np.sin(yy*3+u*.01)),0,1)
        s=s**1.5*(.82+.36*nz)*(1.06-.38*yy)
        col=np.stack([22+26*s,10+22*s,36+205*s],-1)
        hem=np.exp(-((edge-xf-16)/11)**2)[...,None];col=col*(1-hem)+hem*np.float32([60,175,235])*(.45+.75*s[...,None])*(.8+.2*np.sin(YY*1.1))[...,None]
        a=np.clip((edge-xf)/1.5+.5,0,1);sh=np.clip(1-(xf-edge)/90,0,1)*(xf>edge)
        return col,a[...,None],sh[...,None]
    def val(up):                # scalloped valance
        y=YY+up;b=190+70*np.abs(np.sin(XX/W*3.1416*3));s=np.clip(fold(XX*1.4+y*.12),0,1)**1.4*(.8+.35*nz)*(.7+.5*np.clip(y/250,0,1))
        col=np.stack([18+22*s,8+16*s,30+165*s],-1);h=((y>b-24)&(y<=b))[...,None]
        col=np.where(h,np.float32([55,165,225])*(.5+.6*s[...,None])*(.75+.25*np.sin(XX*.9))[...,None],col)
        return col,np.clip((b-y)/1.5+.5,0,1)[...,None],(np.clip(1-(y-b)/60,0,1)*(y>b))[...,None]
    for f in range(LV+NL):
        i=f-LV;o=ss(20,60,f)
        fr=live(i);sp=1-ss(62,85,f)
        if sp>0:
            d=np.sqrt(((XX-540)/560)**2+((YY-820)/900)**2);m=1/(1+np.exp((d-.95)*9))
            fr=fr*(1-sp*.82*(1-m[...,None]))*(1+.10*sp*m[...,None])
        if o<1:
            c1,a1,s1=side(XX,o,f);c2,a2,s2=side(W-1-XX,o,f)
            fr=fr*(1-.55*s1)*(1-.55*s2);fr=fr*(1-a1)+c1*a1;fr=fr*(1-a2)+c2*a2
            # two spotlights sweeping and meeting
            k=ss(0,18,f);w=1-ss(24,44,f)
            L=sum(np.exp(-(((XX-cx)/300)**2+((YY-cy)/330)**2)**2) for cx,cy in((120+420*k,1500-640*k),(960-420*k,420+440*k)))
            lit=.42+.95*np.clip(L,0,1.25);lit=lit*w+(1-w);cm=np.maximum(a1,a2);fr=fr*(1-cm+cm*lit[...,None])
        up=ss(50,72,f)*330
        if up<330:
            c,a,s=val(up);fr=fr*(1-.5*s);fr=fr*(1-a)+c*a*(.55+.45*o)
        yield fr
curtain.lv=34

# ---------- 3. lightning ----------
def bolt(p,q,r,rough=.2,w=5,br=4):
    m=np.zeros((H,W),np.float32)
    def path(p,q,n=7):
        L=[np.array(p,float),np.array(q,float)];am=np.hypot(*(L[1]-L[0]))*rough
        for _ in range(n):
            K=[]
            for a,b in zip(L[:-1],L[1:]):
                d=b-a;nn=np.array([-d[1],d[0]])/(np.hypot(*d)+1e-6);K+=[a,(a+b)/2+nn*r.normal(0,1)*am*.5]
            L=K+[L[-1]];am*=.5
        return np.array(L)
    def dr(L,w):cv2.polylines(m,[np.int32(L*8)],False,1.,max(1,int(w)),cv2.LINE_AA,3)
    M=path(p,q);dr(M,w)
    for _ in range(br):
        s=M[r.integers(len(M)//8,len(M)*3//4)];d=np.array([r.choice([-1,1])*r.uniform(120,420),r.uniform(150,480)]);dr(path(s,s+d,6),max(1,w*.45))
    return m
def addb(fr,m,k=1.):
    c=np.float32([255,235,225]);h=np.float32([255,150,95])
    return fr+k*(m[...,None]*c*1.3+glow(m,10)[...,None]*h*2.2+glow(m,46)[...,None]*h*2.4)
def lightning():
    r=np.random.default_rng(11);LV=44
    tint=np.float32([1.35,.95,.7]);mist=fbm(H,W,8)
    er=np.clip(A-cv2.GaussianBlur(cv2.erode(A,np.ones((9,9))),(0,0),6),0,1)[...,None]*np.clip((1690-YY)/60,0,1)[...,None]
    hits={9:1.,10:.55,12:.8,13:.4,27:1.2,28:1.1,29:.8,30:.55,32:.7,33:.35}
    for f in range(LV+NL):
        amb=.17+.83*(ss(44,58,f)*(1 if f>54 or f%3 else .72))
        if f in(38,39,42):amb=.5
        fl=hits.get(f,0);there=f>=28;i=f-LV
        base=live(i) if f>=LV else (F0 if there else PL)
        t=1+(tint-1)*(1-ss(44,58,f))
        lum=base.mean(-1,keepdims=True);desat=.55*(1-ss(44,58,f));base=base*(1-desat)+lum*desat
        fr=base*amb*t
        if there and f<52:fr=fr+er*np.float32([255,190,130])*(1-ss(40,52,f))*.8
        if fl:fr=fr+base*t*fl*.85
        if f in(9,10,12):fr=addb(fr,bolt((250+f*10,-20),(130,760),r,.22,5,5),fl)
        if 26<=f<=30 or f in(32,):
            fr=addb(fr,bolt((620,-20),(540,1735 if f<28 else 340),r,.17,11 if f==27 else 7,7),1.1)
        if f==27:fr=fr*.35+225
        if f==28:fr=fr+90
        if 29<=f<50 and f%2:                    # arcs crawling on the body
            ys,xs=np.where(er[...,0]>.5);k=0
            m=np.zeros((H,W),np.float32)
            for _ in range(4 if f<42 else 2):
                j=r.integers(len(xs));a=(xs[j],ys[j]);s=1 if a[0]>540 else -1
                m=np.maximum(m,bolt(a,(a[0]+s*r.uniform(20,170),a[1]+r.uniform(-260,160)),r,.3,3,1))
            fr=addb(fr,m*np.minimum(1,ABOVE[...,0]+.2),.8)
        if 28<=f<62:                            # smoke at the desk
            q=(f-28)/34;a=cv2.warpAffine(mist,np.float32([[1,0,0],[0,1,-f*7]]),(W,H),borderMode=cv2.BORDER_REFLECT);a=np.clip(a-.35,0,1)*np.exp(-((YY-1700+q*260)/(230+q*200))**2)*(1-q)*1.5
            a=np.clip(a,0,.8)[...,None];fr=fr*(1-a)+a*np.float32([215,200,190])*max(amb,.3)
        if 26<=f<36:k=(36-f)/10*26;fr=shake(fr,r.normal(0,1)*k,r.normal(0,1)*k,1.05)
        yield fr
lightning.lv=44

# ---------- 4. ambulance ----------
def ambulance():
    LV=52;V=cv2.imread('amb_rgba.png',-1).astype(np.float32);V[...,3]/=255;V[...,:3]*=V[...,3:]
    h,w=V.shape[:2];sc=1.12;wh=[(405,667),(1512,667)]
    lamps=[(112,60),(1093,60),(1235,42)]
    vx=lambda f:-2300+ (2300-440)*(1-(1-cl(f/27))**2.2) if f<50 else -440+1.1*(f-50)**2.55
    rise=lambda f:back((f-31)/15)
    R=88;rr=np.hypot(*np.meshgrid(np.arange(-R,R),np.arange(-R,R)));wm=np.clip(R-1-rr,0,1)[...,None]
    def van(f):
        x=vx(f);v=V.copy();an=np.degrees(x/(118*sc))
        for a,b in wh:
            t=v[b-R:b+R,a-R:a+R];q=cv2.warpAffine(t,cv2.getRotationMatrix2D((R,R),-an,1),(2*R,2*R));v[b-R:b+R,a-R:a+R]=t*(1-wm)+q*wm
        nod=.016*np.sin(cl((f-20)/14)*6.283)*(1-cl((f-20)/16)) if f>20 else 0
        if f>50:nod=-.012*ss(50,54,f)
        M=aff(w/2,h*.85,1,1,nod,0,0);M=np.array(M)*sc;M[:,2]+=[x,1905-h*sc]
        return warp(v,M),x,M
    for f in range(LV+NL):
        if f<LV:
            fr=PL.copy()
            if f>=31:
                d=(1-rise(f))*900;l=warp(P,[[1,0,0],[0,1,d]]);fr=over(fr,l,ABOVE)
        else:fr=live(f-LV)
        far=ss(0,20,f)*(1-ss(62,82,f))
        if far>0:
            ph=(f//4)%2;c=np.float32([1.6,.75,.6]) if ph else np.float32([.62,.7,1.6])
            px=W*.15 if ph else W*.85;g=np.exp(-((XX-px)/760)**2-((YY-900)/1100)**2)[...,None]
            fr=fr*(1-.22*far)*(1+(c-1)*g*far*.85)
        if vx(f)<W+50:
            L,x,M=van(f);k=int(abs(vx(f+.5)-vx(f-.5))*.55)|1
            if k>3:L=cv2.blur(cv2.copyMakeBorder(L,0,0,k,k,cv2.BORDER_REPLICATE),(k,1))[:,k:-k]
            sh=np.exp(-((YY-1890)/26)**2)*((XX>x+60)&(XX<x+w*sc-60));sh=cv2.blur(sh,(61,1))[...,None]
            fr=fr*(1-.55*sh);fr=over(fr,L)
            g=np.zeros((H//4,W//4),np.float32);ph=(f//3)%2
            for j,(a,b) in enumerate(lamps):
                p=M@np.array([a,b,1]);
                if j%2==ph or j==2:cv2.circle(g,(int(np.clip(p[0]/4,-3000,3000)),int(p[1]/4)),9,1.,-1)
            G=cv2.resize(cv2.GaussianBlur(g,(0,0),5)*1.0+cv2.GaussianBlur(g,(0,0),26)*5,(W,H))[...,None];fr=fr+G*np.float32([255,120,40])*1.3
        if 24<=f<31:k=(31-f)*1.6;fr=shake(fr,k*(-1)**f,k*.5,1.012)
        yield fr
ambulance.lv=52

# ---------- 5. sky ----------
def sky():
    r=np.random.default_rng(3);CUT=36;HIT=CUT+15;LV=HIT+14
    n1,n2,n3=[np.vstack([a,a[::-1]]) for a in(fbm(1400,W,21,7,3),fbm(1400,W,22,7,2),fbm(1400,W,23,6,2))]
    grad=np.clip(YY/H,0,1)[...,None];SK=np.float32([205,120,45])*(1-grad)+np.float32([245,205,150])*grad
    P2=P.copy();fd=np.clip((1640-YY)/170,0,1)[...,None];P2=P2*fd
    def clouds(fr,n,off,lo,hi,op,z=1.):
        a=np.roll(n,-(int(off)%n.shape[0]),0);sh=np.roll(a,40,0)[:H];a=a[:H]
        m=np.clip((a-lo)/(hi-lo),0,1);m=(m*m*(3-2*m)*op)[...,None];c=255-70*np.clip((sh-a)*3+.35,0,1)[...,None]*np.float32([.35,.65,1.])
        return fr*(1-m)+c*m
    puff=fbm(H,W,31,7,5)
    for f in range(LV+NL):
        if f<CUT:
            fr=clouds(SK.copy(),n1,f*26,.52,.8,.9);fr=clouds(fr,n2,f*55+300,.6,.85,.9)
            u=f/CUT;s=.42+.30*ss(0,CUT,f)+.5*ss(CUT-7,CUT,f);y=-1500*(1-ss(-6,10,f))+18*np.sin(f*.45)
            l=warp(P2,aff(540,900,s,s,.05*np.sin(f*.33),14*np.sin(f*.27),y+1000*ss(CUT-7,CUT,f)));fr=over(fr,l)
            # cloud skirt around the waist
            wy=900+(1600-900)*s+y+1000*ss(CUT-7,CUT,f);d=((XX-540)/(400*s))**2+((YY-wy)/(200*s))**2
            pp=cv2.warpAffine(puff,np.float32([[1,0,0],[0,1,-f*22]]),(W,H),borderMode=cv2.BORDER_REFLECT);m=np.clip((1.15-d+(pp-.5)*1.5)*1.6,0,1)[...,None];fr=fr*(1-m)+m*(228+27*pp[...,None])
            fr=clouds(fr,n3,f*130+500,.66,.88,.75)
            for _ in range(10):
                x,yy,L=r.integers(0,W),r.integers(-300,H),r.integers(200,700);a=.25*np.exp(-((XX[:,max(0,x-3):x+4]-x)/1.6)**2)*((YY[:,max(0,x-3):x+4]>yy)&(YY[:,max(0,x-3):x+4]<yy+L));fr[:,max(0,x-3):x+4]+=a[...,None]*160
            w=ss(CUT-5,CUT-1,f);fr=fr*(1-w)+252*w
        elif f<LV:
            g=f-CUT
            fr=PL.copy()
            bump=0
            if f>=HIT-5:
                L=0;K=22 if f<HIT else 1
                for k in range(K):
                    t=(f+k/K-(HIT-5))/5;dy=-2000*(1-cl(t)**1.6);q=f+k/K-HIT
                    sy=1-.13*np.exp(-q*.32)*np.cos(q*.75) if q>=0 else 1.06
                    L=L+warp(P,aff(540,1760,2-sy if q>=0 else .97,sy,0,0,dy))/K
                fr=over(fr,L,ABOVE)
            q=f-HIT
            if q>=0:                            # laptop hops
                hop=-34*abs(np.sin(q*.55))*np.exp(-q*.28)
                lap=cv2.warpAffine(np.dstack([PL,1-ABOVE[...,0]]),np.float32([[1,0,0],[0,1,hop]]),(W,H),borderMode=cv2.BORDER_REPLICATE);fr=fr*(1-lap[...,3:])+lap[...,:3]*lap[...,3:]
            else:                               # light + shadow announcing him
                k=ss(0,HIT-CUT,g);b=np.exp(-((XX-540)/(130+YY*.16))**2)[...,None];fr=fr*(1-.35*k)+b*k*np.float32([90,120,130])
            w=1-ss(0,7,g);fr=fr*(1-w)+252*w
        else:fr=live(f-LV)
        q=f-HIT
        if 0<=q<42:
            t=q/42;ex=1-(1-t)**3
            pp=puff[::-1] if q%1 else puff;pp=cv2.warpAffine(puff,np.float32(aff(540,1700,1+ex*.9,1+ex*.9,0,0,-ex*90)),(W,H),borderMode=cv2.BORDER_REFLECT)
            d=((XX-540)/(260+ex*760))**2+((YY-(1720-ex*60))/(120+ex*230))**2;m=np.clip((1.05-d+(pp-.5)*1.7)*1.3,0,1)*(1-t)**1.3*.95
            m=m[...,None];fr=fr*(1-m)+m*(np.float32([200,212,222])+35*pp[...,None])
        if q==0:fr=fr+60
        if 0<=q<14:k=34*np.exp(-q*.25);fr=shake(fr,r.normal(0,.4)*k,k*np.cos(q*2.4),1+.05*np.exp(-q*.25))
        yield fr
sky.lv=65

if __name__=='__main__':
    n=sys.argv[1];fn=globals()[n]
    if len(sys.argv)>2:                          # preview: contact sheet of chosen frames
        want=[int(x) for x in sys.argv[2].split(',')];o=[]
        for i,fr in enumerate(fn()):
            if i in want:o.append(cv2.resize(fr.clip(0,255).astype(np.uint8),(270,480),interpolation=cv2.INTER_AREA))
            if i>=want[-1]:break
        c=5;o+=[o[0]*0]*(-len(o)%c);cv2.imwrite(f'out/{n}_sheet.jpg',np.vstack([np.hstack(o[i:i+c]) for i in range(0,len(o),c)]));sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','fast','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',f'out/{n}_v.mp4'],stdin=subprocess.PIPE)
    for fr in fn():p.stdin.write(fr.clip(0,255).astype(np.uint8).tobytes())
    p.stdin.close();p.wait()
