import cv2,numpy as np
g=lambda i:cv2.cvtColor(cv2.imread(f'work/f{i:04d}.jpg'),cv2.COLOR_BGR2GRAY)[1370:1920,290:1080]
f0=g(0);O=np.array([290,1370.])
q=np.float64([[356,1456],[1080,1477],[1080,1920],[343,1912]])-O        # screen area in frame 0
m=np.full(f0.shape,0,np.uint8);out=np.int32(np.float64([[303,1395],[1080,1418],[1080,1920],[296,1920]])-O)
cv2.fillPoly(m,[out],255);cv2.fillPoly(m,[np.int32(q+[[-5,-5],[5,-5],[5,9],[-5,9]])],0)
p=cv2.goodFeaturesToTrack(f0,400,.005,4,mask=m,blockSize=5);print(len(p))
M=np.eye(2,3,dtype=np.float32);R=[];cc=[]
B=lambda x:cv2.GaussianBlur(x,(0,0),1.5)
for i in range(211):
    try:c,M=cv2.findTransformECC(B(f0),B(g(i)),M,cv2.MOTION_AFFINE,(3,60,1e-5),m,5)
    except cv2.error as e:print(i,'fail');c=0
    R.append(M.copy());cc.append(c)
R=np.array(R);print('cc',min(cc),'drift',R[::35,:,2].round(1).tolist(),'jitter',np.abs(np.diff(R[:,:,2],2,axis=0)).max(0))
np.save('track.npy',R)
v=[]
for i in(0,70,140,205):
    im=cv2.imread(f'work/f{i:04d}.jpg');t=(q@R[i][:,:2].T+R[i][:,2]+O);cv2.polylines(im,[np.int32(t*8)],True,(0,0,255),2,cv2.LINE_AA,3);v.append(im[1390:1920,290:1080])
cv2.imwrite('chk.jpg',np.vstack([np.hstack(v[:2]),np.hstack(v[2:])]))
