# head mask: person alpha, cut under the jaw along a smooth curve, thin ivory+gold rim like a glass toy
import cv2,numpy as np,glob,json,os
J={}
for f in glob.glob('heads/*_full.png'):
    n=os.path.basename(f)[:-9]; im=cv2.imread(f,-1).astype('f'); P=np.load(f'heads/{n}_lm.npy'); N=1024
    a=im[...,3]/255; Y,X=np.mgrid[0:N,0:N].astype('f')
    chin=P[152]; l,r=P[:,0].min(),P[:,0].max(); cx=(l+r)/2; hw=(r-l)/2
    cy=P[1][1]-20  # nose
    rx=hw*1.42; ry=(chin[1]+20-cy)
    low=((np.abs(X-cx)/rx)**2.3+(np.abs(Y-cy)/ry)**2.3)<1
    hu=np.zeros((N,N),'uint8'); cv2.fillConvexPoly(hu,cv2.convexHull(P.astype('int32')),1); hu=cv2.dilate(hu,cv2.getStructuringElement(2,(121,121)))
    low=low&(((np.abs(X-cx)/(hw*1.36))**2+(np.abs(Y-cy)/ry)**2)<1)&(hu>0)
    up=(Y<=cy)&(np.abs(X-cx)<rx+np.clip(cy-Y,0,None)*.12)
    if n[0]=='g' and len(n)>1:
        dx,rf,rt={'g0':(-25,1.27,372),'g1':(30,1.25,430),'g2':(18,1.27,425),'g3':(-28,1.27,400),'g7':(-14,1.3,385),'g8':(5,1.3,430),'g9':(18,1.3,430)}[n]; ex=((np.abs(X-cx-dx)/(hw*rf))**2.1); up=(Y<=cy)&((ex+(np.abs(cy-Y)/rt)**2.1)<1); low=(Y>=cy)&((ex+(np.abs(Y-cy)/ry)**2.1)<1); a=np.maximum(a,(up|low)*1.)
    lo,hi={'i':(9,1.12),'c':(1.2,1.12),'p':(1.22,1.12),'j':(9,1.2),'h':(1.2,1.2)}.get(n,(9,9)); sd=(X>cx-hw*lo)&(X<cx+hw*hi); up=up&sd; low=low&sd
    m=np.minimum(a,cv2.GaussianBlur((low|up).astype('f'),(0,0),2))
    # keep the main blob
    k,lab,st,_=cv2.connectedComponentsWithStats((m>.4).astype('uint8')); b=1+np.argmax(st[1:,4]); m*=cv2.dilate((lab==b).astype('uint8'),np.ones((5,5)))
    m=cv2.GaussianBlur(np.clip((m-.25)/.6,0,1),(0,0),1.2)
    k1=cv2.getStructuringElement(2,(17,17)); k2=cv2.getStructuringElement(2,(35,35))
    r2=cv2.GaussianBlur(cv2.dilate(m,k2),(0,0),2); r1=cv2.GaussianBlur(cv2.dilate(m,k1),(0,0),2)
    c=im[...,:3]
    if n=='e':  # backlit, hazy photo: restore contrast
        lo_,hi_=np.percentile(c[a>.9],[2,99]); c=np.clip((c-lo_*.85)/(hi_-lo_*.85),0,1)**1.05*235
    # even out exposure
    face=m*0; cv2.fillConvexPoly(face,cv2.convexHull(P.astype('int32')),1.); L=(c.mean(2)*face).sum()/face.sum(); g=np.clip(165/L,.8,1.35); c=255*(np.clip(c/255,0,1)**(1/g**.8))
    gy=c.mean(2,keepdims=True); c=np.clip(gy+(c-gy)*1.14,0,255)*np.array([.97,1.,1.03])
    out=np.zeros((N,N,3),'f')+np.array([60,150,215.])
    out=out*(1-r1[...,None])+np.array([225,240,250.])*r1[...,None]
    out=out*(1-m[...,None])+c*m[...,None]
    cv2.imwrite(f'heads/{n}_head.png',np.dstack([out,r2*255]).clip(0,255).astype('uint8'))
    ys=np.where((r2[:,int(cx)-40:int(cx)+40]>.5).any(1))[0]
    J[n]={'top':int(ys.min()),'bot':int(ys.max()),'cx':float(cx)}
    # round portrait for glass balls
    bg=np.zeros((N,N,3),'f'); d=np.hypot(X-512,Y-560)/700; bg[:]=np.array([150,60,20.]); bg=bg*(1-.55*d[...,None])+60*(1-d[...,None])
    q=bg*(1-a[...,None])+c*a[...,None]; q=q[180:940,132:892]; cv2.imwrite(f'heads/{n}_ball.png',cv2.resize(q,(1024,1024)).clip(0,255).astype('uint8'))
json.dump(J,open('heads/meta.json','w'))
