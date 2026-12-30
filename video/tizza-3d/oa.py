import bpy,math,sys,json,os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as w2c
SC=float(sys.argv[1]);SMP=int(sys.argv[2]);OUT=os.path.abspath(sys.argv[3]);OA=float(sys.argv[4]);SAVE=sys.argv[5]
from mathutils import noise,Matrix
bpy.ops.wm.open_mainfile(filepath='knee_src.blend',use_scripts=False,load_ui=False)
sc=next(s for s in bpy.data.scenes if any(o.name=='K_Femur.r' for o in s.objects))
for s in list(bpy.data.scenes):
    if s!=sc: bpy.data.scenes.remove(s)
bpy.context.window.scene=sc if bpy.context.window else sc
O={o.name[2:]:o for o in sc.objects}
for n in ['Arcuate popliteal ligament.r','Meniscopatellar ligament.r','Oblique popliteal ligament.r','Popliteofibular ligament.r','Superficial part of tibial collateral ligament.r','Deep part of tibial collateral ligament.r']: bpy.data.objects.remove(O.pop(n))
def sub(o,l):
    m=o.modifiers.new('s','SUBSURF');m.levels=m.render_levels=l
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me
for n,l in [('Femur.r',3),('Tibia.r',4),('Patella.r',4),('Fibula.r',3)]: sub(O[n],l)
for n in O:
    if n not in('Femur.r','Tibia.r','Patella.r','Fibula.r'): sub(O[n],2)
dg=bpy.context.evaluated_depsgraph_get()
T={n:BVHTree.FromObject(o,dg) for n,o in O.items()}
def cart(n,fn,thick):
    me=O[n].data;N=len(me.vertices);co=np.empty(N*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
    no=np.array([v.normal[:] for v in me.vertices]);mask=np.zeros(N)
    for i in np.where((co[:,2]>.40)&(co[:,2]<.50))[0]: mask[i]=fn(Vector(co[i]),no[i])
    e=np.empty(len(me.edges)*2,int);me.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
    def sm(m,k):
        for _ in range(k):
            s=m.copy();c=np.ones(N);np.add.at(s,e[:,0],m[e[:,1]]);np.add.at(s,e[:,1],m[e[:,0]]);np.add.at(c,e[:,0],1);np.add.at(c,e[:,1],1);m=s/c
        return m
    mask=sm(mask,40);full=np.clip((mask-.35)/.3,0,1);full=full*full*(3-2*full);m=full.copy();worn=np.zeros(N)
    if OA:
        for i in np.where(full>.01)[0]:
            p=co[i];md=np.clip((p[0]+.086+.010*noise.noise(Vector(p)*120))/.030,0,1);nz=noise.fractal(Vector(p)*230,1.,2.,4)
            k=np.clip(1-OA*(md*(1.15+.9*nz)+(1-md)*(.28+.75*nz)),0,1);m[i]=full[i]*k
        m=sm(m,3);worn=np.clip(full-m,0,1)
    spur=np.zeros(N)
    if OA:
        for i in np.where((co[:,2]>.405)&(co[:,2]<.468))[0]:
            p=Vector(co[i]);nn=no[i];md=np.clip((p.x+.078)/.02,0,1)
            if n=='Femur.r': b=math.exp(-((p.z-.4405)/.0065)**2)*np.clip((math.hypot(nn[0],nn[1])-.55)/.3,0,1)
            elif n=='Tibia.r': b=math.exp(-((p.z-.4235)/.005)**2)*np.clip((math.hypot(nn[0],nn[1])-.5)/.3,0,1)
            else: b=0
            edge=1 if (p.x>-.046 or p.x<-.105) else .45 if p.y<.02 else .3
            if -.092<p.x<-.062 and n=='Femur.r': edge=0
            lump=.55+.9*noise.noise(p*150)+.35*noise.noise(p*420)
            spur[i]=max(0,b*edge*(.35+.65*md)*lump)
        spur=sm(spur,6)
        H=no.copy();H[:,2]=(.35 if n=='Tibia.r' else -.25);H/=np.linalg.norm(H,axis=1)[:,None]
        co=co+H*(spur*OA*.0135)[:,None]
    co=co+no*(m*thick)[:,None];me.vertices.foreach_set('co',co.ravel())
    for nm,vv in(('worn',worn),('spur',np.clip(spur*2.5,0,1))):
        q=me.attributes.new(nm,'FLOAT','POINT');q.data.foreach_set('value',vv.astype('f4'))
    a=me.attributes.new('cart','FLOAT','POINT');a.data.foreach_set('value',m.astype('f4'));me.update()
def near(p,ns): return min((T[n].find_nearest(p)[3] or 9) for n in ns)
cart('Femur.r',lambda p,n: 1. if (near(p,['Tibia.r','Medial meniscus.r','Lateral meniscus.r'])<.010 and n[2]<.25) or (near(p,['Patella.r'])<.012 and n[1]<-.2) or (p.y>.033 and p.z<.468 and (n[1]>.35 or n[2]<-.3) and abs(n[0])<.8 and min(((p.x-cx)/hw)**2+(max(p.z-.444,0)/.024)**2 for cx,hw in((-.054,.0165),(-.0985,.0155)))<1) else 0,.0016)
cart('Tibia.r',lambda p,n: 1. if n[2]>.55 and p.z>.415 and near(p,['Femur.r'])<.011 else 0,.0014)
# ribbons I model myself
def ribbon(name,pts,wid,th,wdir,arch=(0,0),back=(0,1,0)):
    bk=Vector(back)
    P=[Vector(p) for p in pts]
    def cr(t):
        t*=len(P)-1;i=min(int(t),len(P)-2);f=t-i
        a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
        return .5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
    n=60;k=40;V=[];F=[];UV=[]
    for i in range(n+1):
        t=i/n;c=cr(t);tg=(cr(min(t+.01,1))-cr(max(t-.01,0))).normalized();w=Vector(wdir);w=(w-tg*w.dot(tg)).normalized();u=tg.cross(w)
        W=np.interp(t,np.linspace(0,1,len(wid)),wid)/2
        for j in range(k):
            a=2*math.pi*j/k;ca,sa=math.cos(a),math.sin(a)
            r=1+.05*math.sin(j*3+math.sin(t*5));en=min(t,1-t);tp=min(1,en/.10);tp=.12+.88*tp*tp*(3-2*tp);wp=.72+.28*math.sin(min(1,en/.12)*math.pi/2)
            A=np.interp(t,np.linspace(0,1,len(arch)),arch)*ca*ca;fr=.0012*math.sin(j*2.3+1)*(1-tp)
            V.append(c+bk*A+tg*fr*3+w*W*wp*math.copysign(abs(ca)**.8,ca)+u*th/2*r*tp*math.copysign(abs(sa)**.8,sa));UV.append((j/k,t))
    for i in range(n):
        for j in range(k): F.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);uv=me.uv_layers.new(name='UVMap')
    for l in me.loops: uv.data[l.index].uv=UV[l.vertex_index]
    o=bpy.data.objects.new('K_'+name,me);sc.collection.objects.link(o);O[name]=o
def front(x,z,off,ns=('Tibia.r','Patella.r','Femur.r')):
    hs=[T[n].ray_cast(Vector((x,-.2,z)),Vector((0,1,0)))[0] for n in ns];ys=[h.y for h in hs if h];return (x,min(ys)-off,z)
def side(y,z,off,n):
    h=T[n].ray_cast(Vector((-.3,y,z)),Vector((1,0,0)))[0];print('side',n,h);return (h.x-off,y,z)
pa=front(-.085,.436,.0012);tb=front(-.082,.392,.0015);tc=front(-.082,.378,.0003)
m=lambda a,b,f,dy=0:tuple(a[i]*(1-f)+b[i]*f+(dy if i==1 else 0) for i in range(3))
F=front
ribbon('PatLig',[F(-.0855,.449,-.0015),F(-.0855,.440,.0008),m(pa,tb,.3),m(pa,tb,.7,-.0002),tb,F(-.082,.380,-.0006),F(-.082,.370,-.0035)],[.020,.024,.023,.021,.021,.020,.016],.0048,(1,0,0),arch=(.007,.006,.004,.003,.003,.004,.005))
ribbon('QuadT',[F(-.085,.451,-.0015),F(-.085,.460,.0008),(-.0865,-.0165,.478),(-.0885,-.018,.505),(-.093,-.0225,.56),(-.099,-.031,.66)],[.022,.028,.026,.025,.027,.032],.0065,(1,0,0),arch=(.008,.007,.004,.003,.004,.005))
l0=side(.026,.464,-.0008,'Femur.r');l1=side(.043,.400,-.0035,'Fibula.r')
ribbon('LCL',[l0,side(.027,.457,.0012,'Femur.r'),m(l0,l1,.5,0),side(.0415,.4085,.0006,'Fibula.r'),l1],[.010,.0075,.0055,.007,.010],.0038,(0,1,0),arch=(.001,.0005,.0005,.001),back=(1,0,0))
def med(y,z,off,n):
    h=T[n].ray_cast(Vector((.1,y,z)),Vector((-1,0,0)))[0];print('med',n,h);return (h.x+off,y,z)
f1=med(.028,.457,.0012,'Femur.r');t1=med(.0215,.408,.0012,'Tibia.r')
ribbon('MCL',[med(.029,.465,-.0012,'Femur.r'),f1,tuple(max(f1[0],t1[0])+.0012 if k==0 else (f1[k]+t1[k])/2 for k in range(3)),t1,med(.019,.392,.0008,'Tibia.r'),med(.017,.378,-.0015,'Tibia.r')],[.011,.011,.0105,.0105,.011,.011],.0028,(0,1,0),arch=(.0012,.0006,.0004,.0006,.0012,.0015),back=(-1,0,0))
for x in(O['LCL'],):
    pass
for o in O.values():
    for p in o.data.polygons:p.use_smooth=True
for n in('PatLig','QuadT','Patella.r','Infrapatellar fat pad.r'): bpy.data.objects.remove(O.pop(n))
if OA:
    c=Vector((-.0985,.03,.431));Rv=Matrix.Translation(c)@Matrix.Rotation(math.radians(3.4*OA),4,'Y')@Matrix.Translation(-c)
    lo=lambda z:max(0,min(1,(z-.421)/.02))
    for n in('Femur.r','MCL','LCL','Anterior cruciate ligament.r','Posterior cruciate ligament.r'):
        for v in O[n].data.vertices:
            p=v.co.copy();w=1 if n=='Femur.r' else lo(p.z);v.co=p.lerp(Rv@p,w)
    for v in O['MCL'].data.vertices: v.co.x+=.0062*OA*math.exp(-((v.co.z-.432)/.013)**2)
    for v in O['Medial meniscus.r'].data.vertices:
        p=v.co;d=Vector((p.x+.0585,p.y-.036,0));e=noise.fractal(p*420,1.,2.,3)
        p+=d*(.10*OA+.10*e);p.z=.4275+(p.z-.4275)*(1-.42*OA)-.0012*OA+e*.0011*OA
# materials
def mat(name,c1,c2,rough,sss,bump,scale,stretch=(1,1,1),uv=False,cart=False,coat=0):
    M=bpy.data.materials.new(name);M.use_nodes=True;nt=M.node_tree;N=nt.nodes;L=nt.links.new;B=N['Principled BSDF']
    tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch;L(tc.outputs['UV' if uv else 'Object'],mp.inputs[0])
    n1=N.new('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=scale;n1.inputs['Detail'].default_value=8;L(mp.outputs[0],n1.inputs[0])
    r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.3;r.color_ramp.elements[1].position=.7;r.color_ramp.elements[0].color=(*c1,1);r.color_ramp.elements[1].color=(*c2,1);L(n1.outputs[0],r.inputs[0]);col=r.outputs[0]
    n2=N.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=scale*(5 if not uv else 1);n2.inputs['Detail'].default_value=6;L(mp.outputs[0],n2.inputs[0])
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.0006;L(n2.outputs[0],bp.inputs['Height']);L(bp.outputs[0],B.inputs['Normal'])
    B.inputs['Roughness'].default_value=rough;B.inputs['Subsurface Weight'].default_value=sss;B.inputs['Subsurface Radius'].default_value=(1,.5,.3);B.inputs['Subsurface Scale'].default_value=.002;B.inputs['Coat Weight'].default_value=coat;B.inputs['Coat Roughness'].default_value=.18
    if cart:
        at=N.new('ShaderNodeAttribute');at.attribute_name='cart'
        mx=N.new('ShaderNodeMixRGB');L(at.outputs['Fac'],mx.inputs[0]);L(col,mx.inputs[1]);mx.inputs[2].default_value=(.62,.76,.80,1);col=mx.outputs[0]
        for s,a,b in(('Roughness',rough,.2),('Coat Weight',0,.6)):
            q=N.new('ShaderNodeMapRange');q.inputs[3].default_value=a;q.inputs[4].default_value=b;L(at.outputs['Fac'],q.inputs[0]);L(q.outputs[0],B.inputs[s])
        q=N.new('ShaderNodeMapRange');q.inputs[3].default_value=bump;q.inputs[4].default_value=.03;L(at.outputs['Fac'],q.inputs[0]);L(q.outputs[0],bp.inputs['Strength'])
    if cart:
        for nm,cc,st in(('worn',(.62,.20,.11,1),.75),('spur',(.86,.70,.42,1),.8)):
            at2=N.new('ShaderNodeAttribute');at2.attribute_name=nm;mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=st;L(at2.outputs['Fac'],mu.inputs[0])
            mx=N.new('ShaderNodeMixRGB');L(mu.outputs[0],mx.inputs[0]);L(col,mx.inputs[1]);mx.inputs[2].default_value=cc;col=mx.outputs[0]
    L(col,B.inputs['Base Color']);return M
bone=mat('bone',(.42,.29,.17),(.78,.66,.48),.55,.12,.9,70,(1,1,.45),cart=True)
lig=mat('lig',(.62,.40,.32),(.86,.74,.63),.35,.3,.5,140,(1,1,.12),coat=.3)
ligu=mat('ligu',(.62,.40,.32),(.88,.77,.66),.35,.3,.8,3,(26,1.2,1),uv=True,coat=.3)
men=mat('men',(.05,.24,.42),(.12,.42,.62),.25,.35,.12,60,coat=.6)
menb=mat('menb',(.20,.26,.20),(.46,.44,.30),.5,.2,.9,160)
fat=mat('fat',(.75,.50,.16),(.85,.62,.26),.35,.5,.6,150,coat=.4)
for n,o in O.items():
    o.data.materials.clear();o.data.materials.append(bone if n in('Femur.r','Tibia.r','Patella.r','Fibula.r') else (menb if OA and n.startswith('Medial') else men) if n.endswith('meniscus.r') else fat if 'fat' in n else ligu if n in('PatLig','QuadT','LCL','MCL') else lig)
# camera/light
TG=Vector((-.076,.020,.437));az=math.radians(-4)
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);sc.collection.objects.link(cam);sc.camera=cam
D=1.0;cam.location=TG+Vector((math.sin(az)*D,-math.cos(az)*D,.10));cam.rotation_euler=(TG-cam.location).to_track_quat('-Z','Y').to_euler()
cd.sensor_fit='VERTICAL';cd.sensor_height=24;cd.lens=24*D/.245;cd.clip_start=.01
R=cam.rotation_euler.to_matrix()
def area(loc,size,e,c):
    l=bpy.data.lights.new('a','AREA');l.size=size;l.energy=e;l.color=c;o=bpy.data.objects.new('a',l);sc.collection.objects.link(o);o.location=TG+R@Vector(loc);o.rotation_euler=(TG-o.location).to_track_quat('-Z','Y').to_euler()
area((-.45,.35,.5),.25,7,(1,.90,.78));area((.5,.1,.35),.5,1.6,(.75,.87,1));area((.35,.25,-.5),.25,11,(.45,.75,1));area((-.4,-.15,-.45),.25,6,(1,.62,.4))
w=bpy.data.worlds.new('w');w.use_nodes=True;sc.world=w;w.node_tree.nodes['Background'].inputs[0].default_value=(.02,.03,.045,1);w.node_tree.nodes['Background'].inputs[1].default_value=1
sc.render.engine='CYCLES';sc.cycles.samples=SMP;sc.cycles.use_denoising=True;sc.render.film_transparent=True
sc.render.resolution_x=1080;sc.render.resolution_y=1920;sc.render.resolution_percentage=int(SC*100)
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
bpy.context.view_layer.update()
# label anchors: first hit along the camera ray, to be sure the named part is what is seen
dg=bpy.context.evaluated_depsgraph_get();BV={n:BVHTree.FromObject(o,dg) for n,o in O.items()}
def seen(px,py):
    fr=cd.view_frame(scene=sc);x0=min(v.x for v in fr);x1=max(v.x for v in fr);y0=min(v.y for v in fr);y1=max(v.y for v in fr);z=fr[0].z
    d=(R@Vector((x0+(x1-x0)*px,y1-(y1-y0)*py,z))).normalized();b=None
    for n,t in BV.items():
        h=t.ray_cast(cam.location,d)
        if h[0] and (b is None or h[3]<b[0]):
            c=0
            if 'cart' in O[n].data.attributes:
                p=O[n].data.polygons[h[2]];c=O[n].data.attributes['cart'].data[p.vertices[0]].value
            b=(h[3],n,round(c,2))
    return b and b[1:]
sc.render.filepath=OUT;bpy.ops.render.render(write_still=True,scene=sc.name)
bpy.ops.wm.save_as_mainfile(filepath=SAVE,compress=True)
