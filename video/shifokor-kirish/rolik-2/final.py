import json,sys
import fx2
from fx2 import *
J=json.load(open('sp.words.json'));t=[(w['start']+1.0)*30 for w in J];END=(6.11+1.0+.45)*30
C={(g,w):cv2.imread(f'cap_{g}{w}.png',-1).astype(np.float32) for g in range(4) for w in range(2)}
for c in C.values():c[...,3]/=255;c[...,:3]*=c[...,3:]
def cap(fr,f):
    k=[i for i in range(8) if t[i]<=f+1]
    if not k or f>END:return fr
    i=k[-1];g,w=divmod(i,2);c=C[g,w];a=f-t[g*2]+1;s=.8+.2*back(a/6,2.) if a<6 else 1.;o=min(1,a/3)*min(1,(END-f)/5)
    c=cv2.warpAffine(c,np.float32(aff(540,130,s,s,0,0,0)),(1080,260))*o
    y=1075;fr=fr.copy();fr[y:y+260]=over(fr[y:y+260],c);return fr
if len(sys.argv)>1:
    want=[int(x) for x in sys.argv[1].split(',')];o=[]
    for f,fr in enumerate(rentgen()):
        if f in want:o.append(cv2.resize(np.clip(cap(fr,f),0,255).astype(np.uint8),(360,640),interpolation=cv2.INTER_AREA))
        if f>=want[-1]:break
    cv2.imwrite('t.png',np.vstack([np.hstack(o[:5]),np.hstack(o[5:10])]));sys.exit()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','out/rentgen_v.mp4'],stdin=subprocess.PIPE)
for f,fr in enumerate(rentgen()):p.stdin.write(np.clip(cap(fr,f),0,255).astype(np.uint8).tobytes())
p.stdin.close();p.wait()
