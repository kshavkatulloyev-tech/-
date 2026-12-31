import cv2,numpy as np,onnxruntime as ort
ort.set_default_logger_severity(3)
im=cv2.imread('work/f0000.jpg');H,W=im.shape[:2]
s=ort.InferenceSession('models/isnet.onnx');i=s.get_inputs()[0]
x=cv2.resize(im,(1024,1024))[:,:,::-1]/255.;x=(x-.5).transpose(2,0,1)[None].astype(np.float32)
o=s.run(None,{i.name:x})[0].squeeze();o=(o-o.min())/(o.max()-o.min())
cv2.imwrite('matte_raw.png',(cv2.resize(o,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1)*255).astype(np.uint8))
m=cv2.imread('matte_raw.png',0)
g=im*(m/255.)[...,None]+np.array([255,0,255])*(1-(m/255.)[...,None])
cv2.imwrite('chk.jpg',cv2.resize(np.hstack([im,g]).astype(np.uint8),(1200,1067)))
