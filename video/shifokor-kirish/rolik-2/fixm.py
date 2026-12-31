import cv2,numpy as np
im=cv2.imread('work/f0000.jpg');a=cv2.imread('matte_raw.png',0).astype(np.float32)
t=np.zeros_like(a);cv2.fillPoly(t,[np.int32([(384,1330),(620,1300),(890,1310),(910,1440),(378,1440)])],255);t=cv2.GaussianBlur(t,(0,0),1.5);t[:1322]=0
a=np.maximum(a,t);ln=np.interp(np.arange(1080),[0,310,1080],[1402,1406,1432]);a*=np.clip((ln[None]-np.arange(1920)[:,None])/2+.5,0,1)
a=np.clip((a-50)/195*255,0,255);n,l,s,_=cv2.connectedComponentsWithStats((a>20).astype(np.uint8));a[l!=1+s[1:,4].argmax()]=0
cv2.imwrite('matte.png',a.astype(np.uint8));cv2.imwrite('plate.png',im)
