// Three.js саҳнаси: шишасимон тана (hologram-hud руҳида), умуртқа, қовурға, пол
import React, { useMemo } from 'react';
import * as THREE from 'three';
import { useThree } from '@react-three/fiber';
import { BODY, SHORTS, Solved, skin, spineFrame, curveX, L5, C7, smooth } from './rig';

export type Look = {
  solved: Solved; snap?: boolean;
  glow: [number, number, number, number]; // m1, m2, m3 чап, m3 ўнг
  glowColor: string; good: number; // 0 қизил .. 1 яшил
  scanY: number; // шу баландликкача кўринади (сканер)
  scanOn: number; bodyAlpha: number; ribs: number; shorts: number; axis: number; wall: number; t: number; arrow: number;
  cam: { az: number; el: number; dist: number; target: [number, number, number]; fov: number; shiftY: number };
};
const RED = new THREE.Color('#ff3b3b'), GREEN = new THREE.Color('#2fe37c'), IVORY = new THREE.Color('#fff1da');

const scanGLSL = `uniform float uScan; uniform float uOn; varying vec3 vW;
void scanCut(){ if(uOn>.001 && vW.y>uScan) discard; }
vec3 scanEdge(vec3 c){ float d=uScan-vW.y; return c + uOn*vec3(.75,.95,1.)*exp(-d*d*2600.)*1.6; }`;
const VS = `attribute vec3 mus; varying vec3 vM; varying vec3 vN; varying vec3 vW; varying vec3 vR;
void main(){ vM=mus; vN=normalize(normalMatrix*normal); vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vR=normalize((viewMatrix*w).xyz); gl_Position=projectionMatrix*viewMatrix*w; }`;

const makeGeo = (m: typeof BODY) => {
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(m.n * 3), 3));
  g.setIndex(new THREE.BufferAttribute(m.i, 1)); g.setAttribute('mus', new THREE.BufferAttribute(m.m, 3)); g.computeVertexNormals(); return g;
};
// бир умуртқа суяги (танаси + ўткир ва ён ўсиқлар)
const vertGeo = () => {
  const parts: THREE.BufferGeometry[] = [];
  const add = (g: THREE.BufferGeometry, m: THREE.Matrix4) => { const h = g.index ? g.toNonIndexed() : g; h.applyMatrix4(m); parts.push(h); };
  const T = (x: number, y: number, z: number, rx = 0, ry = 0, rz = 0, s: [number, number, number] = [1, 1, 1]) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(...s));
  const prof = [[0, -.5], [.86, -.5], [1, -.42], [.9, -.2], [.84, 0], [.9, .2], [1, .42], [.86, .5], [0, .5]].map(([a, b]) => new THREE.Vector2(a, b));
  add(new THREE.LatheGeometry(prof, 22), T(0, 0, 0.35, 0, 0, 0, [1, .82, .8]));
  add(new THREE.TorusGeometry(.42, .17, 8, 16), T(0, 0, -.55, Math.PI / 2, 0, 0, [1, .9, 1]));
  add(new THREE.CapsuleGeometry(.17, .85, 4, 10), T(0, -.22, -1.25, 1.15, 0, 0, [.75, 1, 1.5]));
  for (const k of [-1, 1]) { add(new THREE.CapsuleGeometry(.15, .72, 4, 10), T(k * .82, .02, -.72, 0, k * .35, Math.PI / 2 - k * .12, [1.25, 1, .9])); add(new THREE.SphereGeometry(.24, 10, 8), T(k * .4, .3, -.72, 0, 0, 0, [.8, 1.25, .8])); }
  const n = parts.reduce((a, p) => a + p.attributes.position.count, 0), P = new Float32Array(n * 3), N = new Float32Array(n * 3); let o = 0;
  parts.forEach((p) => { P.set(p.attributes.position.array as Float32Array, o); N.set(p.attributes.normal.array as Float32Array, o); o += p.attributes.position.count * 3; });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); return g;
};
const VERTS = (() => { // L5..C1: баландлик ва ўлчам
  const o: { y: number; h: number; w: number; k: number }[] = []; let y = L5 - 0.006; const top = C7 + 0.105;
  const hs = Array.from({ length: 24 }, (_, i) => (i < 5 ? 1.32 : i < 17 ? 1.05 - (i - 5) * 0.022 : 0.62)); const sum = hs.reduce((a, b) => a + b, 0), u = (top - y) / sum;
  hs.forEach((h, i) => { o.push({ y: y + (h * u) / 2, h: h * u, w: i < 5 ? 0.0245 : i < 17 ? 0.021 - (i - 5) * 0.00055 : 0.0125, k: i }); y += h * u; }); return o;
})();

const build = () => {
  const scene = new THREE.Group();
  const U = { uScan: { value: 9 }, uOn: { value: 0 } };
  const bodyG = makeGeo(BODY), shG = makeGeo(SHORTS);
  const pre = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: `${scanGLSL} void main(){ scanCut(); gl_FragColor=vec4(0.); }`, uniforms: U, colorWrite: false });
  const bm = new THREE.ShaderMaterial({
    vertexShader: VS, transparent: true, depthFunc: THREE.LessEqualDepth, depthWrite: false,
    uniforms: { ...U, uG: { value: new THREE.Vector4() }, uGC: { value: new THREE.Color() }, uA: { value: 1 }, uT: { value: 0 }, uWarm: { value: 0 } },
    fragmentShader: `${scanGLSL} varying vec3 vM; varying vec3 vN; varying vec3 vR; uniform vec4 uG; uniform vec3 uGC; uniform float uA; uniform float uT;
    void main(){ scanCut(); vec3 n=normalize(vN); float f=1.-clamp(dot(n,-normalize(vR)),0.,1.);
      float rim=pow(f,2.1); vec3 L=normalize(vec3(.45,.75,.55)); float d=clamp(dot(n,L)*.5+.5,0.,1.); float sp=pow(clamp(dot(reflect(normalize(vR),n),L),0.,1.),26.);
      vec3 base=mix(vec3(.045,.13,.30),vec3(.24,.50,.82),d*d);
      vec3 c=mix(base,vec3(.62,.88,1.),rim)+sp*.35; float a=mix(.27,.96,smoothstep(.08,.85,f))+sp*.3;
      float g=clamp(vM.x*uG.x+vM.y*uG.y+max(vM.z,0.)*uG.z+max(-vM.z,0.)*uG.w,0.,1.);
      float fib=.93+.07*sin(vM.x*70.+vM.y*55.+vM.z*60.);
      c=mix(c,uGC*(.55+.75*d)*fib+uGC*rim*.6,g*.86); a=mix(a,.62+.35*f,g*.8);
      a*=.95+.05*sin(vW.y*520.); gl_FragColor=vec4(scanEdge(c),clamp(a*uA,0.,1.)); }`,
  });
  const p1 = new THREE.Mesh(bodyG, pre); p1.renderOrder = 10; const p2 = new THREE.Mesh(bodyG, bm); p2.renderOrder = 11;
  const sm = new THREE.ShaderMaterial({
    vertexShader: VS, transparent: true, side: THREE.DoubleSide, uniforms: { ...U, uA: { value: 1 }, uG: bm.uniforms.uG, uGC: bm.uniforms.uGC },
    fragmentShader: `${scanGLSL} varying vec3 vM; varying vec3 vN; varying vec3 vR; uniform float uA; uniform vec4 uG; uniform vec3 uGC;
    void main(){ scanCut(); vec3 n=normalize(vN); if(dot(n,vR)>0.) n=-n; float f=1.-clamp(dot(n,-normalize(vR)),0.,1.); vec3 L=normalize(vec3(.45,.75,.55)); float d=clamp(dot(n,L)*.5+.5,0.,1.);
      vec3 c=mix(vec3(.02,.07,.20),vec3(.07,.24,.60),d*d)+vec3(.25,.5,.9)*pow(f,3.)*.7; c=mix(c,uGC*(.4+.5*d),vM.y*uG.y*.45); gl_FragColor=vec4(scanEdge(c),uA); }`,
  });
  const s1 = new THREE.Mesh(shG, sm); s1.renderOrder = 12;
  // суяклар
  const boneM = (c: THREE.ColorRepresentation, a: number) => new THREE.ShaderMaterial({
    transparent: a < 1, depthWrite: a >= 1, uniforms: { ...U, uC: { value: new THREE.Color(c) }, uE: { value: new THREE.Color(0) }, uA: { value: a } },
    vertexShader: `varying vec3 vN; varying vec3 vW; varying vec3 vR; void main(){ vN=normalize(normalMatrix*normal); vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vR=normalize((viewMatrix*w).xyz); gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `${scanGLSL} varying vec3 vN; varying vec3 vR; uniform vec3 uC; uniform vec3 uE; uniform float uA; void main(){ scanCut(); vec3 n=normalize(vN); float d=clamp(dot(n,normalize(vec3(.3,.7,.65)))*.5+.5,0.,1.); float f=pow(1.-clamp(dot(n,-normalize(vR)),0.,1.),2.); gl_FragColor=vec4(scanEdge(uC*(.22+1.05*d*d)+uE*(.35+f*1.1)),uA); }`,
  });
  const vg = vertGeo(), dg = new THREE.CylinderGeometry(1, 1, 1, 20);
  const vs = VERTS.map((v) => { const g = new THREE.Group(); g.matrixAutoUpdate = false; const m = new THREE.Mesh(vg, boneM(IVORY, 1)); m.scale.set(v.w, v.h * 0.86, v.w); const d = new THREE.Mesh(dg, boneM('#6fb6ff', 1)); d.scale.set(v.w * 0.86, v.h * 0.2, v.w * 0.7); d.position.set(0, v.h * 0.5, v.w * 0.35); g.add(m, d); scene.add(g); return { g, m, v }; });
  // қовурғалар: 12 жуфт
  const ribM = boneM('#c4e2ff', 0.42);
  VERTS.slice(5, 17).forEach((v, i) => {
    const r = 11 - i; // 0 = энг юқори
    const w = [0.062, 0.088, 0.104, 0.115, 0.122, 0.127, 0.129, 0.128, 0.118, 0.106, 0.092, 0.076][r], dep = [0.075, 0.105, 0.125, 0.14, 0.15, 0.156, 0.158, 0.155, 0.15, 0.14, 0.12, 0.1][r], end = r < 7 ? 0.97 : r < 10 ? 0.86 : r === 10 ? 0.55 : 0.42, drop = 0.05 + r * 0.006;
    for (const k of [-1, 1]) {
      const pts = Array.from({ length: 26 }, (_, j) => { const a = (j / 25) * Math.PI * end; return new THREE.Vector3(k * (0.018 + (w - 0.008) * Math.sin(Math.min(a, Math.PI * .97)) ** 0.85 * 1), -drop * smooth(j / 25, 0, 0.8) + (r > 5 ? 0.05 : 0.01) * smooth(j / 25, 0.72, 1), -0.012 + dep * (1 - Math.cos(a)) * 0.5 - 0.018 * Math.sin(a * 2) * (a < 1.57 ? 1 : 0)); });
      const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.0043, 7), ribM); m.renderOrder = 2; vs[5 + i].g.add(m);
    }
  });
  // думғаза
  const sac = new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.04, 18), boneM(IVORY, 1)); sac.scale.z = 0.45; sac.rotation.x = Math.PI + 0.35; sac.position.set(0, -0.035, 0.006); vs[0].g.add(sac);
  // ўқ чизиғи
  const axM = new THREE.MeshBasicMaterial({ transparent: true, depthTest: false }), ax = new THREE.Mesh(new THREE.BufferGeometry(), axM); ax.renderOrder = 30; scene.add(ax);
  const nodes = [2, 7, 13, 20].map((i) => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.0115, 16, 12), axM); m.renderOrder = 31; scene.add(m); return { m, i }; });
  const gm = new THREE.MeshBasicMaterial({ transparent: true, depthTest: false, blending: THREE.AdditiveBlending }), glow = new THREE.Mesh(new THREE.BufferGeometry(), gm); glow.renderOrder = 29; scene.add(glow);
  scene.add(p1, p2, s1);
  // бош тепасидаги олтин стрелка
  const am = new THREE.MeshBasicMaterial({ color: '#F5C518', transparent: true, depthTest: false }), arrow = new THREE.Group();
  const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.011, 0.13, 14), am), hd = new THREE.Mesh(new THREE.ConeGeometry(0.036, 0.07, 20), am); hd.position.y = 0.1; sh.renderOrder = hd.renderOrder = 32; arrow.add(sh, hd); scene.add(arrow);
  // пол
  const fm = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, uniforms: { uT: { value: 0 }, uC: { value: new THREE.Color('#4aa8ff') } },
    vertexShader: `varying vec2 q; void main(){ q=position.xy; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `varying vec2 q; uniform float uT; uniform vec3 uC; float ln(float x,float w){ float d=abs(fract(x-.5)-.5)/fwidth(x); return 1.-smoothstep(w-.5,w+.5,d);}
    void main(){ float r=length(q), an=atan(q.y,q.x); float fade=smoothstep(2.3,.5,r); float g=max(ln(q.x*5.,.6),ln(q.y*5.,.6))*.16;
      float ring=0.; for(int i=0;i<3;i++){ float R=i==0?.98:i==1?1.06:1.42; float w=i==0?.006:.0025; ring+=smoothstep(w+fwidth(r),w,abs(r-R))*(i==0?.75:.4)*(i==1?step(.5,fract(an*9.+uT*.25)):1.);} 
      float sh=exp(-r*r*2.2); gl_FragColor=vec4(uC*(g+ring+.14*sh)*1.1,(g+ring)*fade+sh*.24*fade); }`,
  });
  const floor = new THREE.Mesh(new THREE.CircleGeometry(2.4, 64), fm); floor.rotation.x = -Math.PI / 2; floor.renderOrder = 0; scene.add(floor);
  // соя
  const shm = new THREE.MeshBasicMaterial({ color: '#01040d', transparent: true, opacity: 0.62, depthWrite: false }), shadow = new THREE.Mesh(bodyG, shm); shadow.matrixAutoUpdate = false; shadow.matrix.set(1, 0.12, 0, 0, 0, 0.0001, 0, 0.003, 0, -0.06, 1, 0, 0, 0, 0, 1); shadow.renderOrder = 1; scene.add(shadow); const shadow2 = new THREE.Mesh(shG, shm); shadow2.matrixAutoUpdate = false; shadow2.matrix.copy(shadow.matrix); shadow.add(shadow2); shadow2.matrix.identity(); shadow2.renderOrder = 1;
  shm.stencilWrite = true; shm.stencilRef = 1; shm.stencilFunc = THREE.NotEqualStencilFunc; shm.stencilZPass = THREE.ReplaceStencilOp;
  // девор
  const wm = fm.clone(); wm.side = THREE.DoubleSide; wm.uniforms = { uA: { value: 0 }, uC: { value: new THREE.Color('#4aa8ff') } };
  wm.fragmentShader = `varying vec2 q; uniform float uA; uniform vec3 uC; float ln(float x,float w){ float d=abs(fract(x-.5)-.5)/fwidth(x); return 1.-smoothstep(w-.5,w+.5,d);}
    void main(){ float e=smoothstep(.62,.35,abs(q.x))*smoothstep(1.05,.8,abs(q.y)); float g=max(ln(q.x*6.,.6),ln(q.y*6.,.6)); gl_FragColor=vec4(mix(uC*.5,uC,g),(.14+g*.30)*e*uA); }`;
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 2.1), wm); wall.renderOrder = 1; scene.add(wall);
  return { scene, U, bodyG, shG, bm, sm, vs, ax, axM, gm, glow, nodes, fm, wm, wall, shadow, ribM, p2, arrow, am };
};

export const Figure: React.FC<{ look: Look }> = ({ look: k }) => {
  const W = useMemo(build, []);
  const { camera } = useThree();
  const pos = W.bodyG.attributes.position.array as Float32Array;
  const lo = skin(BODY, k.solved, pos);
  if (k.snap !== false) { k.solved.P.forEach((p) => (p.y -= lo)); for (let i = 1; i < pos.length; i += 3) pos[i] -= lo; }
  W.bodyG.attributes.position.needsUpdate = true; W.bodyG.computeVertexNormals(); W.bodyG.computeBoundingSphere();
  skin(SHORTS, k.solved, W.shG.attributes.position.array as Float32Array); W.shG.attributes.position.needsUpdate = true; W.shG.computeVertexNormals(); W.shG.computeBoundingSphere();
  W.U.uScan.value = k.scanY; W.U.uOn.value = k.scanOn;
  W.bm.uniforms.uG.value.set(...k.glow); W.bm.uniforms.uGC.value.set(k.glowColor); W.bm.uniforms.uA.value = k.bodyAlpha; W.sm.uniforms.uA.value = k.shorts;
  const c = RED.clone().lerp(GREEN, k.good);
  W.vs.forEach(({ g, m, v }) => {
    g.matrix.copy(spineFrame(k.solved, v.y).m);
    const s = Math.min(1, Math.abs(curveX(v.y, 1)) / 0.03), u = (m.material as THREE.ShaderMaterial).uniforms;
    u.uC.value.copy(IVORY).lerp(c, 0.15 + 0.4 * s * (1 - k.good)); u.uE.value.copy(c).multiplyScalar((1 - k.good) * s * 0.75 + k.good * 0.18);
  });
  W.ribM.uniforms.uA.value = 0.8 * k.ribs; W.ribM.visible = k.ribs > 0.01;
  W.ax.visible = W.glow.visible = k.axis > 0.01; W.nodes.forEach((n) => (n.m.visible = k.axis > 0.01));
  if (k.axis > 0.01) {
    const ys = Array.from({ length: 30 }, (_, i) => L5 + 0.0 + ((C7 + 0.085 - L5) * i) / 29); const cv = new THREE.CatmullRomCurve3(ys.map((y) => spineFrame(k.solved, y).o));
    W.ax.geometry.dispose(); W.ax.geometry = new THREE.TubeGeometry(cv, 90, 0.0034, 8); W.glow.geometry.dispose(); W.glow.geometry = new THREE.TubeGeometry(cv, 60, 0.013, 10);
    W.axM.color.copy(c).lerp(new THREE.Color('#fff'), 0.25); W.axM.opacity = k.axis; W.gm.color.copy(c); W.gm.opacity = 0.3 * k.axis;
    W.nodes.forEach((n) => n.m.position.copy(spineFrame(k.solved, VERTS[n.i].y).o));
  }
  W.fm.uniforms.uT.value = k.t; W.wm.uniforms.uA.value = k.wall; W.wall.visible = k.wall > 0.01; W.wall.position.set(0, 1.0, -0.106);
  W.shadow.visible = k.bodyAlpha > 0.5 && k.scanOn < 0.5;
  let top = 0, ti = 0; for (let i = 1; i < pos.length; i += 3) if (pos[i] > top) { top = pos[i]; ti = i; }
  W.arrow.visible = k.arrow > 0.01; W.am.opacity = k.arrow; W.arrow.position.set(pos[ti - 1], top + 0.1 + 0.02 * Math.sin(k.t * 5), pos[ti + 1]);
  const cam = camera as THREE.PerspectiveCamera, q = k.cam, az = (q.az * Math.PI) / 180, el = (q.el * Math.PI) / 180, T = new THREE.Vector3(...q.target);
  cam.fov = q.fov; cam.near = 0.05; cam.far = 40; cam.position.set(T.x + q.dist * Math.sin(az) * Math.cos(el), T.y + q.dist * Math.sin(el), T.z + q.dist * Math.cos(az) * Math.cos(el)); cam.lookAt(T);
  cam.setViewOffset(1080, 1920, 0, q.shiftY, 1080, 1920); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  return <primitive object={W.scene} />;
};
