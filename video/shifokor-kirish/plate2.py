import cv2,numpy as np
p=cv2.imread('plate.png').astype(np.float32);im=cv2.imread('work/f0000.jpg').astype(np.float32);a=cv2.imread('matte.png',0)
m=cv2.dilate((a>10).astype(np.uint8),np.ones((61,61)))
q=p.copy();xs=np.arange(1080)
yb=np.interp(xs,[0,270,335,860,980,1080],[1735,1742,1732,1766,1778,1790])-12
for y in range(1090,1775):
    r=np.where(m[y]>0)[0]
    if len(r)<50: continue
    l,h=max(r[0],8),min(r[-1],1071)
    L=im[y,max(0,l-60):l].mean(0) if l>8 else im[y,0:8].mean(0)
    R=im[y,h:min(1080,h+60)].mean(0) if h<1070 else L
    t=((xs[l:h]-l)/(h-l))[:,None]
    q[y,l:h]=L*(1-t)+R*t
# radiator: repeat visible left part (fins) across
src=im[1090:1345,20:200];w=src.shape[1]
rad=np.zeros((255,1080,3),np.float32)
per=None
g=src[120].mean(1);g=g-g.mean();ac=np.correlate(g,g,'full')[w-1:];per=12+ac[12:60].argmax();n=(w//per)*per;print('period',per,n)
for x in range(200,1080): rad[:,x]=src[:,(x-20)%n]
out=q.copy();mm=(m>0)
lim=np.interp(np.arange(1080),[0,1080],[1350,1398])
Y=np.arange(1920)
for x in range(200,985):
    sh=int(x*48/1080)
    c=rad[:,x]*np.interp(x,[200,985],[1,.9])
    y0,y1=1090+sh//2,1345+sh//2
    out[y0:y1,x]=np.where(mm[y0:y1,x,None],c,out[y0:y1,x])
    out[1040:y0,x]=np.where(mm[1040:y0,x,None],p[1040:y0,x],out[1040:y0,x])
# dark leftovers just above laptop edge keep original plate
ed=(np.arange(1920)[:,None]>yb[None]);out[ed]=np.where(True,p[ed],out[ed])
rng=np.random.default_rng(1);k=cv2.GaussianBlur(mm.astype(np.float32),(0,0),5)[...,None]
out=out*k+p*(1-k);b=cv2.GaussianBlur(rng.normal(0,1,(1920,1080,3)).astype(np.float32),(0,0),1.2)*6
out=(out+b*k).clip(0,255);cv2.imwrite('plate.png',out.astype(np.uint8));cv2.imwrite('chk2.jpg',cv2.resize(out,(720,1280)).astype(np.uint8))
