import numpy as np,onnxruntime as ort,sys,subprocess as sp,time
src,out,a,b,ds=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]);W,H=1080,1920;pre=min(a,20)
so=ort.SessionOptions();so.intra_op_num_threads=2;s=ort.InferenceSession(sys.argv[6],so)
I=sp.Popen(['ffmpeg','-v','error','-ss',str(max(0,(a-pre)/30-.001)) if a else '0','-i',src,'-frames:v',str(b-a+pre),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE)
O=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r','30','-i','-','-c:v','qtrle',out],stdin=sp.PIPE)
r=[np.zeros((1,1,1,1),np.float32)]*4;d=np.array([ds],np.float32);t=time.time();n=0
while (q:=I.stdout.read(W*H*3)):
    x=np.frombuffer(q,np.uint8).reshape(H,W,3).astype(np.float32).transpose(2,0,1)[None]/255
    for _ in range(4 if n==0 else 1): f,p,*r=s.run(None,{'src':x,**{f'r{i+1}i':v for i,v in enumerate(r)},'downsample_ratio':d})
    if n>=pre: O.stdin.write((np.concatenate([f[0],p[0]]).transpose(1,2,0).clip(0,1)*255).round().astype(np.uint8).tobytes())
    n+=1
O.stdin.close();O.wait();print(n-pre,round((time.time()-t)/n,2),'s/frame')
