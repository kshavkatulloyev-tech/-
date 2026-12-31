import numpy as np,onnxruntime as ort,sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB');im.thumbnail((1600,1600));a=np.asarray(im,np.float32)/255
s=ort.InferenceSession(sys.argv[2]);x=a.transpose(2,0,1)[None];r=[np.zeros((1,1,1,1),np.float32)]*4;ds=np.array([512/max(a.shape)],np.float32)
for _ in range(6):
    f,p,*r=s.run(None,{'src':x,**{f'r{i+1}i':v for i,v in enumerate(r)},'downsample_ratio':ds})
o=np.concatenate([f[0],p[0]]).transpose(1,2,0);print(a.shape)
Image.fromarray((o.clip(0,1)*255).astype('uint8'),'RGBA').save(sys.argv[3])
