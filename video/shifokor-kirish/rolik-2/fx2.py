import sys
from fx import *
import fx
def ui(n):
    a=cv2.imread(f'ui_{n}.png',-1).astype(np.float32);a[...,3]/=255;a[...,:3]*=a[...,3:];return a
def put(fr,l,o=1.,M=None):
    if M is not None:l=warp(l,M)
    return over(fr,l*o)

# ---------- 6. x-ray ----------
def rentgen():
    X=cv2.imread('xray.png').astype(np.float32);Rm=ui('rlab');LV=30;r=np.random.default_rng(2)
    gl=glow(np.clip(X.mean(2)/255-.45,0,1),16)[...,None]*np.float32([255,190,120])
    y0,y1=22,62                                     # scan start/end frame
    for f in range(LV+NL):
        cam=live(f-LV) if f>=LV else F0
        y=-60+(H+160)*(ss(y0,y1,f)*.6+.4*cl((f-y0)/(y1-y0)))
        if f<y0 or y<H+90:
            on=[0,0,.7,.15,.1,.85,.4,.9][f] if f<8 else 1.
            z=1.05-.05*ss(0,y0,f)
            x=(X+gl*(.45+.12*np.sin(f*.5)))*on;x=over(x,Rm*on)
            x=x+r.normal(0,5,(H//2,W//2,1)).astype(np.float32).repeat(2,0).repeat(2,1)*on
            if z>1.0005:x=cv2.warpAffine(x,np.float32(aff(540,760,z,z,0,0,0)),(W,H),borderMode=cv2.BORDER_REFLECT)
            if f<y0:fr=x
            else:
                m=np.clip((y-YY)/3+.5,0,1)[...,None];tr=np.exp(-np.clip(y-YY,0,None)/170)[...,None]*m
                fr=cam*m+x*(1-m);lum=cam.mean(2,keepdims=True)
                fr=fr*(1-.45*tr)+tr*(lum*np.float32([.75,.5,.2])+np.float32([60,38,10])*.6)
                d=np.abs(YY-y);b=np.exp(-(d/4)**2)*1.2+np.exp(-(d/22)**2)*.55+np.exp(-(d/90)**2)*.28
                fr=fr+b[...,None]*np.float32([255,232,150])
        else:
            q=(f-y1)/9;fr=cam
        yield fr
# ---------- 7. hologram ----------
def hologram():
    LV=56;U1,U2=ui('holo'),ui('holo2');r=np.random.default_rng(4);n=fbm(H,W,41,6,6)
    src=(622,1800);lum=F0.mean(2)/255;loc=np.clip(.5+(lum-cv2.GaussianBlur(lum,(0,0),40))*1.5+(lum-.5)*.5,0,1)
    e=np.clip(cv2.GaussianBlur(np.abs(cv2.Laplacian(cv2.GaussianBlur(lum,(0,0),1.6),cv2.CV_32F)),(0,0),1.2)*22,0,1)
    rim=np.clip(A-cv2.GaussianBlur(cv2.erode(A,np.ones((7,7))),(0,0),5),0,1)
    def holo(L,f):                                   # colourise person luminance
        v=(.10+.72*L+.55*e)*A+rim*.9
        ln=.72+.28*np.sin((YY+f*5)*6.283/7);bar=1+.55*np.exp(-(((YY-(f*41)%2400)+150)/70)**2)
        v=v*ln*bar;return np.stack([v*255,v*215,v*95*v],-1)
    px=np.stack([r.uniform(230,1000,260),r.uniform(0,1,260),r.uniform(.6,1.6,260),r.uniform(1.5,4,260)],1)
    top=330;base=1770
    for f in range(LV+NL):
        k=1-ss(58,72,f)*1.                         # hologram world strength
        if k<=0:yield live(f-LV);continue
        on=ss(4,12,f)*(1 if f>14 or f%3 else .4)*k
        solid=ss(50,68,f);cam=live(f-LV) if f>=LV else F0
        dim=1-.72*ss(0,9,f)*k
        bg=PL*dim;bg=bg*(1-.25*on)+bg*np.float32([1.5,1.1,.6])*.25*on
        build=ss(12,40,f);yb=base-(base-top+60)*build
        # cone of light behind him
        h=np.clip((src[1]-YY)/(src[1]-top),0,1.25);hw=30+470*h;c=np.clip(1-np.abs(XX-src[0])/hw,0,1)**.6*(YY<src[1])*np.clip(1.35-h,0,1)
        ray=.65+.35*np.sin((XX-src[0])/(hw+1)*26+f*.35)*np.sin((XX-src[0])/(hw+1)*11-f*.2)
        fr=bg+(c*ray*(.7+.6*n)*on*.52)[...,None]*np.float32([255,190,70])
        g=holo(loc,f)*(1-solid)*.95
        jit=0
        if f in(18,19,27,33,34,41,46):             # glitch: slices jump sideways, colours split
            for _ in range(7):
                a=r.integers(top,base-100);b=a+r.integers(20,120);g[a:b]=np.roll(g[a:b],r.integers(-70,70),1)
            g[...,2]=np.roll(g[...,1],14,1)*.7;g[...,0]=np.roll(g[...,0],-14,1)
        edge=np.clip((YY-yb)/14+.5,0,1);dis=np.clip((YY-yb)/170,0,1);cell=np.kron(r.random((H//12,W//12)),np.ones((12,12)))
        vis=(edge*((dis>=1)|(cell<dis+.12)))[...,None]*ABOVE if build<1 else ABOVE
        al=A[...,None]*vis
        fr=fr*(1-.45*al*(1-solid))+g*vis*on/max(k,.05)*k
        if solid>0:
            ps=al*(solid*(.88+.12*np.sin((YY+f*5)*6.283/7))[...,None] if solid<.98 else 1)
            # real pixels: full live frame once solid, cut-out while still projected
            real=cam*(dim*(1-solid)+solid);fr=fr*(1-ps)+real*ps;w=ss(58,72,f);fr=fr*(1-w)+cam*w
        if 12<f<41:
            b=np.exp(-((YY-yb)/7)**2)*(np.abs(XX-src[0])<np.maximum(hw+20,400));fr=fr+b[...,None]*np.float32([255,240,170])*.9+glow(b.astype(np.float32),22)[...,None]*np.float32([255,190,80])*1.2
        s=np.exp(-(((XX-src[0])/210)**2+((YY-src[1])/46)**2))[...,None];fr=fr+s*np.float32([255,215,120])*on*.9
        pm=np.zeros((H,W),np.float32)
        for x,ph,v,z in px:
            t=(ph+f*.018*v)%1;hh=t*1.1;cv2.circle(pm,(int((src[0]+(x-src[0])*(.15+hh*.95))*4),int((src[1]-hh*(src[1]-top))*4)),int(z*4),(1-t)*.9,-1,cv2.LINE_AA,2)
        fr=fr+(pm+glow(pm,8)*1.5)[...,None]*np.float32([255,225,140])*on
        o=ss(8,13,f)*(1-ss(60,68,f))
        if o>0:
            rdy=f>=50;fr=put(fr,U2 if rdy else U1,o);col=(150,240,70) if rdy else (255,205,90)
            ov=fr.copy();cv2.rectangle(ov,(70,232),(1010,244),(110,80,30),-1);cv2.rectangle(ov,(70,232),(int(70+940*ss(10,49,f)),244),col,-1);fr=fr*(1-o)+ov*o
        yield fr
# ---------- 8. phone call ----------
def qongiroq():
    T_,R_,G_=ui('text'),ui('red'),ui('green');LV=48;TAP=43
    b=cv2.GaussianBlur(cv2.resize(F0,(270,480)),(0,0),16);b=cv2.resize(b,(W,H),interpolation=cv2.INTER_CUBIC)
    g=np.clip(YY/H,0,1)[...,None];BG=(b*.42*np.float32([1.35,1.05,.8])+np.float32([46,26,10])*.7)*(1-.35*g)
    c=np.array([540,850.]);rad=235;fc=np.array([622,585.])
    def disc(p,rr,s=1.2):return np.clip((rr-np.hypot(XX-p[0],YY-p[1]))/s+.5,0,1)[...,None]
    for f in range(LV+NL):
        op=cl((f-TAP-3)/15);op=op*op*(3-2*op)
        if op>=1:yield live(f-LV);continue
        cam=live(f-LV) if f>=LV else F0
        buz=(f%22)<13 and f<TAP;dx=(5*(-1)**f if buz else 0)
        fr=BG.copy()
        for k in range(3):                          # ringing waves
            t=((f+k*11)%33)/33;rr=rad+t*300
            if f<TAP+4:fr=fr+(np.exp(-((np.hypot(XX-c[0],YY-c[1])-rr)/(5+t*9))**2)*(1-t)**1.5*62)[...,None]*np.float32([1.2,1.05,.85])
        ap=back(f/9,1.2) if f<9 else 1.;fade=1-ss(TAP+2,TAP+9,f)
        # avatar -> full frame
        cp=c*(1-op)+np.array([540,960])*op;fp=fc*(1-op)+np.array([540,960])*op
        need=max((1080-cp[0])/(1080-fp[0]),cp[0]/fp[0],cp[1]/fp[1],1.);z=(.92+.012*np.sin(f*.9)*(1-op))*(1-ss(0,.22,op))+need*ss(0,.22,op)
        rr=rad*ap*(1-op)+1130*op
        av=cv2.warpAffine(cam,np.float32([[z,0,cp[0]-z*fp[0]],[0,z,cp[1]-z*fp[1]]]),(W,H),borderMode=cv2.BORDER_REFLECT)
        a2=disc(cp,rr+9*(1-op));fr=fr*(1-a2)+a2*np.float32([245,245,245]);a1=disc(cp,rr);fr=fr*(1-a1)+av*a1
        if fade>0:
            up=ss(0,8,f);fr=put(fr,T_,up*fade)
            fr=put(fr,R_,up*fade)
            bx,by=810,1590;hop=-46*abs(np.sin(f*.285))*(f<TAP-6);ps=1+.05*np.sin(f*.57)
            if f>=TAP-3:ps=1-.16*ss(TAP-3,TAP,f)+.3*ss(TAP,TAP+5,f)
            for k in range(2):
                t=((f+k*9)%18)/18
                if f<TAP-4:a=disc((bx,by+hop),95+70*t)*(1-t)*.4;fr=fr*(1-a)+a*np.float32([110,215,90])
            fr=put(fr,G_,up*fade,aff(bx,by,ps,ps,0,0,hop))
            if TAP-7<=f:                            # touch point
                t=ss(TAP-7,TAP-2,f);a=disc((bx+14,by+12+90*(1-t)),40-9*ss(TAP-2,TAP,f),2)*.62*t*(1-ss(TAP+1,TAP+5,f));fr=fr*(1-a)+a*255
                q=cl((f-TAP)/9)
                if f>=TAP:d=np.hypot(XX-bx,YY-by);fr=fr+(np.exp(-((d-95-q*420)/26)**2)*(1-q))[...,None]*np.float32([130,235,130])
        if dx:fr=np.roll(fr,dx,1)
        yield fr
F2=dict(rentgen=38,hologram=56,qongiroq=48)
if __name__=='__main__':
    n=sys.argv[1];fn=globals()[n]
    if len(sys.argv)>2:
        want=[int(x) for x in sys.argv[2].split(',')];o=[]
        for i,fr in enumerate(fn()):
            if i in want:o.append(cv2.resize(np.clip(fr,0,255).astype(np.uint8),(324,576),interpolation=cv2.INTER_AREA))
            if i>=want[-1]:break
        cv2.imwrite(f'out/{n}_sheet.jpg',np.vstack([np.hstack(o[i:i+6]) for i in range(0,len(o),6)]));sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','fast','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',f'out/{n}_v.mp4'],stdin=subprocess.PIPE)
    for fr in fn():p.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes())
    p.stdin.close();p.wait()
