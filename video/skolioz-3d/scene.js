import * as THREE from 'three';
const $ = i => document.getElementById(i), S = window.SPINE, VO = location.hash.startsWith('#vo') ? await (await fetch(location.hash.slice(1) + '.json')).json() : null, RENDER = !!VO || location.hash === '#render';   // #render: 30 s film, #vo: narrated version timed by vo.json
if (RENDER) document.documentElement.classList.add('render');
const V3 = (...a) => new THREE.Vector3(...a), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t;
const canvas = $('c'), gl = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: RENDER });
gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.05;
gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(32, 1, 1, 4000);
scene.fog = new THREE.FogExp2(0x2a0705, 0);

/* ---------- curvature field: 64 samples along the spine, shared by shaders and camera ---------- */
const N = 64, Y0 = -190, Y1 = 430, names = Object.keys(S.centres), ctr = names.map(k => S.centres[k]).reverse(); // bottom -> top
const lerpC = (y, j) => { if (y <= ctr[0][1]) return ctr[0][j]; for (let i = 1; i < ctr.length; i++) if (y <= ctr[i][1]) { const a = ctr[i - 1], b = ctr[i]; return mix(a[j], b[j], (y - a[1]) / (b[1] - a[1])); } return ctr.at(-1)[j]; };
const U = { uA: { value: Array.from({ length: N }, () => new THREE.Vector4()) }, uB: { value: Array.from({ length: N }, () => new THREE.Vector4()) }, uOpen: { value: 0 }, uE: { value: V3() } };
const bump = (y, c, w) => Math.exp(-(((y - c) / w) ** 2)), dbump = (y, c, w) => -2 * (y - c) / w / w * bump(y, c, w);
const CURVES = [[-33, 103, 64], [19, -58, 50], [8, 262, 44]];   // main thoracic to the patient's right, two compensatory
function setCurve(k) {
  let x = 0, y = Y0; const st = (Y1 - Y0) / (N - 1), th = Y => Math.atan(k * CURVES.reduce((s, c) => s + c[0] * dbump(Y, c[1], c[2]), 0)) * ss(-185, -135, Y);
  for (let i = 0; i < N; i++) {
    const Y = Y0 + i * st, t = th(Y);
    if (i) { const m = th(Y - st / 2); x += Math.sin(m) * st; y += Math.cos(m) * st; }
    U.uA.value[i].set(x, y, t, k * CURVES.reduce((s, c) => s + c[0] * bump(Y, c[1], c[2]), 0) * .0115);
    U.uB.value[i].set(lerpC(Y, 0), Y, lerpC(Y, 2), 0);
  }
}
const at = (ref) => { const f = clamp((ref - Y0) / (Y1 - Y0)) * (N - 1), i = Math.min(N - 2, f | 0), t = f - i; return [U.uA.value[i].clone().lerp(U.uA.value[i + 1], t), U.uB.value[i].clone().lerp(U.uB.value[i + 1], t)]; };
function rot(v, a) { const c = Math.cos(a.w), s = Math.sin(a.w), x = c * v.x + s * v.z, z = -s * v.x + c * v.z, C = Math.cos(a.z), D = Math.sin(a.z); return V3(C * x + D * v.y, -D * x + C * v.y, z); }
function deform(p, ref) { const [a, b] = at(ref); const q = rot(V3(p.x - b.x, p.y - b.y, p.z - b.z), a); return V3(q.x + b.x + a.x, q.y + a.y, q.z + b.z); }
const GL_FIELD = `attribute float aRef; uniform vec4 uA[${N}]; uniform vec4 uB[${N}]; varying vec3 vObj;
vec4 fA; vec4 fB; void field(){ float f=clamp((aRef-(${Y0}.))/${Y1 - Y0}.,0.,1.)*${N - 1}.; int i=int(min(f,${N - 2}.)); float t=f-float(i); fA=mix(uA[i],uA[i+1],t); fB=mix(uB[i],uB[i+1],t);}
vec3 frot(vec3 v){ float c=cos(fA.w),s=sin(fA.w); v=vec3(c*v.x+s*v.z,v.y,-s*v.x+c*v.z); c=cos(fA.z); s=sin(fA.z); return vec3(c*v.x+s*v.y,-s*v.x+c*v.y,v.z);}
`;
const NOISE = `varying vec3 vObj; varying float vAO; uniform float uOpen; uniform vec3 uE;
float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float ns(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fb(vec3 p){return ns(p)*.55+ns(p*2.1)*.28+ns(p*4.3)*.17;}
vec3 bumpN(vec3 n,vec3 vp,float h){vec3 dx=dFdx(vp),dy=dFdy(vp);vec3 r1=cross(dy,n),r2=cross(n,dx);float d=dot(dx,r1);vec3 g=sign(d)*(dFdx(h)*r1+dFdy(h)*r2);return normalize(abs(d)*n-g);}
`;
/* mat: hook the field into a stock material. col: GLSL that edits diffuseColor; h: GLSL height expression in mm */
function hook(m, col, h, cut) {
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U);
    s.vertexShader = GL_FIELD + 'attribute float aAO; varying float vAO;\n' + s.vertexShader
      .replace('#include <beginnormal_vertex>', 'field(); vec3 objectNormal = frot(normal);')
      .replace('#include <begin_vertex>', 'field(); vObj=position; vAO=aAO; vec3 transformed = frot(position-fB.xyz)+vec3(fB.x+fA.x,fA.y,fB.z);');
    s.fragmentShader = NOISE + s.fragmentShader
      .replace('#include <color_fragment>', (cut ? 'float cd=length(vObj-uE)+(fb(vObj*1.3)-.5)*3.*min(1.,uOpen*.3)-uOpen; if(cd<0.) discard;\n' : '') + col)
      .replace('#include <normal_fragment_maps>', h ? `normal = bumpN(normal,-vViewPosition,${h});` : '');
  };
  m.customProgramCacheKey = () => col + h + cut; return m;
}
const BONE = `float ao=vAO; float big=fb(vObj*.11), fine=fb(vObj*.9); float pit=smoothstep(.60,.74,ns(vObj*1.9)*.6+ns(vObj*4.1)*.4);
vec3 b=mix(vec3(.70,.55,.38),vec3(.86,.77,.62),smoothstep(.25,.7,big*.6+fine*.4)); b=mix(b,vec3(.42,.24,.15),pit*.42);
b*=mix(vec3(.30,.13,.09),vec3(1.),smoothstep(.12,.78,ao)); diffuseColor.rgb=b;`;
const mk = (o) => new THREE.MeshPhysicalMaterial({ side: THREE.DoubleSide, ...o });
const bone = hook(mk({ roughness: .62, clearcoat: .18, clearcoatRoughness: .45 }), BONE, '(fb(vObj*.9)*.5+fb(vObj*2.6)*.22)', false);
const hero = hook(mk({ roughness: .62, clearcoat: .18, clearcoatRoughness: .45 }), BONE + 'if(uOpen>0.) diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.45,.07,.04),smoothstep(1.6,0.,cd)*.85);', '(fb(vObj*.9)*.5+fb(vObj*2.6)*.22)', true);
const disc = hook(mk({ roughness: .48, clearcoat: .3, clearcoatRoughness: .4 }), 'float ao=vAO; float r=.5+.5*sin(vObj.y*3.+fb(vObj*.3)*4.); diffuseColor.rgb=mix(vec3(.36,.45,.49),vec3(.58,.65,.66),r*.3+fb(vObj*.4)*.6)*mix(vec3(.28,.18,.2),vec3(1.),smoothstep(.05,.6,ao));', 'fb(vObj*vec3(.35,1.3,.35))*.35', false);
const nerve = hook(mk({ roughness: .4, clearcoat: .4 }), 'diffuseColor.rgb=mix(vec3(.80,.52,.13),vec3(.95,.76,.34),fb(vObj*.6));', 'fb(vObj*vec3(1.6,.4,1.6))*.4', false);
const trab = hook(mk({ roughness: .55, clearcoat: .15, clearcoatRoughness: .4, envMapIntensity: .5, specularIntensity: .5 }), `float ao=smoothstep(.1,.85,vAO); diffuseColor.rgb=mix(vec3(.36,.045,.03),mix(vec3(.80,.52,.36),vec3(.92,.76,.58),fb(vObj*1.1)),ao);`, 'fb(vObj*3.2)*.09+fb(vObj*9.)*.02', false);
const ghost = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { ...U, uO: { value: 1 } },
  vertexShader: GL_FIELD + 'varying vec3 n; varying vec3 e; void main(){field(); if(aRef>-170.) fA.z*=.5; vec3 p=frot(position-fB.xyz)+vec3(fB.x+fA.x,fA.y,fB.z); vObj=position; vec4 mv=modelViewMatrix*vec4(p,1.); n=normalMatrix*frot(normal); e=-mv.xyz; gl_Position=projectionMatrix*mv;}',
  fragmentShader: 'varying vec3 n; varying vec3 e; uniform float uO; void main(){float f=1.-abs(dot(normalize(n),normalize(e))); gl_FragColor=vec4(vec3(.70,.86,.80),(.035+.42*pow(f,2.4))*uO);}' });
const depthM = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
depthM.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = GL_FIELD + s.vertexShader.replace('#include <begin_vertex>', 'field(); vObj=position; vec3 transformed = frot(position-fB.xyz)+vec3(fB.x+fA.x,fA.y,fB.z);'); };

const pre = new THREE.MeshBasicMaterial({ colorWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 2 });   // depth pre-pass: spongy bone overdraws heavily
pre.onBeforeCompile = depthM.onBeforeCompile;

/* ---------- meshes ---------- */
const raw = Uint8Array.from(atob(S.bin), c => c.charCodeAt(0)).buffer; S.bin = null;
const body = new THREE.Group(), ghosts = new THREE.Group(), inner = new THREE.Group(); scene.add(body, ghosts, inner);
const cy = k => S.centres[k][1], SAC = -175;
function add(g, m, group, shadow) { const o = new THREE.Mesh(g, m); o.frustumCulled = false; if (shadow) { o.castShadow = o.receiveShadow = true; o.customDepthMaterial = depthM; } group.add(o); return o; }
for (const p of S.parts) {
  const q = new Uint16Array(raw, p.p, p.v * 3), pos = new Float32Array(p.v * 3), ref = new Float32Array(p.v);
  for (let i = 0; i < pos.length; i++) pos[i] = p.lo[i % 3] + q[i] / 65535 * p.s[i % 3];
  let f = () => SAC;
  if (S.centres[p.n]) { const c = cy(p.n); f = () => c; }
  else if (p.k === 'trab') f = () => cy('T9');
  else if (p.k === 'disc') { const i = names.indexOf(p.n.slice(1)), a = names[i + 1] ? cy(names[i + 1]) : SAC, b = cy(names[i]); f = y => mix(a, b, clamp((y - p.lo[1]) / p.s[1])); }
  else if (/^R[RL]/.test(p.n)) { const c = cy('T' + p.n.slice(2)); f = () => c; }
  for (let i = 0; i < p.v; i++) ref[i] = f(pos[i * 3 + 1]);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(new Int8Array(raw, p.nr, p.v * 4), 4), 3, 0, true));
  g.setAttribute('aAO', new THREE.BufferAttribute(new Uint8Array(raw, p.a, p.v), 1, true));
  g.setAttribute('aRef', new THREE.BufferAttribute(ref, 1));
  g.setIndex(new THREE.BufferAttribute(new (p.w ? Uint32Array : Uint16Array)(raw, p.i, p.t * 3), 1));
  if (p.k === 'ghost') add(g, ghost, ghosts); else if (p.k === 'trab') { add(g, pre, inner).renderOrder = -1; add(g, trab, inner); }
  else add(g, p.k === 'disc' ? disc : p.n === 'T9' ? hero : bone, body, true);
}
/* cord and nerve roots, following the canal of every vertebra */
const tube = (pts, r, seg, rad = 10, taper) => { const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), seg, r, rad), n = g.attributes.position.count, P = g.attributes.position, cv = g.parameters.path, w = V3(), ref = new Float32Array(n); if (taper) for (let i = 0; i < n; i++) { const u = (i / (rad + 1) | 0) / seg, c = cv.getPointAt(u); w.fromBufferAttribute(P, i).sub(c).multiplyScalar(u > .999 ? 0 : 1 - .7 * u).add(c); P.setXYZ(i, w.x, w.y, w.z); }
  for (let i = 0; i < n; i++) ref[i] = g.attributes.position.getY(i); g.setAttribute('aRef', new THREE.BufferAttribute(ref, 1)); g.setAttribute('aAO', new THREE.BufferAttribute(new Float32Array(n).fill(1), 1)); add(g, nerve, body, true); };
const cz = names.map((k, i) => { const l = S.canal[k]; return V3(S.centres[k][0], S.centres[k][1], S.centres[k][2] + l); });
tube(cz, 4.6, 160, 14);
for (let i = 2; i < names.length - 1; i++) {
  const m = cz[i].clone().lerp(cz[i + 1], .5), w = i < 7 ? 1 : i < 19 ? .85 : 1.35;
  for (const s of [-1, 1]) tube([m.clone().add(V3(s * 2, 9, 0)), m.clone().add(V3(s * 9, 3, 0)), m.clone().add(V3(s * 17 * w, -3, 4)), m.clone().add(V3(s * 27 * w, -12, 9 * w)), m.clone().add(V3(s * 34 * w, -24, 11 * w))], i < 19 ? 1.6 : 2.3, 30, 8, true);
}
/* marrow cells drifting beside the flight path */
let seed = 5; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const h9 = V3(...S.centres.T9), path = new THREE.CatmullRomCurve3(S.path.map(p => V3(...p).add(h9)));
const prof = [[0, .035], [.05, .037], [.1, .055], [.14, .065], [.17, .05], [.18, 0]].map(p => new THREE.Vector2(...p));
const rbcG = new THREE.LatheGeometry([...prof.map(p => new THREE.Vector2(p.x, -p.y)), ...prof.slice(0, -1).reverse()], 20);
const rbc = new THREE.InstancedMesh(rbcG, new THREE.MeshPhysicalMaterial({ color: 0x8f120e, roughness: .5, clearcoat: .25, clearcoatRoughness: .4, side: THREE.DoubleSide }), 260);
const fat = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 20, 14), new THREE.MeshPhysicalMaterial({ color: 0xe0a24a, roughness: .25, clearcoat: .8, transparent: true, opacity: .8 }), 110);
const frame = u => { const p = path.getPointAt(u), t = path.getTangentAt(u), a = V3(0, 1, 0).cross(t).normalize(); return [p, a, t.clone().cross(a)]; };
const cells = Array.from({ length: 260 }, () => ({ u: rnd(), r: .55 + rnd() * .75, a: rnd() * 6.28, q: V3(rnd() - .5, rnd() - .5, rnd() - .5).normalize(), s: .7 + rnd() * .5, w: rnd() * 2 - 1 }));
const fats = Array.from({ length: 110 }, () => { const [p, a, b] = frame(.17 + rnd() * .83), g = rnd() * 6.28, r = 1.75 + rnd() * .8; return [p.addScaledVector(a, Math.cos(g) * r).addScaledVector(b, Math.sin(g) * r), .22 + rnd() * .26]; });
rbc.frustumCulled = fat.frustumCulled = false; inner.add(rbc, fat);

/* ---------- light ---------- */
const env = new THREE.Scene(); env.background = new THREE.Color(0x1d2b2a);
const panel = (c, i, p, w, h) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: THREE.DoubleSide })); m.position.set(...p); m.lookAt(0, 0, 0); env.add(m); };
panel(0xfff1dc, 9, [-6, 7, 6], 6, 5); panel(0xbfe0dc, 5, [8, 2, -3], 4, 8); panel(0xffd2b0, 3, [3, -7, 5], 7, 4); panel(0xd9ecea, 5, [-6, 3, -7], 5, 6);
scene.environment = new THREE.PMREMGenerator(gl).fromScene(env, .04).texture;
const key = new THREE.DirectionalLight(0xfff0da, 2.6), rim = new THREE.DirectionalLight(0xa9d8d2, 1.6), lamp = new THREE.PointLight(0xffc79c, 0, 0, 1.1);
key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0006; key.shadow.normalBias = .6; scene.add(key, key.target, rim, rim.target, lamp);

/* ---------- Cobb angle lines ---------- */
const lm = new THREE.MeshBasicMaterial({ color: 0xe2745c, transparent: true, depthTest: false, fog: false }), lines = [0, 1].map(() => { const m = new THREE.Mesh(new THREE.CylinderGeometry(.9, .9, 1, 8), lm); m.renderOrder = 9; scene.add(m); return m; });
function cobb() {
  let lo = [9], hi = [-9]; for (const k of names) { if (k[0] === 'C') continue; const y = cy(k), t = at(y)[0].z; if (y > 60 - 90 && y < 230) { if (t < lo[0]) lo = [t, y, k]; if (t > hi[0]) hi = [t, y, k]; } }
  return { deg: Math.round((hi[0] - lo[0]) * 57.2958), top: lo[1] > hi[1] ? lo : hi, bot: lo[1] > hi[1] ? hi : lo };
}

/* ---------- film ---------- */
const T = 30, TXT = [
  [0, 4.6, 'Sogʻlom umurtqa', 'Old va orqadan qaralganda umurtqa pogʻonasi toʻgʻri turadi.'],
  [5, 14.6, 'Skolioz', 'Umurtqa yon tomonga egiladi va oʻz oʻqi atrofida buriladi.'],
  [15.2, 19.8, '9-koʻkrak umurtqasi', 'Bu misolda egrilikning eng chekka nuqtasi.'],
  [20.6, 29.4, 'Umurtqa ichi', 'Gʻovak suyak: ingichka toʻsinchalar, ular orasida qizil ilik.']];
let cobbOff = false; const look = { az: 0, el: 0, z: 1 }; let time = 0, playing = true, override = null, ribs = true;
const keys = (arr, t) => { let i = 0; while (i < arr.length - 2 && t > arr[i + 1][0]) i++; const [a, b] = [arr[i], arr[i + 1]], p = arr[i - 1] || a, n = arr[i + 2] || b, h = b[0] - a[0], u = clamp((t - a[0]) / h);   // Hermite
  const ma = i ? (b[1] - p[1]) / (b[0] - p[0]) * h : 0, mb = arr[i + 2] ? (n[1] - a[1]) / (n[0] - a[0]) * h : 0, u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * a[1] + (u3 - 2 * u2 + u) * ma + (3 * u2 - 2 * u3) * b[1] + (u3 - u2) * mb; };
const ZOOM = [14.2, 20.6], IN = [20.6, 30];
function draw(t) {
  const k = (override ?? ss(4.6, 9.4, t)) * (VO ? VO.curve : 1); setCurve(k); if (override === null) $('curve').value = k;
  const W = canvas.clientWidth, H = canvas.clientHeight, uiH = RENDER ? 0 : $('ui').offsetHeight; if (gl.domElement.width !== (W * gl.getPixelRatio() | 0)) gl.setSize(W, H, false);
  cam.aspect = W / H; cam.fov = 32;
  const z = clamp((t - ZOOM[0]) / (ZOOM[1] - ZOOM[0])), zi = ss(0, 1, z) * .55 + z * .45, inside = t > IN[0], R9 = cy('T9');
  const p0 = deform(path.getPointAt(0), R9), p1 = deform(path.getPointAt(.02), R9), out = p0.clone().sub(p1).normalize();
  const fit = (W / H > .8 ? 1400 : VO ? 1660 : RENDER ? 1450 : 1540) * Math.max(1, .5 / (W / H)) * H / (H - uiH), up = V3(0, 1, 0), pos = V3(), tgt = V3();
  if (!inside) {
    const endAz = Math.atan2(out.x, out.z), endEl = Math.asin(out.y), a = ss(0, .75, z);
    const azT = keys([[0, -.3], [5, .95], [10.4, 2.95], [13, 3.35], [17.2, 5.75], [20.6, 6.2832 + endAz]], t), az = mix(azT, 6.2832 + endAz, ss(.55, 1, z)) + look.az * (1 - ss(.7, 1, z)), el = clamp(mix(.06 + .05 * Math.sin(t * .5), endEl, a) + look.el * (1 - ss(.7, 1, z)), -1.4, 1.4);
    const q = 6.6, d = (fit * (Math.exp(-q * zi) - Math.exp(-q)) / (1 - Math.exp(-q))) * mix(look.z, 1, ss(.7, 1, z)) + .001;
    tgt.set(0, W / H > .8 ? 95 : VO ? 28 : RENDER ? 122 : 146, -12).lerp(p0, ss(0, .5, z)); pos.set(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)).multiplyScalar(d).add(tgt);
    if (d < 1) tgt.copy(pos).sub(out);
    cam.near = Math.max(.05, d * .02); cam.far = d * 3 + 1500;
  } else {
    const u = clamp((t - IN[0]) / (IN[1] - IN[0])) * .93, dir = V3();
    pos.copy(deform(path.getPointAt(u), R9)); for (const e of [.02, .04, .06]) dir.add(deform(path.getPointAt(Math.min(1, u + e)), R9).sub(pos).normalize());
    dir.lerp(out.clone().negate().multiplyScalar(3), 1 - ss(0, .06, u)).normalize();
    const side = dir.clone().cross(up).normalize(); dir.applyAxisAngle(up, look.az).applyAxisAngle(side, look.el);
    tgt.copy(pos).add(dir); cam.near = .05; cam.far = 90; cam.fov = mix(32, 62, ss(0, 1.6, t - IN[0]));
  }
  cam.position.copy(pos); cam.up.copy(up); cam.lookAt(tgt); cam.setViewOffset(W, H, 0, uiH / 2 * (1 - z), W, H); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  /* opening of the cortex */
  const op = ss(17.6, 20.2, t); U.uOpen.value = op * 8.5; U.uE.value.copy(path.getPointAt(.07));
  const ins = ss(19.2, 21.6, t); inner.visible = op > 0; scene.fog.density = ins * .085; gl.setClearColor(0x2a0705, ins); $('dim').style.opacity = ss(15.5, 17.5, t);
  const camL = V3(0, 0, 1).applyQuaternion(cam.quaternion), rt = V3(1, 0, 0).applyQuaternion(cam.quaternion), f = V3(0, 90, -12).lerp(p0, ss(0, .5, z)), sh = mix(370, 60, ss(.1, .8, z));
  key.position.copy(f).addScaledVector(camL, 500).addScaledVector(rt, -420).add(V3(0, 520, 0)); key.target.position.copy(f); rim.position.copy(f).addScaledVector(camL, -400).addScaledVector(rt, 500).add(V3(0, 200, 0)); rim.target.position.copy(f);
  Object.assign(key.shadow.camera, { left: -sh, right: sh, top: sh, bottom: -sh, near: 100, far: 1500 }); key.shadow.camera.updateProjectionMatrix();
  key.intensity = 2.6 * (1 - ins); rim.intensity = 1.6 * (1 - ins); scene.environmentIntensity = mix(.62, .16, ins);
  lamp.position.copy(pos).addScaledVector(rt, .35).add(V3(0, .45, 0)); lamp.intensity = ss(18.6, 21, t) * 13;
  body.visible = t < 21.7; key.shadow.autoUpdate = ins < 1; ghosts.visible = true; ghost.uniforms.uO.value = (ribs ? 1 : 0) * (1 - ss(14.6, 17, t)); if (!ghost.uniforms.uO.value) ghosts.visible = false;
  if (inner.visible) { const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), s = V3();
    cells.forEach((c, i) => { const [p, a, b] = frame(.14 + .86 * ((c.u + t * .006) % 1)); p.addScaledVector(a, Math.cos(c.a) * c.r).addScaledVector(b, Math.sin(c.a) * c.r); const w = deform(p, R9), near = ss(.5, 1.1, w.distanceTo(pos)) * op; Q.setFromAxisAngle(c.q, c.a + t * c.w); rbc.setMatrixAt(i, M.compose(w, Q, s.setScalar(c.s * near))); });
    fats.forEach(([p, r], i) => { const w = deform(p, R9); fat.setMatrixAt(i, M.compose(w, Q.identity(), s.setScalar(r * ss(.5, 1.2, w.distanceTo(pos))))); }); rbc.instanceMatrix.needsUpdate = fat.instanceMatrix.needsUpdate = true; }
  /* Cobb angle, shown while the back or front faces the camera */
  const c = cobb(), face = Math.abs(camL.z), lv = (override !== null ? 1 : ss(9.2, 10, t)) * (1 - ss(13.2, 14, t)) * ss(.86, .95, face) * (c.deg > 4 && !cobbOff ? 1 : 0);
  lm.opacity = lv; lines.forEach(l => l.visible = lv > .01); $('cobb').hidden = lv < .01;
  if (lv > .01) { const ends = [c.top, c.bot].map(([th, y], i) => { const p = deform(V3(lerpC(y, 0), y + (i ? -13 : 11), lerpC(y, 2)), y), d = V3(Math.cos(th), -Math.sin(th), 0), a = p.clone().addScaledVector(d, -24), b = p.clone().addScaledVector(d, 104); lines[i].position.copy(a).lerp(b, .5); lines[i].scale.set(1, a.distanceTo(b), 1); lines[i].quaternion.setFromUnitVectors(V3(0, 1, 0), d); return b; });
    const m = ends[0].lerp(ends[1], .5).project(cam), dirX = Math.sign(rt.x), e = $('cobb'); e.style.opacity = lv; e.innerHTML = c.deg + '°<small>' + (VO ? VO.cobb : 'Kobb burchagi') + '</small>'; const w = e.offsetWidth, x = clamp((m.x * .5 + .5) * W + dirX * (w / 2 + 6) - w / 2, 10, W - w - 10); e.style.transform = `translate(${x}px,${(.5 - m.y * .5) * H - e.offsetHeight / 2}px)`; }
  const x = TXT.find(x => t < x[1] + .3) || TXT.at(-1), o = Math.min(ss(x[0], x[0] + .5, t) || (x[0] ? 0 : 1), 1 - ss(x[1] - .2, x[1] + .3, t)); if ($('ttl').textContent !== x[2]) { $('ttl').textContent = x[2]; $('sub').textContent = x[3]; } $('cap').style.opacity = !x[0] && !RENDER ? Math.max(o, t < 4 ? 1 : 0) : o;
  gl.render(scene, cam);
}
/* narrated version: vo time -> film time (monotone pieces eased at the joints), captions from vo.json */
function narrated(t) {
  const W = VO.warp, n = W.length, s = W.slice(1).map((b, i) => (b[1] - W[i][1]) / (b[0] - W[i][0])), m = W.map((_, i) => i === 0 ? s[0] : i === n - 1 ? s[n - 2] : s[i - 1] * s[i] <= 0 ? 0 : 2 * s[i - 1] * s[i] / (s[i - 1] + s[i]));
  let i = 0; while (i < n - 2 && t > W[i + 1][0]) i++; const [a, b] = [W[i], W[i + 1]], h = b[0] - a[0], u = clamp((t - a[0]) / h), u2 = u * u, u3 = u2 * u;
  cobbOff = t > (VO.cobbOff ?? 30); draw((2 * u3 - 3 * u2 + 1) * a[1] + (u3 - 2 * u2 + u) * h * m[i] + (3 * u2 - 2 * u3) * b[1] + (u3 - u2) * h * m[i + 1]);
  const fade = (a, b) => Math.min(a <= 0 ? 1 : ss(a, a + .16, t), 1 - ss(b - .12, b, t)), T = VO.title, c = VO.caps.find(c => t >= c[0] && t < c[1]);
  const hook = t < T[1]; $('cap').style.opacity = 0; $('line').classList.toggle('big', hook);
  $('line').textContent = hook ? T[2] : c ? c[2] : ''; $('line').style.opacity = hook ? fade(T[0], T[1]) : c ? fade(c[0], c[1]) : 0;
  $('end').style.opacity = ss(VO.end[0], VO.end[0] + .6, t); $('blk').style.opacity = VO.dip ? VO.dip.reduce((o, d) => Math.max(o, 1 - Math.abs(t - d[0]) / d[1]), 0) : 0; return true;
}
if (VO) { document.documentElement.classList.add('vo'); $('end').innerHTML = `<b>${VO.end[1]}</b><i>${VO.end[2]}</i><span>${VO.end[3]}</span>`; $('vc').textContent = VO.credit; }

/* ---------- controls ---------- */
if (RENDER) { gl.setPixelRatio(devicePixelRatio); window.frameAt = VO ? narrated : t => { draw(t); return true; }; }
else {
  let px = Math.min(devicePixelRatio, 2); gl.setPixelRatio(px);
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) playing = false;
  const btn = () => $('play').textContent = playing ? 'Toʻxtatish' : 'Koʻrsatish'; btn();
  const go = t => { time = t; playing = false; override = null; Object.assign(look, { az: 0, el: 0, z: 1 }); btn(); };
  $('play').onclick = () => { playing = !playing; if (playing) { override = null; if (time >= T - .05) time = 0; } btn(); };
  $('time').oninput = e => go(+e.target.value); document.querySelectorAll('[data-t]').forEach(b => b.onclick = () => go(+b.dataset.t));
  $('curve').oninput = e => { override = +e.target.value; playing = false; if (time > 13) { time = 11.3; } btn(); };
  $('ribs').onclick = e => { ribs = !ribs; e.target.setAttribute('aria-pressed', ribs); };
  const P = new Map(); let pinch = 0;
  canvas.onpointerdown = e => { canvas.setPointerCapture(e.pointerId); P.set(e.pointerId, [e.clientX, e.clientY]); playing = false; pinch = 0; btn(); };
  canvas.onpointermove = e => { const o = P.get(e.pointerId); if (!o) return; const dx = e.clientX - o[0], dy = e.clientY - o[1]; P.set(e.pointerId, [e.clientX, e.clientY]);
    if (P.size === 1) { const s = time > IN[0] ? .5 : -1; look.az += dx * .007 * s; look.el = clamp(look.el - dy * .005 * s, -1.2, 1.2); }
    else { const [a, b] = [...P.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) look.z = clamp(look.z * pinch / d, .15, 1.6); pinch = d; } };
  canvas.onpointerup = canvas.onpointercancel = e => { P.delete(e.pointerId); pinch = 0; };
  canvas.addEventListener('wheel', e => { e.preventDefault(); look.z = clamp(look.z * Math.exp(e.deltaY * .001), .15, 1.6); }, { passive: false });
  let last = 0, slow = 0; const loop = n => { const dt = Math.min(.1, (n - last) / 1000); last = n;
    if (playing) { time += dt; if (time >= T) { time = T; playing = false; btn(); } const e = Math.exp(-dt * 2.5); look.az *= e; look.el *= e; look.z = 1 + (look.z - 1) * e; }
    slow = dt > .045 ? slow + 1 : Math.max(0, slow - 1); if (slow > 30 && px > .8) { px *= .75; gl.setPixelRatio(px); slow = 0; }
    $('time').value = time; draw(time); requestAnimationFrame(loop); };
  requestAnimationFrame(loop);
}
$('load').remove(); window.READY = true;
