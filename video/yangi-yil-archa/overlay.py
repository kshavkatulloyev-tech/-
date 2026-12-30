# text layers + shimmer; muxes frames -> mp4 for each script
import sys,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1080,1920
def f(n,s,v=None):
    return ImageFont.truetype(f'fonts/{n}.ttf',s)
def layer(txts,grad):
    m=Image.new('L',(W,H),0);d=ImageDraw.Draw(m)
    for t,font,y in txts:
        fs=font[1]
        while f(font[0],fs).getlength(t)>W-110: fs-=2
        d.text((W/2,y),t,font=f(font[0],fs),fill=255,anchor='mm')
    a=np.asarray(m,'f')/255; bb=m.getbbox(); yy=np.clip((np.arange(H)-bb[1])/(bb[3]-bb[1]),0,1)[:,None]
    c=np.stack([np.interp(yy,[0,.45,.55,1],[g[i] for g in grad]) for i in range(3)],-1)*np.ones((H,W,1))
    ed=np.asarray(m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1)),'f')/255
    sh=np.asarray(m.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(16)),'f')/255
    return a[...,None],c,ed[...,None],sh[...,None],bb
GOLD=[(255,250,214),(255,214,92),(240,168,32),(255,226,130)]; WHITE=[(255,255,255),(255,255,255),(214,230,255),(255,255,255)]
SETS={'lotin':(['Yangi yilingiz bilan!'],['HABIBULLO SHAMS','JAMOASI']),'kirill':(['Янги йилингиз билан!'],['ҲАБИБУЛЛО ШАМС','ЖАМОАСИ'])}
def build(k):
    t,b=SETS[k]; return [layer([(t[0],('Lobster',150),135)],GOLD),layer([(b[0],('Montserrat',96),1716),(b[1],('Montserrat',70),1812)],WHITE)]
X,Y=np.meshgrid(np.arange(W),np.arange(H))
def comp(im,Ls,u):
    im=im.astype('f')
    for (a,c,ed,sh,bb),dark in zip(Ls,[(70,20,0),(6,28,84)]):
        y0,y1=max(0,bb[1]-60),min(H,bb[3]+60); s=np.s_[y0:y1]
        p=(X[s]+.5*Y[s]-bb[1]*.5); pos=((u*3)%1)*2400-500; g=np.exp(-((p-pos)/70.)**2)[...,None]
        r=im[s]; r=r*(1-.72*sh[s]); r=r*(1-ed[s])+np.array(dark)*ed[s]; col=c[s]+(255-c[s])*g*.9; r=r*(1-a[s])+col*a[s]; r=r+a[s]*g*40; im[s]=r
    return im.clip(0,255).astype('uint8')
if __name__=='__main__':
    k,d,N,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]; Ls=build(k)
    if out.endswith('.jpg'):
        i=int(sys.argv[5]); im=Image.open(f'{d}/{i:04d}.jpg').convert('RGB').resize((W,H)); Image.fromarray(comp(np.asarray(im),Ls,i/N)).save(out)
    else:
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','music.wav','-c:v','libx264','-preset','medium','-crf','18','-threads','2','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
        for i in range(N): p.stdin.write(comp(np.asarray(Image.open(f'{d}/{i:04d}.jpg').convert('RGB')),Ls,i/N).tobytes())
        p.stdin.close(); p.wait()
