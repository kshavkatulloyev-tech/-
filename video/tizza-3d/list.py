import bpy,sys,re
bpy.ops.wm.open_mainfile(filepath=sys.argv[1],use_scripts=False,load_ui=False)
from mathutils import Vector
fe=bpy.data.objects.get('Femur.r') or next(o for o in bpy.data.objects if o.name.startswith('Femur') and o.type=='MESH')
def bb(o):
    p=[o.matrix_world@Vector(c) for c in o.bound_box]
    return [min(q[i] for q in p) for i in range(3)],[max(q[i] for q in p) for i in range(3)]
lo,hi=bb(fe);print('FEMUR',fe.name,lo,hi)
kx=(lo[0]+hi[0])/2;kz=lo[2]
for o in bpy.data.objects:
    if o.type in('MESH','CURVE'):
        a,b=bb(o)
        if a[2]<kz+.08 and b[2]>kz-.06 and a[0]<hi[0]+.03 and b[0]>lo[0]-.03 and (len(o.data.vertices) if o.type=='MESH' else 1)>10:
            print(o.name,o.type,len(o.data.vertices) if o.type=='MESH' else '',[round(v,3) for v in a+b],[m.type for m in o.modifiers],o.users_collection[0].name if o.users_collection else '')
