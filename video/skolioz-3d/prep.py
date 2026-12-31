"""BodyParts3D STL -> spine-data.js (quantised meshes, baked AO, spongy bone inside T9).
Usage: python3 prep.py <BodyParts3D_data dir>"""
import sys, json, base64, re
import numpy as np, trimesh, fast_simplification
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from skimage.measure import marching_cubes
D = sys.argv[1]; rng = np.random.default_rng(7)
V = dict(zip(['C1','C2','C3','C4','C5','C6','C7'], range(12519, 12526)))
V |= dict(zip([f'T{i}' for i in range(1, 13)], [9165,9187,9209,9248,9922,9945,9968,9991,10014,10037,10059,10081]))
V |= {f'L{i}': 13071+i for i in range(1, 6)}
order = list(V)
disc = dict(zip(['C2','C3','C4','C5','C6','C7','T1','T2','T3','T4','T5','T6','T7','T8','T9','T10','T11','T12','L1','L2','L3','L4','L5'],
  [25058,13896,13897,13898,13899,13900,10458,13495,13500,13501,13502,13503,13504,13505,13506,13507,13508,13509,16033,16034,16035,16036,16037]))
ribR=[7857,7882,7909,7957,8066,8175,8229,8283,8364,8445,8531,8533]
ribL=[7987,8012,8039,8148,8093,8202,8256,8310,8391,8472,8532,8534]
def load(f, n):
    m = trimesh.load(f'{D}/stl/FMA{f}.stl'); m.merge_vertices()
    if len(m.faces) > n:
        v, t = fast_simplification.simplify(m.vertices.astype(np.float32), m.faces, target_count=n); m = trimesh.Trimesh(v, t)
    v = np.asarray(m.vertices); return trimesh.Trimesh(np.c_[v[:,0], v[:,2], -v[:,1]], m.faces)   # Y up, +Z anterior
P = []
for k in order: P.append([k, 'bone', load(V[k], 12000 if k == 'T9' else 6000)])
for k, f in disc.items():
    try: P.append(['D'+k, 'disc', load(f, 1600)])
    except ValueError: print('no disc', k)
P.append(['S', 'bone', load(16202, 9000)])
P += [['HR','ghost',load(16586,5000)], ['HL','ghost',load(16587,5000)]]
for i in range(12): P += [[f'RR{i+1}','ghost',load(ribR[i],1800)], [f'RL{i+1}','ghost',load(ribL[i],1800)]]
g = {p[0]: p[2] for p in P}
off = g['DT12'].centroid.copy()
for p in P: p[2].apply_translation(-off)
print('right rib x', g['RR6'].centroid[0], 'left', g['RL6'].centroid[0], 'T6', g['T6'].centroid, 'sacrum', g['S'].centroid)
# body centres = midpoint between neighbouring discs
c = {}
for i, k in enumerate(order):
    a, b = 'D'+order[i-1] if i else None, 'D'+k
    if a in g and b in g: c[k] = (g[a].centroid + g[b].centroid)/2
up = [k for k in order if k in c]
for k in order:
    if k not in c: c[k] = np.array([c['C4'][0], g[k].centroid[1], c['C4'][2]]); print('approx centre', k)
for i, k in enumerate(order): print(k, np.round(c[k],1), end=' ')
# AO
solid = trimesh.util.concatenate([p[2] for p in P if p[1] != 'ghost'])
ix = trimesh.ray.ray_pyembree.RayMeshIntersector(solid)
def ao(m, n=96, R=28):
    v, nn = m.vertices, m.vertex_normals; hit = np.zeros(len(v))
    for _ in range(n):
        d = rng.normal(size=v.shape); d /= np.linalg.norm(d,axis=1)[:,None]; d = d + nn*1.001; d /= np.linalg.norm(d,axis=1)[:,None]
        loc, ri, _t = ix.intersects_location(v+nn*.15, d, multiple_hits=False)
        dist = np.linalg.norm(loc-(v+nn*.15)[ri],axis=1); hit[ri] += np.clip(1-dist/R,0,1)
    return 1-hit/n
# spongy bone inside T9 body
T9, c9 = g['T9'], c['T9']; h = .24
lo, hi = c9-[19,13,18], c9+[19,13,20]
ax = [np.arange(lo[i], hi[i], .5) for i in range(3)]
G = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
full = trimesh.load(f'{D}/stl/FMA{V["T9"]}.stl'); full.merge_vertices(); v = full.vertices; full = trimesh.Trimesh(np.c_[v[:,0],v[:,2],-v[:,1]]-off, full.faces)
ins = full.contains(G.reshape(-1,3)).reshape(G.shape[:3]); dep = distance_transform_edt(ins)*.5
line = ins[len(ax[0])//2, len(ax[1])//2]; print('\nT9 body z range at centre', ax[2][line].min()-c9[2], ax[2][line].max()-c9[2], 'inside frac', ins.mean())
zf = ax[2][line].max()   # anterior wall
f = [np.arange(lo[i], hi[i], h) for i in range(3)]
Q = np.stack(np.meshgrid(*f, indexing='ij'), -1); sh = Q.shape[:3]; q = Q.reshape(-1,3)
sp = np.array([2.5,3.3,2.5]); sg = np.stack(np.meshgrid(*[np.arange(lo[i]-4,hi[i]+4,sp[i]) for i in range(3)],indexing='ij'),-1).reshape(-1,3)
sg = sg + rng.uniform(-.42,.42,sg.shape)*sp
w = np.array([1,1/1.25,1]); d,_ = cKDTree(sg*w).query(q*w, k=3, workers=-1)
nz = gaussian_filter(rng.normal(size=sh), 7); nz = (nz/nz.std()).ravel()
F = np.minimum((d[:,2]-d[:,0])/.62, (d[:,1]-d[:,0])/np.clip(.01+.11*nz, .012, .28))
F = np.clip(F, 0, 2.2).reshape(sh)
# camera tunnel, coordinates relative to c9
ctrl = np.array([[2.5,1.0,zf-c9[2]+3],[2.2,.8,zf-c9[2]-2],[.5,-1.2,4.5],[-3.5,-.6,1.5],[-6.5,1.6,-2.5],[-3,2.4,-6],[2.5,.6,-7.2],[6,-1,-4.5]])
from scipy.interpolate import CubicSpline
t = np.r_[0,np.cumsum(np.linalg.norm(np.diff(ctrl,axis=0),axis=1))]; path = CubicSpline(t/t[-1], ctrl)(np.linspace(0,1,60))
pd,_ = cKDTree(path+c9).query(q, workers=-1); pd = pd.reshape(sh)
F = np.maximum(F, np.clip(2.6-pd*1.05, 0, 2.2))
dd = map_coordinates(dep, ((Q-lo)/.5).reshape(-1,3).T, order=1, mode='nearest').reshape(sh)
F = np.where(dd < .7, 2.2, F); F = gaussian_filter(F, .85)
v, t3, _, _ = marching_cubes(F, .95, spacing=(h,)*3); m = trimesh.Trimesh(v+lo, t3)
comp = trimesh.graph.connected_components(m.face_adjacency, nodes=np.arange(len(m.faces)), min_len=400); m.update_faces(np.concatenate(comp)); m.remove_unreferenced_vertices()
print('trabecula tris', len(m.faces))
v, t3 = fast_simplification.simplify(m.vertices.astype(np.float32), m.faces.astype(np.int64), target_count=130000); m = trimesh.Trimesh(v, t3)
m.fix_normals(); print('vol', m.volume, 'path min depth', dep[tuple(np.clip(((path+c9-lo)/.5).astype(int),0,np.array(dep.shape)-1).T)].round(1))
blob = bytearray(); parts = []
def put(a):
    while len(blob) % 4: blob.append(0)
    o = len(blob); blob.extend(a.tobytes()); return o
def add(name, kind, m, a):
    lo_, s = m.vertices.min(0), np.ptp(m.vertices, axis=0)
    p = np.round((m.vertices-lo_)/s*65535).astype(np.uint16); idx = m.faces.astype(np.uint32 if len(m.vertices)>65535 else np.uint16)
    parts.append(dict(n=name,k=kind,v=len(p),t=len(m.faces),lo=lo_.round(3).tolist(),s=s.round(4).tolist(),p=put(p),nr=put(np.round(np.c_[m.vertex_normals,np.zeros(len(p))]*127).astype(np.int8)),a=put(np.round(a*255).astype(np.uint8)),i=put(idx),w=int(idx.dtype==np.uint32)))
for n,k,m0 in P: add(n,k,m0, ao(m0) if k!='ghost' else np.ones(len(m0.vertices)))
ix = trimesh.ray.ray_pyembree.RayMeshIntersector(m); add('TRAB','trab',m, ao(m,64,5))
# vertebral canal: from the body centre go backwards, first gap after the posterior wall
canal={}
for k in order:
    if k in ('C1','C2'): continue
    r = trimesh.ray.ray_pyembree.RayMeshIntersector(g[k]); best=[]
    for dy in (2,4,6,8):
        z = np.sort(r.intersects_location([c[k]+[0,dy,0]],[[0,0,-1]])[0][:,2])[::-1]
        for z0,z1 in zip(z,z[1:]):
            if 9 < z0-z1 < 26 and c[k][2]-z0 < 32 and c[k][2]-z0 > 4: best.append((z0+z1)/2); break
    canal[k] = round(float(np.median(best)-c[k][2]),2) if best else None
ok=[k for k in canal if canal[k] is not None][::-1]; ys=[c[k][1] for k in ok]   # fill levels where the ray test failed
canal={k: round(float(np.interp(c[k][1], ys, [canal[j] for j in ok])),2) for k in order}
meta = dict(parts=parts, centres={k:c[k].round(3).tolist() for k in order}, path=path.round(3).tolist(), canal=canal)
print('canal', canal)
open('spine-data.js','w').write('// Generated by prep.py. Meshes: BodyParts3D, (c) The Database Center for Life Science, CC BY 4.0\nwindow.SPINE='+json.dumps(meta,separators=(',',':'))+';\nwindow.SPINE.bin="'+base64.b64encode(blob).decode()+'";\n')
print('MB', len(blob)*4/3/1e6, 'tris', sum(p['t'] for p in parts))
