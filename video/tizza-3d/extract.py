import bpy,math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='bp/za/Startup.blend',use_scripts=False,load_ui=False)
import re
src=[l.split(' MESH ')[0] for l in open('list.txt') if ' MESH ' in l]
keep=[n for n in src if n in('Femur.r','Tibia.r','Fibula.r','Patella.r') or (re.search('ligament|menisc|fat pad',n,re.I) and not re.search(r'\.(er|or|el|ol)$',n))]
print(keep)
dg=bpy.context.evaluated_depsgraph_get(); out=[]
for n in keep:
    o=bpy.data.objects[n]; me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); me.name=n; out.append((n,me))
objs=[]
sc=bpy.data.scenes.new('S')
for n,me in out:
    me.materials.clear(); ob=bpy.data.objects.new('K_'+n,me); sc.collection.objects.link(ob); objs.append(ob)
for s in list(bpy.data.scenes):
    if s!=sc: bpy.data.scenes.remove(s)
for o in list(bpy.data.objects):
    if not o.name.startswith('K_'): bpy.data.objects.remove(o)
bpy.ops.outliner.orphans_purge(do_recursive=True) if False else None
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath='knee_src.blend')
import random
for i,o in enumerate(objs):
    m=bpy.data.materials.new('m');m.use_nodes=True
    import colorsys
    b=(.8,.75,.6) if o.name[2:] in('Femur.r','Tibia.r','Fibula.r','Patella.r') else colorsys.hsv_to_rgb(i*.37%1,.8,.8)
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*b,1); o.data.materials.append(m); print(o.name,len(o.data.vertices),[round(x,2) for x in b])
w=bpy.data.worlds.new('w');w.use_nodes=True;sc.world=w;w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.8,.8,1)
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.type='ORTHO';cd.ortho_scale=.2
sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=True;sc.render.resolution_x=sc.render.resolution_y=500
T=Vector((-.077,.022,.435))
for a in (0,-35,-90,35,180):
    r=math.radians(a);cam.location=T+Vector((math.sin(r),-math.cos(r),.12));cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'{__import__("os").getcwd()}/p{a}.png';bpy.ops.render.render(write_still=True,scene=sc.name)
