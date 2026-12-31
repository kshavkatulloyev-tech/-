import json,gzip,numpy as np,cv2,numba as nb,re,time
D='bp/anatomy-model-0.1.2/package/model/';J=json.load(open(D+'atlas.json'));C={}
def geo(p):
    c=p['chunk']
    if c not in C:C[c]=gzip.open(D+J['chunks'][c]['gzip']).read()
    b=C[c];v=np.frombuffer(b,np.float32,p['vertexCount']*3,p['positions']).reshape(-1,3)
    it=np.uint32 if p.get('indexType',32)==32 or p['vertexCount']>65535 else np.uint16
    # infer index width from payload size
    i=np.frombuffer(b,np.uint32,p['indexCount'],p['indices'])
    if i.max()>=p['vertexCount']:i=np.frombuffer(b,np.uint16,p['indexCount'],p['indices'])
    assert i.max()<p['vertexCount'];return v,i.reshape(-1,3).astype(np.int64)
SK=[p for p in J['parts'] if p['system']=='skeletal'];N={}
for p in SK:N.setdefault(p['name'],[]).append(p)
@nb.njit(cache=True)
def rast(T,F,im):
    H,W=im.shape
    for k in range(len(F)):
        a,b,c=T[F[k,0]],T[F[k,1]],T[F[k,2]]
        d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if d==0:continue
        s=1. if d>0 else -1.
        x0=max(0,int(np.ceil(min(a[0],b[0],c[0]))));x1=min(W-1,int(np.floor(max(a[0],b[0],c[0]))))
        y0=max(0,int(np.ceil(min(a[1],b[1],c[1]))));y1=min(H-1,int(np.floor(max(a[1],b[1],c[1]))))
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                u=((b[0]-x)*(c[1]-y)-(b[1]-y)*(c[0]-x))/d;v=((c[0]-x)*(a[1]-y)-(c[1]-y)*(a[0]-x))/d;w=1-u-v
                if u>=0 and v>=0 and w>0:im[y,x]+=s*(u*a[2]+v*b[2]+w*c[2])
SS=2;W,H=1080*SS,1920*SS
def draw(names,M,shell=.0,zs=1.):
    """thickness (m) and edge-weighted shell of bones under 2x3 affine M acting on (x,-y)"""
    out=np.zeros((H,W),np.float64)
    for n in names:
        for p in N[n]:
            v,f=geo(p);q=np.column_stack([v[:,0],-v[:,1],np.ones(len(v))])@np.array(M).T*SS
            t=np.column_stack([q,v[:,2]-v[:,2].mean()]).astype(np.float64)+np.array([1e-4,2e-4,0]);im=np.zeros((H,W))
            rast(t,f,im);im=np.abs(im);im[im>.3]=0;m=(im>1e-5).astype(np.uint8)
            if shell and m.any():                         # cortical bone: thicker near the projected edge
                x,y,w,h=cv2.boundingRect(m);sm=cv2.copyMakeBorder(m[y:y+h,x:x+w],1,1,1,1,0);d=cv2.distanceTransform(sm,2,5)[1:-1,1:-1]
                im[y:y+h,x:x+w]=(.6*im[y:y+h,x:x+w]+shell*np.exp(-(d/(7*SS))**2)*(sm[1:-1,1:-1]>0))
            out+=im
    return out
def sim(a,b,A,B,flip=False,sx=1.):       # similarity mapping model pts a,b (x,-y) -> image A,B
    a,b,A,B=[np.array(t,float) for t in(a,b,A,B)]
    F=np.diag([-1.,1.]) if flip else np.eye(2);a2,b2=F@a,F@b
    d,e=b2-a2,B-A;s=np.hypot(*e)/np.hypot(*d);t=np.arctan2(e[1],e[0])-np.arctan2(d[1],d[0])
    u=d/np.hypot(*d);Sx=np.outer(u,u)+sx*(np.eye(2)-np.outer(u,u))   # sx widens across the axis
    R=s*np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])@Sx@F
    return np.column_stack([R,A-R@a])
def bb(names):
    v=np.vstack([geo(p)[0] for n in names for p in N[n]]);return v.min(0),v.max(0)
if __name__=='__main__':
    print(len(SK));print('; '.join(sorted(N)))
    for n in('Left humerus','Right humerus','Right radius','Right ulna','Mandible','Left clavicle','First thoracic vertebra','Atlas'):
        if n in N:print(n,*[b.round(3) for b in bb([n])])
