import bpy,math,sys,json,os,time
from mathutils import Vector,Matrix,Euler
JOB,OUT=sys.argv[1],os.path.abspath(sys.argv[2]);SMP=int(sys.argv[3]);W,H=600,666
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def mat(n,c,r=.5,sss=0,coat=0,stub=False,metal=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal
    b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(1,.4,.25);b.inputs['Subsurface Scale'].default_value=.03;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.25
    if stub:   # beard shadow on the lower face, warm cheeks
        N=nt.nodes.new;L=nt.links.new;tc=N('ShaderNodeTexCoord');s=N('ShaderNodeSeparateXYZ');L(tc.outputs['Object'],s.inputs[0])
        a=N('ShaderNodeMapRange');a.inputs[1].default_value=-.06;a.inputs[2].default_value=-.20;a.interpolation_type='SMOOTHSTEP';L(s.outputs['Z'],a.inputs[0])
        y=N('ShaderNodeMapRange');y.inputs[1].default_value=.12;y.inputs[2].default_value=-.06;L(s.outputs['Y'],y.inputs[0])
        nz=N('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=90;L(tc.outputs['Object'],nz.inputs[0])
        k=N('ShaderNodeMath');k.operation='MULTIPLY';L(a.outputs[0],k.inputs[0]);L(y.outputs[0],k.inputs[1]);k2=N('ShaderNodeMath');k2.operation='MULTIPLY';L(k.outputs[0],k2.inputs[0]);L(nz.outputs[0],k2.inputs[1])
        mx=N('ShaderNodeMixRGB');L(k2.outputs[0],mx.inputs[0]);mx.inputs[1].default_value=(*c,1);mx.inputs[2].default_value=(.16,.10,.085,1);L(mx.outputs[0],b.inputs['Base Color'])
    return m
SK=(.52,.255,.155)
skin=mat('skin',SK,.42,.18,.15);face=mat('face',SK,.42,.18,.15,stub=True);navy=mat('navy',(.045,.075,.21),.75);navy2=mat('navy2',(.03,.05,.15),.8);trim=mat('trim',(.30,.42,.66),.7);cap=mat('cap',(.075,.095,.13),.85);capd=mat('capd',(.04,.05,.07),.9)
pant=mat('pant',(.025,.03,.05),.8);shoe=mat('shoe',(.012,.012,.016),.2,0,.6);hair=mat('hair',(.012,.009,.008),.7);white=mat('white',(.85,.85,.84),.15,0,.6);iris=mat('iris',(.075,.028,.012),.15,0,.8);blk=mat('blk',(.004,.004,.004),.1,0,1);lip=mat('lip',(.46,.17,.125),.55,.1,0);inner=mat('inner',(.06,.008,.008),.6);teeth=mat('teeth',(.8,.78,.72),.3);steth=mat('steth',(.02,.022,.03),.35,0,.4);steel=mat('steel',(.6,.62,.66),.25,0,0,False,1);green=mat('green',(.06,.42,.2),.5)
def E(n,loc=(0,0,0),par=None):
    o=bpy.data.objects.new(n,None);sc.collection.objects.link(o);o.location=loc;o.parent=par;return o
def mesh(n,V,F,m,par,loc=(0,0,0),sub=0):
    me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    o=bpy.data.objects.new(n,me);sc.collection.objects.link(o);o.parent=par;o.location=loc
    if sub: s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
    return o
R0=math.radians
def sup(n,r,m,par,loc=(0,0,0),e1=1.,e2=1.,fn=None,z0=-1,z1=1,N=48,M=64):
    g=lambda v,e:math.copysign(abs(v)**e,v);V=[];F=[]
    for i in range(N+1):
        a=math.asin(z0)+(math.asin(z1)-math.asin(z0))*i/N
        for j in range(M):
            b=2*math.pi*j/M;p=[r[0]*g(math.cos(a),e1)*g(math.cos(b),e2),r[1]*g(math.cos(a),e1)*g(math.sin(b),e2),r[2]*g(math.sin(a),e1)];V.append(fn(p) if fn else p)
    for i in range(N):
        for j in range(M): F.append((i*M+j,i*M+(j+1)%M,(i+1)*M+(j+1)%M,(i+1)*M+j))
    return mesh(n,V,F,m,par,loc)
def lathe(n,prof,m,par,loc=(0,0,0),sy=1.,M=56):
    V=[(r*math.cos(2*math.pi*j/M),r*sy*math.sin(2*math.pi*j/M),z) for r,z in prof for j in range(M)];F=[(i*M+j,i*M+(j+1)%M,(i+1)*M+(j+1)%M,(i+1)*M+j) for i in range(len(prof)-1) for j in range(M)]
    return mesh(n,V,F,m,par,loc,1)
def tube(n,pts,r,m,par,loc=(0,0,0),rad=None,cyc=False):
    cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=5;cu.resolution_u=10;cu.use_fill_caps=True;s=cu.splines.new('NURBS');s.points.add(len(pts)-1);s.order_u=min(4,len(pts));s.use_endpoint_u=not cyc;s.use_cyclic_u=cyc
    for i,p in enumerate(pts): s.points[i].co=(*p,1);s.points[i].radius=rad[i] if rad else 1
    cu.materials.append(m);o=bpy.data.objects.new(n,cu);sc.collection.objects.link(o);o.parent=par;o.location=loc;return o
root=E('root');body=E('body',(0,0,.42),root)
# legs
LEG={}
for s,x in(('L',.115),('R',-.115)):
    h=E('hip'+s,(x,0,.44),root);lathe('thigh'+s,[(.0,.03),(.092,.02),(.088,-.10),(.080,-.20),(.0,-.205)],pant,h);k=E('knee'+s,(0,0,-.19),h)
    sup('kn'+s,(.081,.081,.08),pant,k);lathe('shin'+s,[(.0,.02),(.081,0),(.076,-.10),(.078,-.17),(.0,-.175)],pant,k);f=E('ankle'+s,(0,0,-.18),k);sup('shoe'+s,(.088,.14,.062),shoe,f,(0,-.045,-.005),.8,.9);LEG[s]=(h,k,f)
# tunic (body origin z .42)
lathe('tunic',[(.0,-.06),(.262,-.062),(.268,-.05),(.262,.05),(.245,.18),(.238,.30),(.240,.40),(.225,.48),(.175,.535),(.105,.562),(.07,.57)],navy,body,sy=.72)
lathe('hem',[(.266,-.066),(.274,-.058),(.273,-.035),(.265,-.030)],navy2,body,sy=.72)
sup('neck',(.082,.078,.12),skin,body,(0,0,.60))
def fy(x,z):   # front surface of the tunic
    P=[(-.05,.268),(.05,.262),(.18,.245),(.30,.238),(.40,.240),(.48,.225),(.535,.175),(.562,.105),(.6,.07)]
    for (a,ra),(b,rb) in zip(P,P[1:]):
        if a<=z<=b: r=ra+(rb-ra)*(z-a)/(b-a);break
    else: r=.07
    return -.72*math.sqrt(max(0,r*r-x*x))
sup('chest',(.066,.020,.105),skin,body,(0,-.122,.515),1,1).rotation_euler=(R0(-42),0,0)
for s in(1,-1): tube('v%d'%s,[(s*x,fy(x,z)-.004,z) for x,z in((.105,.553),(.085,.525),(.055,.475),(.02,.42),(0,.395))],.013,trim,body)
tube('st1',[(s,fy(s,z)-.014,z) for s,z in((-.115,.55),(-.125,.50),(-.115,.42),(-.085,.34),(-.04,.29),(.0,.275),(.04,.29),(.085,.34),(.115,.42),(.125,.50),(.115,.55))],.0095,steth,body)
tube('st2',[(0,fy(0,.275)-.016,.277),(-.005,fy(0,.24)-.018,.24),(-.03,fy(.03,.20)-.018,.205)],.0095,steth,body)
d=sup('disc',(.036,.012,.036),steel,body,(-.035,fy(.035,.185)-.018,.180),1,1)
bx=.125;sup('pocket',(.052,.006,.05),navy2,body,(bx,fy(bx,.30)-.002,.30),.25,.25).rotation_euler=(0,0,math.radians(33));sup('tag',(.040,.006,.010),green,body,(bx,fy(bx,.355)-.004,.352),.3,.3).rotation_euler=(0,0,math.radians(33))
# head: origin at the base of the skull
head=E('head',(0,0,.66),body)
def shp(p):
    x,y,z=p;t=z/.36;w=1+.05*math.exp(-((t+.35)/.35)**2)-.05*max(0,-t-.35);return (x*w,y*(1+.03*math.exp(-((t+.5)/.3)**2)),z)
HC=(0,0,.30);sup('skull',(.300,.275,.36),face,head,HC,.80,.92,shp)
def hy(x,z,o=0):     # front of the face at x, z (head space)
    zz=(z-.30)/.36;c=max(0,1-abs(zz)**(2/.80))**(.80/2);xx=min(.999,abs(x)/(.300*c*(1+.05*math.exp(-((zz+.35)/.35)**2)-.05*max(0,-zz-.35))));return -.275*(1+.03*math.exp(-((zz+.5)/.3)**2))*c*(1-xx**(2/.92))**(.92/2)-o
sup('cap',(.316,.292,.262),cap,head,(0,.012,.476),.72,.92,None,-.06,1);sup('band',(.3215,.2975,.20),capd,head,(0,.012,.480),.45,.92,None,-.13,.0)
tube('seam',[(.0+.05*math.sin(a),.008-.300*math.cos(a)**.8 if a<1.5 else .008,.470+.256*math.sin(a)**.72) for a in(.06,.3,.6,.9,1.2,1.5)],.004,capd,head)
for s in(1,-1):
    sup('ear%d'%s,(.034,.055,.075),skin,head,(s*.305,.03,.29),1,1);sup('earin%d'%s,(.012,.03,.045),lip,head,(s*.328,.012,.292));sup('hair%d'%s,(.03,.09,.075),hair,head,(s*.283,.04,.375),.8,.8)
LID=[];PUP=[]
for s in(1,-1):
    ex,ez=s*.108,.315;ey=hy(ex,ez);e=E('eye%d'%s,(ex,ey+.030,ez),head)
    sup('ball%d'%s,(.056,.045,.040),white,e);p=E('pup%d'%s,(0,0,0),e);sup('iris%d'%s,(.0255,.010,.0255),iris,p,(-s*.004,-.0405,0));sup('pu%d'%s,(.0135,.006,.0135),blk,p,(-s*.004,-.0485,0));sup('hl%d'%s,(.0055,.003,.0055),white,p,(.006,-.0535,.010));PUP.append(p)
    l=E('lid%d'%s,(0,0,0),e);sup('lidm%d'%s,(.062,.052,.047),skin,l,(0,0,0),1,1,None,0,1);LID.append(l)
    tube('lash%d'%s,[(x,-.045*math.sqrt(max(.02,1-(x/.062)**2))-.006,.002) for x in(-.055,-.03,0,.03,.055)],.0045,hair,l)
    tube('under%d'%s,[(ex+x,hy(ex+x,z)-.001,z) for x,z in((-.045,.268),(0,.258),(.045,.268))],.0035,lip,head).data.materials[0]=skin
BROW=[]
for s in(1,-1):
    o=E('brow%d'%s,(0,0,0),head);tube('b%d'%s,[(s*x,hy(x,z)-.006,z) for x,z in((.038,.386),(.075,.397),(.115,.401),(.155,.392),(.185,.372))],.0175,hair,o,rad=[.8,1.1,1.1,.9,.45]);BROW.append(o)
sup('nb',(.030,.040,.085),skin,head,(0,hy(0,.285)+.004,.285));sup('nt',(.046,.046,.038),skin,head,(0,hy(0,.222)-.022,.222))
for s in(1,-1): sup('nw%d'%s,(.026,.030,.024),skin,head,(s*.038,hy(.04,.215)-.006,.214));sup('nh%d'%s,(.010,.010,.006),inner,head,(s*.020,hy(0,.2)-.030,.193));tube('fold%d'%s,[(s*x,hy(x,z)-.0005,z) for x,z in((.062,.215),(.085,.180),(.098,.140))],.0032,lip,head)
mz=.118;mo=E('mouth',(0,hy(0,mz)-.001,mz),head)
def ring(n,rx,rz,r,m,par,half=0):
    pts=[]
    for i in range(16): a=2*math.pi*i/16;x=rx*math.cos(a);pts.append((x,(hy(x,mz)-hy(0,mz)),rz*math.sin(a)))
    return tube(n,pts,r,m,par,(0,0,0),None,True)
sup('minner',(.062,.020,.040),inner,mo,(0,.008,0));tt=sup('teeth',(.042,.006,.012),teeth,mo,(0,-.011,.024),.4,.6);ring('lips',.066,.044,.0125,lip,mo)
closed=E('mclosed',(0,hy(0,mz)-.001,mz),head);tube('lc1',[(x,hy(x,mz)-hy(0,mz)-.004,z) for x,z in((-.070,.004),(-.035,.012),(0,.007),(.035,.012),(.070,.004))],.0115,lip,closed,rad=[.4,1,1,1,.4]);tube('lc2',[(x,hy(x,mz-.02)-hy(0,mz)-.004,z) for x,z in((-.055,-.010),(0,-.018),(.055,-.010))],.0125,lip,closed,rad=[.4,1.1,.4]);tube('lc3',[(x,hy(x,mz)-hy(0,mz)-.013,z) for x,z in((-.072,.003),(-.03,-.002),(0,-.004),(.03,-.002),(.072,.003))],.0035,inner,closed)
# arms: +x is the picture's right when facing the camera
ARM={}
for s,x in(('L',1),('R',-1)):
    sh=E('sh'+s,(x*.215,0,.475),body);sup('shm'+s,(.088,.088,.085),navy,sh);lathe('slv'+s,[(.086,.01),(.090,-.06),(.095,-.145),(.090,-.15),(.055,-.145)],navy,sh);lathe('ua'+s,[(.055,-.10),(.054,-.19)],skin,sh)
    el=E('el'+s,(0,0,-.19),sh);sup('elm'+s,(.056,.056,.056),skin,el);lathe('fa'+s,[(.055,0),(.054,-.07),(.045,-.16),(.042,-.17)],skin,el);wr=E('wr'+s,(0,0,-.175),el)
    sup('palm'+s,(.052,.034,.056),skin,wr,(0,0,-.04),.8,.8);tube('th'+s,[(-x*.030,-.015,-.015),(-x*.062,-.028,-.040),(-x*.066,-.030,-.070)],.0175,skin,wr)
    fist=E('fist'+s,(0,0,0),wr);op=E('open'+s,(0,0,0),wr);ix=E('ix'+s,(0,0,0),wr)
    for i in range(4):
        fx=-.036+.024*i
        tube(f'fo{i}{s}',[(fx,0,-.075),(fx*1.15,-.004,-.105),(fx*1.25,-.010,-.135-(.012 if i in(1,2) else 0))],.0150,skin,op)
        tube(f'ff{i}{s}',[(fx,.0,-.075),(fx,-.012,-.100),(fx,-.040,-.098),(fx,-.046,-.072)],.0155,skin,fist)
    fx=.036*(-x);tube('ixf'+s,[(fx,0,-.070),(fx,-.004,-.10),(fx,-.004,-.135),(fx,-.004,-.170),(fx,-.004,-.176)],.0185,skin,ix,rad=[1,1,1,.95,.5])
    ARM[s]=(sh,el,wr,fist,op,ix)
def show(e,v):
    k=1. if v else 1e-4;e.scale=(k,k,k)
R=math.radians
def pose(p):
    root.rotation_euler=(0,0,R(p['yaw']));w=p['walk'];ph=p['ph']
    for s,o in(('L',0),('R',math.pi)):
        h,k,f=LEG[s];sw=math.sin(ph+o);h.rotation_euler=(R(-32*sw*w),0,0);kn=max(0,math.sin(ph+o+math.pi/2+math.pi*.0))*0+max(0,math.cos(ph+o))
        k.rotation_euler=(R(48*kn*w),0,0);f.rotation_euler=(R((32*sw-48*kn)*w*.55),0,0)
    body.location=(0,0,.42+abs(math.cos(ph))*.022*w+p['br']);body.rotation_euler=(R(4*w+p['lean']),R(2.5*math.sin(ph)*w+p['tilt']),R(6*math.sin(ph)*w))
    root.location=(0,0,-.018*w*abs(math.sin(ph)))
    head.rotation_euler=(R(p['hp']),R(p['hr']),R(p['hy']))
    for s,o in(('L',math.pi),('R',0)):
        a=p['arm'+s];sh,el,wr,fi,op,ix=ARM[s];sg=1 if s=='L' else -1;sw=math.sin(ph+o)*w*(1-a['on'])
        # out: raise sideways, fwd: raise forward, el: elbow bend (forward), tw: twist about the upper arm
        sh.rotation_euler=Euler((R(-a['fwd']+28*sw),R(-sg*a['out']),R(sg*a['tw'])),'ZXY') if False else Euler((R(-a['fwd']+28*sw),R(-sg*a['out']),0),'XYZ')
        el.rotation_euler=Euler((R(-a['el']-14*w),R(-sg*a['eo']),0),'XYZ');wr.rotation_euler=(R(a['wx']),R(sg*a['wy']),R(sg*a['wz']))
        show(fi,a['h']!='open');show(op,a['h']=='open');show(ix,a['h']=='point')
    m=p['m'];c=m<.07;show(closed,c);show(mo,not c);mo.scale=(p['mw'],1,max(.22,m)) if not c else (1e-4,)*3
    for l in LID: l.rotation_euler=(R(-18+103*p['bl']) if 0 else 0,0,0);l.scale=(1,1,1);l.rotation_euler=(R(-38+ -0+ 0),0,0) if 0 else (R(-46+112*p['bl']),0,0)
    for q in PUP: show(q,p['bl']<.55)
    for q in PUP: q.location.y=.012 if p['bl']>.1 else 0
    for q in PUP: q.rotation_euler=(R(p['ep']),0,R(p['ey']))
    for b in BROW: b.location=(0,0,p['bw']*.014)
# camera and light
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.type='ORTHO';cd.ortho_scale=2.06;cam.location=(0,-6,1.35);cam.rotation_euler=(Vector((0,0,.93))-cam.location).to_track_quat('-Z','Y').to_euler()
def area(loc,sz,e,c):
    l=bpy.data.lights.new('a','AREA');l.size=sz;l.energy=e;l.color=c;o=bpy.data.objects.new('a',l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
area((-2.2,-3.2,3.2),1.8,210,(1,.94,.86));area((2.8,-2.4,1.6),2.2,60,(.72,.84,1));area((2.2,2.6,2.6),1.2,230,(.55,.78,1));area((-2.4,2.2,2.2),1.2,120,(1,.85,.7))
w=bpy.data.worlds.new('w');w.use_nodes=True;sc.world=w;w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.42,.52,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
sc.render.engine='CYCLES';sc.cycles.samples=SMP;sc.cycles.use_denoising=True;sc.cycles.max_bounces=4;sc.cycles.adaptive_threshold=.05;sc.render.film_transparent=True;sc.render.use_persistent_data=True
sc.render.resolution_x,sc.render.resolution_y=W,H;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.35
os.makedirs(OUT,exist_ok=True)
dg=bpy.context.evaluated_depsgraph_get()
for o in [o for o in sc.objects if o.type in('CURVE','MESH')]:
    if o.type=='MESH' and not o.modifiers: continue
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));n=bpy.data.objects.new(o.name+'_m',me);sc.collection.objects.link(n);n.parent=o.parent;n.location=o.location;n.rotation_euler=o.rotation_euler;bpy.data.objects.remove(o)
    dg=bpy.context.evaluated_depsgraph_get()
sc.cycles.caustics_reflective=sc.cycles.caustics_refractive=False;sc.cycles.denoising_input_passes=os.environ.get('DP','RGB_ALBEDO_NORMAL');sc.cycles.denoising_quality=os.environ.get('DQ','HIGH')
sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('TH','4'))
for name,p in json.load(open(JOB)):
    f=f'{OUT}/{name}.png'
    if os.path.exists(f): continue
    t=time.time();pose(p);sc.render.filepath=f[:-4]+'.tmp.png';bpy.ops.render.render(write_still=True);os.rename(f[:-4]+'.tmp.png',f);print('T',name,round(time.time()-t,2),flush=True)
