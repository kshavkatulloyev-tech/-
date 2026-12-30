import cv2,numpy as np,onnxruntime as ort,os
import mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
U='/root/.claude/uploads/d3758534-760e-514e-97da-52f285280957/'
A='/home/user/-/assets/photos/'
G=U+'f60ed175-image.jpg'
# name: (path, face box or None)
L={'boss':(A+'doctor-at-desk.jpg',None),'a':(U+'df10f8a4-image.jpg',None),'c':(U+'920435aa-image.jpg',None),'d':(U+'8fec0f60-image.jpg',None),
'e':(U+'d09e6223-image.jpg',None),'f':(U+'58d7a84c-image.jpg',None),'g':(U+'c57dad02-image.jpg',None),'h':(U+'928baeaf-image.jpg',None),
'i':(U+'ed7611bc-image.jpg',None),'j':(U+'d0118c01-image.jpg',1),'k':(U+'442bfa6c-image.jpg',None),'l':(U+'7e954223-image.jpg',None),
'm':(U+'42915e57-image.jpg',None),'n':(U+'f7aa1edc-image.jpg',None),'o':(U+'2f403f61-image.jpg',None),'p':(U+'d0f23a5f-image.jpg',None),
'g0':(G,(156,273,90,100)),'g1':(G,(961,241,77,94)),'g2':(G,(885,232,60,76)),'g3':(G,(276,227,63,82)),'g8':(G,(371,235,48,63)),'g9':(G,(755,220,41,48)),'g7':(G,(308,126,34,40))}
lm=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path='face_landmarker.task'),num_faces=6,min_face_detection_confidence=.2,min_face_presence_confidence=.2))
so=ort.SessionOptions(); so.intra_op_num_threads=4; so.enable_cpu_mem_arena=False
S=ort.InferenceSession('BiRefNet-portrait-epoch_150.onnx',so)
OV=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
import sys
for n,(p,b) in L.items():
  if len(sys.argv)>1 and n not in sys.argv[1:]: continue
  if os.path.exists(f'heads/{n}_full.png'): continue
  try:
    im=cv2.imread(p)
    if b is None or isinstance(b,int):
        d=cv2.FaceDetectorYN.create('face_detection_yunet_2023mar.onnx','',(im.shape[1],im.shape[0]),0.6)
        _,f=d.detect(im); f=sorted(f,key=lambda r:-r[2]*r[3]); b=f[b or 0][:4]
    x,y,w,h=[float(v) for v in b]; cx,cy=x+w/2,y+h/2; s=max(w*1.25,h)
    N=1024; R=s*(2.2 if n=='c' else 1.75)  # half crop
    M=np.float32([[N/2/R,0,N/2-cx*N/2/R],[0,N/2/R,N/2-(cy-s*.25)*N/2/R]])
    c=cv2.warpAffine(im,M,(N,N),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    r=lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(c,cv2.COLOR_BGR2RGB).copy()))
    tg=np.array([N/2,N/2+s*.25*N/2/R]); P=min([np.array([[q.x*N,q.y*N] for q in fl]) for fl in r.face_landmarks],key=lambda z:np.linalg.norm(z.mean(0)-tg))
    e=P[263]-P[33]; ang=np.degrees(np.arctan2(e[1],e[0])); ov=P[OV]; fc=(ov.max(0)+ov.min(0))/2; fw=np.linalg.norm(P[454]-P[234]); fh=np.linalg.norm(P[152]-P[10])
    x0=((cv2.cvtColor(c,cv2.COLOR_BGR2RGB)/255.-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f')
    a=S.run(None,{S.get_inputs()[0].name:x0})[-1][0,0]; a=1/(1+np.exp(-a)) if a.max()>1.01 or a.min()<-.01 else a
    a=cv2.resize(a.astype('f'),(N,N))
    # normalise: face centre at (512,600), face height 470
    k=(400 if n=='c' else 470)/max(fh,fw*1.2); M=cv2.getRotationMatrix2D(tuple(map(float,fc)),float(ang),k); M[:,2]+=np.array([512,600])-fc
    o=cv2.warpAffine(c,M,(N,N),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); a=cv2.warpAffine(a,M,(N,N))
    Q=(np.c_[P,np.ones(len(P))]@M.T)
    np.save(f'heads/{n}_lm.npy',Q); cv2.imwrite(f'heads/{n}_full.png',np.dstack([o,(a*255).clip(0,255).astype('uint8')]))
    print(n,round(ang,1),int(fw),int(fh),round(k,2),flush=True)
  except Exception as ex: print('ERR',n,ex,flush=True)
print('DONE')
