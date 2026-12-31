from bones import *
O='First Second Third Fourth Fifth Sixth Seventh Eighth Ninth Tenth Eleventh Twelfth'.split()
has=lambda L:[n for n in L if n in N]
rib=has([f'{s} {o.lower()} {k}' for s in('Left','Right') for o in O for k in('rib','costal cartilage')])
car=[n for n in rib if 'cart' in n];rib=[n for n in rib if 'cart' not in n]
tho=has([f'{o} thoracic vertebra' for o in O]+[f'{o} lumbar vertebra' for o in O]);cer=has(['Atlas','Axis','Hyoid bone']+[f'{o} cervical vertebra' for o in O])
skull=has(['Frontal bone','Occipital bone','Sphenoid bone','Ethmoid','Vomer','Mandible']+[f'{s} {b}' for s in('Left','Right') for b in('maxilla','nasal bone','parietal bone','temporal bone','zygomatic bone','palatine bone')])
teeth=[n for n in N if n.endswith('tooth')]
def hand(s):
    return has([f'{s} {b}' for b in 'capitate hamate lunate scaphoid pisiform trapezium trapezoid triquetral'.split()]+[f'{s} {o.lower()} metacarpal bone' for o in O]+[f'{k} phalanx of {s.lower()} {d}' for k in('Proximal','Middle','Distal') for d in('thumb','index finger','middle finger','ring finger','little finger')])
def scl(x0,X0,sx,y0,Y0,sy):return [[sx,0,X0-sx*x0],[0,sy,Y0+sy*y0]]      # y grows down in image; model y up
lo,hi=bb(skull);print('skull',lo,hi);KY=(772-338)/(hi[1]-lo[1]);KX=298/(hi[0]-lo[0]);print(KX,KY)
S=scl(0,622,KX,lo[1],772,KY);T_=scl(0,614,1440,1.39,888,1440);C_=scl(0,619,1500,1.44,816,1445)
im=np.zeros((H,W));f=lambda n,M,sh,g:draw(n,M,sh)*g
im+=f(skull,S,.012,1.0)*1.0+f(teeth,S,.004,1.6)+f(cer,C_,.004,.9)
im+=f(tho,T_,.006,.8)+f(rib,T_,.006,1.05)+f(car,T_,0,.25)+f(has(['Manubrium','Body of sternum','Xiphoid process']),T_,.003,.8)
im+=f(has(['Left clavicle','Right clavicle','Left scapula','Right scapula']),scl(0,614,1760,1.39,880,1440),.006,.95)+f(has(['Left hip bone','Right hip bone','Sacrum']),T_,.006,.7)
def pt(names,yfrac):
    lo,hi=bb(names);v=np.vstack([geo(p)[0] for n in names for p in N[n]]);y=lo[1]+yfrac*(hi[1]-lo[1]);m=abs(v[:,1]-y)<.012;return v[m][:,0].mean(),-y
arms=[('Right',(352,900),(292,1338),(296,1328),(772,1262),(790,1262),(985,1322)),('Left',(873,900),(934,1378),(930,1384),(450,1420),(432,1420),(268,1372))]
for s,sh,el,e2,wr,w2,ft in arms:
    hu=[f'{s} humerus'];fo=[f'{s} radius',f'{s} ulna'];ha=hand(s)
    M=sim(pt(hu,.93),pt(hu,.04),sh,el);im+=f(hu,M,.012,1.)
    M=sim(pt(fo,.93),pt(fo,.03),e2,wr,sx=.95);im+=f(fo,M,.010,1.15)
    M=sim(pt(ha,.97),pt(ha,.06),w2,ft,sx=1.55 if s=='Right' else 1.5);im+=f(ha,M,.007,1.1)
im=cv2.resize(im,(1080,1920),interpolation=cv2.INTER_AREA);np.save('bone.npy',im.astype(np.float32))
A=cv2.imread('matte.png',0)/255.
F=cv2.imread('work/f0000.jpg').astype(np.float32);g=F.mean(2)/255
d=cv2.distanceTransform((A>.5).astype(np.uint8),2,5);fl=1-np.exp(-d/70.)
b=1-np.exp(-im*26);b=cv2.GaussianBlur(b,(0,0),1.3)
det=g-cv2.GaussianBlur(g,(0,0),25)
soft=(.10+.20*fl+.18*det)*A
rng=np.random.default_rng(0);gr=cv2.GaussianBlur(rng.normal(0,1,(1920,1080)),(0,0),1.1)
x=(1-(1-soft)*(1-.92*b*np.clip(A*1.2,0,1)))
x=np.clip(x+cv2.GaussianBlur(x,(0,0),18)*.12+gr*.012,0,1)
lut=np.stack([np.interp(x,[0,.25,.6,1],c) for c in([22,120,225,255],[10,70,190,252],[4,32,140,244])],-1)
ln=np.interp(np.arange(1080),[0,270,335,860,980,1080],[1735,1742,1732,1766,1778,1790]);ab=np.clip((ln[None]-np.arange(1920)[:,None])/2+.5,0,1)[...,None]
P=cv2.imread('plate.png').astype(np.float32);pg=P.mean(2,keepdims=True)/255
ed=np.abs(cv2.Laplacian(cv2.GaussianBlur(pg[...,0].astype(np.float32),(0,0),1.5),cv2.CV_32F))[...,None]
bgc=np.float32([48,22,8])*(.35+pg*.9)+np.clip(ed*6,0,.35)*np.float32([150,80,30])
a=(A*ab[...,0])[...,None]
out=bgc*(1-a)+lut*a;cv2.imwrite('xray.png',out.clip(0,255).astype(np.uint8));cv2.imwrite('chk.jpg',cv2.resize(np.hstack([out,.55*out+.45*F]).clip(0,255).astype(np.uint8),(1500,1333)))
