import cv2,numpy as np
im=cv2.imread('work/f0000.jpg');a=cv2.imread('matte_raw.png',0)
cv2.imwrite('lap.jpg',im[1650:1900,150:1080])
xs=np.arange(1080);y=np.interp(xs,[0,270,335,860,980,1080],[1735,1742,1732,1766,1778,1790])
Y=np.arange(1920)[:,None];k=np.clip((y[None]-Y)/2+.5,0,1)
a=(a*k).astype(np.uint8)
# keep largest component
n,l,s,_=cv2.connectedComponentsWithStats((a>20).astype(np.uint8));b=1+s[1:,4].argmax();a[l!=b]=0
cv2.imwrite('matte.png',a);cv2.imwrite('matte_raw.png',a)
g=im*(a/255.)[...,None]+np.array([255,0,255])*(1-(a/255.)[...,None]);cv2.imwrite('lap2.jpg',g[1650:1900,150:1080])
