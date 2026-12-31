import bpy,sys,os
bpy.ops.wm.open_mainfile(filepath=sys.argv[1],use_scripts=False,load_ui=False)
s=bpy.data.scenes[0]
c=s.camera;print('CAM',c.matrix_world.translation,c.data.lens,c.data.sensor_width)
bpy.context.window.scene=s
for o in s.objects:
    if o.type=='MESH': print(o.name,len(o.data.vertices),[m.name for m in o.data.materials],[m.type for m in o.modifiers],[a.name for a in o.data.color_attributes],[u.name for u in o.data.uv_layers],o.hide_render,[tuple(round(v,3) for v in (o.matrix_world@__import__('mathutils').Vector(b))) for b in (o.bound_box[0],o.bound_box[6])])

for o in s.objects:
    if o.type!='MESH': continue
    a=o.data.attributes.get('cart')
    if a: a.name='_cart'
    n=len(o.data.vertices)
    if n>40000:
        m=o.modifiers.new('d','DECIMATE');m.ratio=70000/n if n>70000 else .8
bpy.ops.export_scene.gltf(filepath=sys.argv[2],export_format='GLB',export_apply=True,export_attributes=True,export_cameras=False,export_lights=False,export_materials='EXPORT',export_image_format='NONE',use_active_scene=True)
