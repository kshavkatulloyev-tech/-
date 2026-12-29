import bpy,math,json
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as w2c
bpy.ops.wm.open_mainfile(filepath='knee_final.blend',use_scripts=False,load_ui=False)
sc=bpy.data.scenes[0];sc.render.resolution_x=1080;sc.render.resolution_y=1920;cam=sc.camera;M0=cam.matrix_world.copy();TG=Vector((-.080,.020,.437));dg=bpy.context.evaluated_depsgraph_get()
B={o.name[2:]:(BVHTree.FromObject(o,dg),o) for o in sc.objects if o.type=='MESH'}
def pose(a): cam.matrix_world=Matrix.Translation(TG)@Matrix.Rotation(math.radians(a),4,'Z')@Matrix.Translation(-TG)@M0;bpy.context.view_layer.update()
fr=cam.data.view_frame(scene=sc);X=[min(v.x for v in fr),max(v.x for v in fr)];Y=[min(v.y for v in fr),max(v.y for v in fr)];Z=fr[0].z
def hit(px,py):
    M=cam.matrix_world;d=(M.to_3x3()@Vector((X[0]+(X[1]-X[0])*px/1080,Y[1]-(Y[1]-Y[0])*py/1920,Z))).normalized();b=None
    for n,(t,o) in B.items():
        h=t.ray_cast(M.translation,d)
        if h[0] and(b is None or h[3]<b[0]):
            c=0
            if 'cart' in o.data.attributes:c=o.data.attributes['cart'].data[o.data.polygons[h[2]].vertices[0]].value
            b=(h[3],n+(' CART' if c>.8 else ''),h[0])
    return b
import collections
angs=json.load(open('angs.json'));A={}
def centre(a,name,near=None):
    pose(a);pts=[]
    for y in range(600,1300,8):
        for x in range(120,900,8):
            h=hit(x,y)
            if h and h[1]==name: pts.append((x,y,h[2]))
    if near: c=near
    else: c=(sum(p[0] for p in pts)/len(pts),sum(p[1] for p in pts)/len(pts))
    p=min(pts,key=lambda p:(p[0]-c[0])**2+(p[1]-c[1])**2);print(a,name,len(pts),'x',min(q[0] for q in pts),max(q[0] for q in pts),'y',min(q[1] for q in pts),max(q[1] for q in pts),'->',p[:2]);return p[2]
back=angs[152]
A['cart0']=centre(0,'Femur.r CART',(390,905));A['lm0']=centre(0,'Lateral meniscus.r',(330,992));A['lcl']=centre(0,'LCL',(205,1130));A['pat']=centre(0,'Patella.r',(765,885));A['pl']=centre(0,'PatLig',(690,1220))
A['pcl']=centre(back,'Posterior cruciate ligament.r',(672,1100));A['acl']=centre(back,'Anterior cruciate ligament.r',(645,865));A['mm']=centre(back,'Medial meniscus.r');A['lm']=centre(back,'Lateral meniscus.r');A['mcl']=centre(back,'MCL')
out={k:[] for k in A}
for a in angs:
    pose(a)
    for k,p in A.items(): q=w2c(sc,cam,p);out[k].append((round(q.x*1080,1),round((1-q.y)*1920,1)))
json.dump(out,open('anch.json','w'))
