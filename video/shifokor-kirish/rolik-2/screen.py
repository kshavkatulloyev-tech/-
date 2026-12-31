import cv2,numpy as np,os
W,H=1650,912
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
g=np.clip(np.hypot((xx-W*.435)/W,(yy-H*.45)/H)*1.25,0,1)[...,None]
card=np.float32([252,250,247])*(1-g)+np.float32([240,222,200])*g
L=cv2.imread('/home/user/-/assets/logos/logo-gold-spine.png',-1).astype(np.float32)
ys,xs=np.where(L[...,3]>20);L=L[ys.min():ys.max()+1,xs.min():xs.max()+1];L[...,:3]*=L[...,3:]/255
s=760/L.shape[0];L=cv2.resize(L,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC);h,w=L.shape[:2];x=int(W*.435-w/2);y=(H-h)//2-6
card[y:y+h,x:x+w]=card[y:y+h,x:x+w]*(1-L[...,3:].clip(0,255)/255)+L[...,:3];card=card.clip(0,255)
q=np.float32([[356,1456],[1181,1480],[1168,1938],[343,1912]]);O=np.float32([290,1370]);R=np.load('track.npy')
# camera wobble only: light temporal smoothing against sub-pixel jitter
K=np.array([1,2,3,2,1])/9;P=np.pad(R,((2,2),(0,0),(0,0)),mode='edge');R=sum(K[k]*P[k:k+len(R)] for k in range(5))
os.makedirs('orig',exist_ok=True);rng=np.random.default_rng(0)
for i in range(len(R)):
    f=f'work/f{i:04d}.jpg';o=f'orig/f{i:04d}.jpg'
    if not os.path.exists(o):os.rename(f,o)
    im=cv2.imread(o).astype(np.float32);t=((q-O)@R[i][:,:2].T+R[i][:,2]+O).astype(np.float32)
    T=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),t)
    c=cv2.warpPerspective(card.astype(np.float32),T,(1080,1920),flags=cv2.INTER_AREA)
    m=np.zeros((1920,1080),np.uint8);cv2.fillPoly(m,[np.int32(t*16)],255,cv2.LINE_AA,4);m=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),.9)[...,None]
    c=cv2.GaussianBlur(cv2.warpPerspective(cv2.GaussianBlur(card.astype(np.float32),(0,0),1.1),T,(1080,1920),borderMode=cv2.BORDER_REPLICATE),(0,0),.7)*np.float32([.93,.90,.88])
    c+=rng.normal(0,1.6,(1920,1080,1))
    v=im*(1-m)+c*m;cv2.imwrite(f,v.clip(0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,96])
