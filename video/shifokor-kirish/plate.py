import cv2,numpy as np,onnxruntime as ort
ort.set_default_logger_severity(3)
im=cv2.imread('work/f0000.jpg');H,W=im.shape[:2];a=cv2.imread('matte_raw.png',0)/255.
m=cv2.dilate((a>.05).astype(np.uint8),np.ones((41,41)))
m[1790:]=0;yy=np.interp(np.arange(W),[0,270,335,860,980,1080],[1735,1742,1732,1766,1778,1790]);m[np.arange(H)[:,None]>yy[None]+3]=0
s=ort.InferenceSession('models/lama.onnx');n=[k.name for k in s.get_inputs()]
r=s.run(None,{n[0]:(cv2.resize(im,(512,512),interpolation=cv2.INTER_AREA)[:,:,::-1]/255.).transpose(2,0,1)[None].astype(np.float32),n[1]:cv2.resize(m,(512,512),interpolation=0)[None,None].astype(np.float32)})[0][0].transpose(1,2,0)[:,:,::-1]
if r.max()<2:r=r*255
r=cv2.resize(r.clip(0,255).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
mm=cv2.GaussianBlur(m.astype(np.float32),(0,0),6)[...,None]
p=(im*(1-mm)+r*mm).clip(0,255).astype(np.uint8);cv2.imwrite('plate.png',p);cv2.imwrite('chk2.jpg',cv2.resize(p,(540,960)))
