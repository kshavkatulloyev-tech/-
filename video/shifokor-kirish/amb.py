import cv2,numpy as np,onnxruntime as ort
ort.set_default_logger_severity(3)
im=cv2.imread('stock/amb.png');H,W=im.shape[:2]
s=ort.InferenceSession('models/isnet.onnx');i=s.get_inputs()[0]
x=cv2.resize(im,(1024,1024))[:,:,::-1]/255.;o=s.run(None,{i.name:(x-.5).transpose(2,0,1)[None].astype(np.float32)})[0].squeeze();o=(o-o.min())/(o.max()-o.min())
a=cv2.resize(o,(W,H)).clip(0,1);a=np.clip((a-.3)/.6,0,1)
ys,xs=np.where(a>.5);y0,y1,x0,x1=ys.min()-4,ys.max()+4,max(0,xs.min()-4),min(W,xs.max()+4)
r=np.dstack([im,(a*255).astype(np.uint8)])[y0:y1,x0:x1];r=cv2.resize(r,None,fx=1.75,fy=1.75,interpolation=cv2.INTER_LANCZOS4)
b=cv2.GaussianBlur(r[...,:3],(0,0),2);r[...,:3]=cv2.addWeighted(r[...,:3],1.6,b,-.6,0)
print(r.shape);cv2.imwrite('amb_rgba.png',r)
g=r[...,:3]*(r[...,3:]/255.)+np.array([90,140,60])*(1-r[...,3:]/255.);cv2.imwrite('chk.jpg',cv2.resize(g.astype(np.uint8),None,fx=.6,fy=.6))
