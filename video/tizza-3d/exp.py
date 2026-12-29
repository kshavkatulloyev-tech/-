import bpy,os
bpy.ops.wm.open_mainfile(filepath='knee_final.blend',use_scripts=False,load_ui=False)
sc=bpy.data.scenes[0];sc.name='Tizza'
bpy.data.orphans_purge(do_recursive=True)
for t in list(bpy.data.texts): bpy.data.texts.remove(t)
for o in sc.objects:
    if o.name.startswith('K_'): o.name=o.name[2:]
sc.render.resolution_x=1080;sc.render.resolution_y=1920;sc.render.resolution_percentage=100;sc.cycles.samples=72;sc.render.filepath='//tizza.png'
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tizza-3d-sahna.blend'),compress=True)
bpy.ops.wm.open_mainfile(filepath='tizza-3d-sahna.blend',load_ui=False)
s=bpy.data.scenes[0];print('OK',len(bpy.data.scenes),s.camera,[(o.name,o.type,len(o.data.materials) if o.type=='MESH' else '') for o in s.objects],len(bpy.data.meshes),len(bpy.data.images))
