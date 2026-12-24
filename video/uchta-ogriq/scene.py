"""Blender (bpy) саҳнаси. SHOT=a|b|c python scene.py PASS OUTDIR STL_DIR [start end step scale]
PASS: bones | nerve | nerve_vis | skin | muscle
SHOT: a = бел + сиятика (300 кадр), b = бел мушаклари (180), c = сон бўғими (210)"""
import bpy, sys, os, json, math, re
import numpy as np
from mathutils import Vector
PASS, OUT, STL = sys.argv[1:4]
SHOT = os.environ.get('SHOT', 'a')
a = sys.argv[4:]
START, END, STEP = (int(a[0]), int(a[1]), int(a[2])) if a else (0, 299, 1)
SCALE = int(a[3]) if len(a) > 3 else 100
FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
S = 0.01  # mm -> BU

def load(i):
    b = open(f'{STL}/{i}.stl', 'rb').read()
    n = int.from_bytes(b[80:84], 'little')
    t = np.frombuffer(b[84:84+50*n], dtype=np.dtype([('f', '<12f4'), ('x', '<u2')]))['f'][:, 3:].reshape(-1, 3)
    v, inv = np.unique(np.round(t, 3), axis=0, return_inverse=True)
    f = inv.reshape(-1, 3)
    ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
    return v, f[ok]

def mesh(name, v, f, mat, col=None):
    m = bpy.data.meshes.new(name)
    m.from_pydata((v*S).tolist(), [], f.tolist())
    m.polygons.foreach_set('use_smooth', [True]*len(m.polygons))
    if col is not None:
        at = m.attributes.new('u', 'FLOAT', 'POINT'); at.data.foreach_set('value', col)
    m.update()
    o = bpy.data.objects.new(name, m); o.data.materials.append(mat); sc.collection.objects.link(o)
    return o

def principled(name, rgb, rough, sss=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*rgb, 1); p.inputs['Roughness'].default_value = rough
    p.inputs['Subsurface Weight'].default_value = sss; p.inputs['Subsurface Scale'].default_value = .03
    return m

def data_mat(name, use_u):
    """emission: R = u (нерв бўйлаб масофа), G = facing"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    N = nt.nodes.new; L = nt.links.new
    o, e, c, lw = N('ShaderNodeOutputMaterial'), N('ShaderNodeEmission'), N('ShaderNodeCombineColor'), N('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = .5
    if use_u:
        at = N('ShaderNodeAttribute'); at.attribute_name = 'u'; L(at.outputs['Fac'], c.inputs[0])
    L(lw.outputs['Facing'], c.inputs[1]); L(c.outputs[0], e.inputs[0]); L(e.outputs[0], o.inputs[0])
    return m

# ---------- нерв йўллари (ўнг оёқ, мм) ----------
TRUNK = [(-50,-38,893),(-62,-22,868),(-78,-10,835),(-90,-8,795),(-90,-14,740),(-86,-22,650),(-82,-24,560),(-79,-22,480)]
TIB = [(-79,-22,480),(-78,-20,430),(-79,-20,385),(-80,-26,320),(-77,-28,230),(-66,-26,140),(-53,-30,80),(-52,-45,45),(-62,-75,18),(-78,-120,8),(-92,-175,-3)]
PER = [(-79,-22,480),(-98,-24,435),(-117,-30,398),(-130,-45,372),(-126,-68,340),(-114,-84,270),(-100,-92,180),(-86,-98,90),(-86,-116,62),(-92,-150,40),(-97,-190,16)]
ROOTS = [[(-14,-62,952),(-32,-58,932),(-44,-46,910),(-50,-38,893)],
         [(-14,-54,925),(-30,-50,912),(-42,-43,902),(-50,-38,893)],
         [(-15,-40,890),(-28,-38,886),(-40,-36,888),(-50,-38,893)],
         [(-14,-26,868),(-28,-28,872),(-40,-32,882),(-50,-38,893)]]
def spline(P, n=160):
    P = np.array(P, float); Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]])
    out = []
    for i in range(1, len(Q)-2):
        t = np.linspace(0, 1, n//(len(P)-1), endpoint=False)[:, None]
        p0, p1, p2, p3 = Q[i-1:i+3]
        out.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t**2+(-p0+3*p1-3*p2+p3)*t**3))
    c = np.vstack(out+[P[-1:]])
    from scipy.ndimage import gaussian_filter1d
    k = gaussian_filter1d(c, len(c)*.018, axis=0, mode='nearest'); w = np.clip(np.minimum(np.arange(len(c)), np.arange(len(c))[::-1])/(len(c)*.05), 0, 1)[:, None]
    return c*(1-w)+k*w
def length(c): return np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
TOTAL = 60+length(spline(TRUNK))[-1]+length(spline(TIB))[-1]
def tube(c, r0, r1, u0, mat, k=14):
    l = length(c); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    up = np.array([1., 0, 0]); n1 = np.cross(T, up); n1 /= np.linalg.norm(n1, axis=1)[:, None]; n2 = np.cross(T, n1)
    r = np.linspace(r0, r1, len(c)); th = np.arange(k)*2*np.pi/k
    v = (c[:, None]+r[:, None, None]*(np.cos(th)[None, :, None]*n1[:, None]+np.sin(th)[None, :, None]*n2[:, None])).reshape(-1, 3)
    f = [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(len(c)-1) for j in range(k)]
    u = np.repeat((u0+l)/TOTAL, k)
    mesh('nerve', v, np.array(f), mat, u.astype('f4'))

# ---------- камера ----------
def ease(x): x = min(max(x, 0), 1); return x*x*x*(x*(6*x-15)+10)
def mix(p, q, t): return p+(q-p)*t
def campose_a(f):
    t = f/FPS
    e = ease((t-1.9)/2.3)
    az = mix(62, 24, ease(t/3.4)) - 40*ease((t-2.6)/6.8)    # даража, 0 = орқадан
    # узоқ план: чап томонда ёрлиқларга жой
    tz, dist, shift = mix(945, 528, e), mix(1000, 3300, e), mix(-.02, -.12, e)
    dist -= 40*t/10
    return az, tz, dist, shift, -25
B_END = (-6, 757, 2490, -.12, -25); C_END = (194, 668, 2085, -.12, 62)
def campose(f):
    if SHOT == 'a': return campose_a(f)
    t = f/FPS
    if SHOT == 'b': p, q, e = campose_a(165), B_END, 1-(1-min(t/5.6, 1))**3 if t > .0 else 0
    else: p, q, e = B_END, C_END, .82*ease(t/2.6)+.18*ease(t/6.6)
    if SHOT == 'b': e = .85*ease(t/2.4)+.15*ease(t/5.8)
    return tuple(mix(x, y, e) for x, y in zip(p, q))
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36; cam.lens = 72; cam.clip_end = 1000
piv = Vector((-25*S, -60*S, 0))
def setcam(f):
    az, tz, d, sh, px = campose(f); r = math.radians(az)
    # ўнг томон = -x
    tgt = Vector((px*S, piv.y, tz*S))
    co.location = tgt+Vector((-math.sin(r)*d*S, math.cos(r)*d*S, d*S*.06))
    co.rotation_euler = (tgt-co.location).to_track_quat('-Z', 'Y').to_euler()
    cam.shift_x = sh; cam.shift_y = .03

# ---------- саҳна ----------
parts = [l.rstrip('\n').split('\t') for l in open(HERE+'/parts.txt')]
SKIPR = ['first','second','third','fourth','fifth','sixth','seventh']
if PASS in ('bones', 'nerve_vis'):
    bone = principled('bone', (.80, .74, .62), .48, 0); disc = principled('disc', (.30, .52, .78), .35, 0)
    for i, n in parts:
        if n == 'skin' or (n.endswith('rib') and n.split()[1] in SKIPR): continue
        o = mesh(n, *load(i), disc if 'disk' in n else bone)
        if PASS == 'nerve_vis': o.is_holdout = True
if PASS.startswith('nerve'):
    m = data_mat('n', True)
    for r in ROOTS:
        c = spline(r, 60); tube(c, 2.6, 3.4, 60-length(c)[-1], m)
    t = spline(TRUNK); tube(t, 6.4, 6.0, 60, m); u1 = 60+length(t)[-1]
    tube(spline(TIB, 300), 5.4, 3.4, u1, m); tube(spline(PER, 300), 4.6, 3.2, u1, m)
if PASS == 'muscle':
    for i in ('FMA22740', 'FMA22741', 'FMA22751', 'FMA22753', 'FMA22878', 'FMA22879'): mesh(i, *load(i), data_mat('m', False))
if PASS == 'skin':
    v, f = load('FMA7163')
    keep = (np.abs(v[:, 0]) < np.where(v[:, 2] > 900, 152, np.where(v[:, 2] > 640, 174, 400))) & (v[:, 2] < 1200)
    keep &= ~((np.abs(v[:, 0]) < 60) & (v[:, 1] < -95) & (v[:, 2] > 690) & (v[:, 2] < 900))
    f = f[keep[f].all(1)]
    mesh('skin', v, f, data_mat('s', False))

sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'
cy.samples = 12 if PASS == 'bones' else 6
cy.use_denoising = PASS == 'bones'; cy.denoising_quality = 'FAST'; cy.denoising_prefilter = 'NONE'
cy.use_adaptive_sampling = False; cy.max_bounces = 2; cy.diffuse_bounces = 1; cy.glossy_bounces = 1
sc.render.use_persistent_data = True; sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, SCALE
sc.render.threads_mode = 'FIXED'; sc.render.threads = 4
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.render.image_settings.color_depth = '16'; sc.render.image_settings.compression = 15
sc.view_settings.view_transform = 'Standard' if PASS == 'bones' else 'Raw'
if PASS == 'bones':
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.10, .18, .36, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
    rig = bpy.data.objects.new('rig', None); sc.collection.objects.link(rig)
    # чироқлар камера билан айланади: доим бир хил ёруғлик
    for nm, pos, col, e, size in [('key', (-9, 13, 19), (1, .88, .70), 4200, 5), ('fill', (12, 12, 5), (.75, .84, 1), 900, 8), ('rimL', (10, -11, 13), (.25, .5, 1), 1800, 3), ('rimR', (-12, -9, 8), (.3, .55, 1), 1300, 3)]:
        ld = bpy.data.lights.new(nm, 'AREA'); ld.energy = e; ld.color = col; ld.size = size
        lo = bpy.data.objects.new(nm, ld); sc.collection.objects.link(lo); lo.parent = rig; lo.location = pos
        lo.rotation_euler = (Vector((0, 0, -1.5))-Vector(pos)).to_track_quat('-Z', 'Y').to_euler()

from bpy_extras.object_utils import world_to_camera_view as w2c
ANCH = dict(l5=(-8,-40,930), bel=(-14,-45,925), dumba=(-78,-10,835), son=(-86,-22,650), boldir=(-80,-26,300), panja=(-86,-135,30), groin=(0,-90,745), hip=(88,-75,818), chov=(70,-110,800), sonold=(98,-105,620), tizza=(83,-112,420), tizzaR=(-83,-60,420), tizzaL=(83,-60,420), mL=(38,-10,1000), mR=(-38,-10,1000), top=(0,-60,1190), topfade=(0,-60,1060))
os.makedirs(OUT, exist_ok=True); track = {}
for f in (range(START, END+1, STEP)):
    setcam(f); 
    if PASS == 'bones': rig.location = (campose(f)[4]*S, piv.y, campose(f)[1]*S); rig.rotation_euler[2] = math.radians(campose(f)[0])
    bpy.context.view_layer.update()
    track[f] = {k: [(q := w2c(sc, co, Vector(p)*S)).x*1080, (1-q.y)*1920] for k, p in ANCH.items()}
    p = f'{OUT}/{f:04d}.png'
    if os.path.exists(p) and len(a) < 4: continue
    sc.render.filepath = p; bpy.ops.render.render(write_still=True)
if PASS in ('nerve', 'skin'): json.dump(track, open(OUT+'/track.json', 'w'))
