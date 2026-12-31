# avatar: key the green, exaggerate head/eyes a little, flatten colour, ink lines; make mouth and blink layers
import cv2,numpy as np
def rd(p): return cv2.resize(cv2.imread(p),(1088,1456),interpolation=cv2.INTER_AREA)
a0,a1=rd('av/a0.png'),rd('av/a1.png')
def key(im):
    b,g,r=[im[...,i].astype('f4') for i in range(3)];e=g-np.maximum(r,b);al=1-np.clip((e-25)/110,0,1);im=im.astype('f4');im[...,1]=np.minimum(g,np.maximum(r,b)+4)
    return im,cv2.GaussianBlur(cv2.erode(al,np.ones((3,3))),(0,0),.8)
def bulge(cx,cy,R,s):
    y,x=np.mgrid[0:1456,0:1088].astype('f4');d=np.hypot(x-cx,y-cy)/R;k=np.where(d<1,1-(1-1/s)*(1-d**2)**2,1).astype('f4');return cx+(x-cx)*k,cy+(y-cy)*k
def warp(im,m): return cv2.remap(im,m[0].astype('f4'),m[1].astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
EY=[(373,342),(504,343)]
def toon(im):
    im,al=key(im)
    for (x,y) in EY: m=bulge(x,y,62,1.32);im=warp(im,m)
    m=bulge(438,330,330,1.16);im=warp(im,m);al=warp(al,m)
    u=im.clip(0,255).astype('u1')
    for _ in range(5): u=cv2.bilateralFilter(u,9,38,9)
    u=cv2.pyrMeanShiftFiltering(u,10,16)
    lab=cv2.cvtColor(u,cv2.COLOR_BGR2LAB).astype('f4');L=lab[...,0];q=13.;f=L/q;fl=np.floor(f);t=np.clip((f-fl-.5)*3+.5,0,1);lab[...,0]=np.clip((fl+t)*q*.75+L*.25+5,0,255);lab[...,1:]=128+(lab[...,1:]-128)*.98
    u=cv2.cvtColor(lab.clip(0,255).astype('u1'),cv2.COLOR_LAB2BGR).astype('f4')
    g=cv2.cvtColor(cv2.bilateralFilter(im.clip(0,255).astype('u1'),9,30,7),cv2.COLOR_BGR2GRAY).astype('f4')
    dog=cv2.GaussianBlur(g,(0,0),1.6)-1.0*cv2.GaussianBlur(g,(0,0),3.4);ink=np.clip((-dog-1.8)/4.5,0,1)[...,None]*.8
    u=u*(1-ink)+np.array([34,26,30])*ink
    o=cv2.GaussianBlur(cv2.dilate(al,np.ones((9,9))),(0,0),1.2);al3=al[...,None];u=u*al3+np.array([38,26,16])*(1-al3)
    return np.dstack([u,o*255]).clip(0,255).astype('u1')
t0,t1=toon(a0),toon(a1)
cv2.imwrite('av/t0.png',t0);cv2.imwrite('av/t1.png',t1)
bg=np.full((1456,1088,3),(68,50,28),'u1')
def ov(t): a=t[...,3:]/255;return (t[...,:3]*a+bg*(1-a)).astype('u1')
cv2.imwrite('av/t.jpg',np.hstack([a0,ov(t0),ov(t1)])[::2,::2])
cv2.imwrite('av/tf.jpg',np.hstack([ov(t0)[80:700,140:740],ov(t1)[80:700,140:740]]))
