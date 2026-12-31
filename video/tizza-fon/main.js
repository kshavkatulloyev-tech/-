import * as T from 'three';import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const W=1080,H=1920,r=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});r.setSize(W,H);document.getElementById('k').appendChild(r.domElement);
r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=.72;r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;
const s=new T.Scene(),TG=new T.Vector3(-.08,.437,-.02);s.environment=new T.PMREMGenerator(r).fromScene(new RoomEnvironment(),.04).texture;s.environmentIntensity=.22;
const c=new T.PerspectiveCamera(16.5,W/H,.1,10);c.position.set(0,.10,1);c.lookAt(0,0,0);
c.setViewOffset(W,H,-170,250,W,H);
const L=(col,i,x,y,z,sh)=>{const l=new T.SpotLight(col,i,0,.5,.8);l.position.set(x,y,z);if(sh){l.castShadow=true;l.shadow.mapSize.set(2048,2048);l.shadow.camera.near=.2;l.shadow.camera.far=2;l.shadow.bias=-.0002;l.shadow.normalBias=.0008;l.shadow.radius=5}s.add(l,l.target)};
L(0xffe6cc,3.6,-.45,.4,.6,1);L(0xbfdcff,.7,.6,.1,.4);L(0x5cbcff,6,.4,.3,-.5);L(0xff9d66,2.6,-.45,-.1,-.45);
const N=`float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fb(vec3 p){float a=.5,s=0.;for(int i=0;i<6;i++){s+=a*n3(p);p=p*2.03+1.7;a*=.5;}return s;}`;
// colours and roughness follow the Blender materials
const D={bone:[[.42,.29,.17],[.78,.66,.48],.55,[70,32,70],0,.00035],lig:[[.62,.40,.32],[.86,.74,.63],.4,[140,17,140],.3,.0002],ligu:[[.62,.40,.32],[.88,.77,.66],.4,[78,3.6,0],.3,.00025],men:[[.05,.24,.42],[.12,.42,.62],.25,[60,60,60],.6,.00003],fat:[[.75,.50,.16],[.85,.62,.26],.35,[150,150,150],.4,.0002]};
const mk=(n,cart)=>{const [a,b,ro,sc,co,bu]=D[n],uv=n=='ligu',m=new T.MeshPhysicalMaterial({roughness:ro,clearcoat:co,clearcoatRoughness:.2,side:T.DoubleSide});
 if(uv)m.defines={...m.defines,USE_UV:''};
 m.onBeforeCompile=q=>{const v=x=>`vec3(${x.map(e=>e.toFixed(4))})`;
 q.vertexShader=q.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vO;varying float vC;'+(cart?'attribute float _cart;':'')).replace('#include <begin_vertex>','#include <begin_vertex>\nvO=position;vC='+(cart?'_cart':'0.')+';');
 q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vO;varying float vC;\n'+N)
 .replace('#include <color_fragment>',`vec3 P=${uv?'vec3(vUv,0.)':'vO'}*${v(sc)};float f1=fb(P);diffuseColor.rgb=mix(mix(${v(a)},${v(b)},smoothstep(.3,.66,f1)),vec3(.62,.76,.80),vC);`)
 .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(roughness,.22,vC);')
 .replace('#include <normal_fragment_maps>',`{float hh=fb(P*${uv?'1.':'4.'})*${bu.toFixed(6)}*(1.-.95*vC);vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition);vec3 R1=cross(sy,normal),R2=cross(normal,sx);float de=dot(sx,R1);vec3 g=sign(de)*(dFdx(hh)*R1+dFdy(hh)*R2);normal=normalize(abs(de)*normal-g);}`)};
 m.customProgramCacheKey=()=>n+cart;return m};
const piv=new T.Group();s.add(piv);
new GLTFLoader().load('knee.glb',g=>{g.scene.traverse(o=>{if(!o.isMesh)return;const n=o.material.name,c=!!o.geometry.attributes._cart;o.material=mk(n,c);o.castShadow=o.receiveShadow=true});g.scene.position.copy(TG).negate();piv.add(g.scene);window.ready=1});
// t: 0..1, seamless loop
window.draw=t=>{const p=t*Math.PI*2;piv.rotation.y=.62+Math.sin(p)*.6;piv.rotation.x=Math.sin(p+1)*.03;r.render(s,c);document.body.style.setProperty('--g',.5+.12*Math.sin(p))};
