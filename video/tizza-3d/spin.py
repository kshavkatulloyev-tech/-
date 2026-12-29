import bpy,math,sys,os,time,json
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
W,SMP,OUT=int(sys.argv[1]),int(sys.argv[2]),os.path.abspath(sys.argv[3]);angs=json.loads(sys.argv[4]) if sys.argv[4][0]=='[' else json.load(open(sys.argv[4]))
bpy.ops.wm.open_mainfile(filepath='knee_scene.blend',use_scripts=False,load_ui=False)
sc=bpy.data.scenes[0];TG=Vector((-.080,.020,.437))
rig=[(o,o.matrix_world.copy()) for o in sc.objects if o.type in('CAMERA','LIGHT')]
r=sc.render;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=round(W/10.8);sc.cycles.samples=SMP;r.use_persistent_data=True;sc.cycles.max_bounces=5;sc.cycles.adaptive_threshold=.03
os.makedirs(OUT,exist_ok=True)
for i,a in enumerate(angs):
    f=f'{OUT}/{i:04d}.png'
    if os.path.exists(f): continue
    M=Matrix.Translation(TG)@Matrix.Rotation(math.radians(a),4,'Z')@Matrix.Translation(-TG)
    for o,m in rig:o.matrix_world=M@m
    t=time.time();r.filepath=f[:-4]+'.tmp.png';bpy.ops.render.render(write_still=True,scene=sc.name);os.rename(f[:-4]+'.tmp.png',f);print('T',i,round(time.time()-t,1),flush=True)
