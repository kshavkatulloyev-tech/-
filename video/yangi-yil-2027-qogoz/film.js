// Paper-cut night house: every window is a clip. window.render(t) draws second t (deterministic, async).
import * as T from './three.module.min.js';
const W=1080,H=1920,B=2.6,BT=B/4,DUR=52.5; window.DUR=DUR;
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),seg=(t,a,b)=>cl((t-a)/(b-a)),eio=x=>x*x*x*(x*(6*x-15)+10),eo=x=>1-(1-x)**3,lerp=(a,b,x)=>a+(b-a)*x;
const back=x=>1+2.1*(x-1)**3+1.1*(x-1)**2;
const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const R=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});R.setPixelRatio(1);R.setSize(W,H);document.body.append(R.domElement);
const FOV=30,cam=new T.PerspectiveCamera(FOV,W/H,.1,200),dist=h=>h/2/Math.tan(FOV*Math.PI/360);
const NAVY='#14225a',CREAM='#f8edd6',GOLD='#ffcf7a',RED='#a81f2d';
const ctxOf=(w,h)=>{const c=document.createElement('canvas');c.width=Math.round(w);c.height=Math.round(h);return[c,c.getContext('2d')]};
const texOf=c=>{const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=1;return t};
// paper fibre tile
const [gr,gx]=ctxOf(256,256);{const r=rng(3);const d=gx.createImageData(256,256);for(let i=0;i<65536;i++){const v=r()<.5?0:255;d.data[i*4]=d.data[i*4+1]=d.data[i*4+2]=v;d.data[i*4+3]=r()*17}gx.putImageData(d,0,0);gx.lineWidth=.7;for(let i=0;i<150;i++){gx.strokeStyle=`rgba(${r()<.5?'255,255,255':'0,0,0'},.05)`;gx.beginPath();const x=r()*256,y=r()*256,a=r()*6.3;gx.moveTo(x,y);gx.lineTo(x+Math.cos(a)*14,y+Math.sin(a)*14);gx.stroke()}}
const plane=(w,h,mat)=>new T.Mesh(new T.PlaneGeometry(w,h),mat);
const basic=(map,o={})=>new T.MeshBasicMaterial({map,transparent:true,depthWrite:false,...o});
// one cut sheet: draw(ctx) in units, origin bottom-left, y up. Gets grain, warm top rim, dark lower edge and a soft shadow behind.
function sheet(w,h,draw,{ppu=200,rim=.5,shadow=.6,off=.1,blur=.09,sz=.05}={}){
  const P=.3,[c,x]=ctxOf((w+2*P)*ppu,(h+2*P)*ppu);x.setTransform(ppu,0,0,-ppu,P*ppu,(h+P)*ppu);draw(x);x.setTransform(1,0,0,1,0,0);
  const [m,mx]=ctxOf(c.width,c.height);mx.drawImage(c,0,0);
  x.globalCompositeOperation='source-atop';x.fillStyle=x.createPattern(gr,'repeat');x.fillRect(0,0,c.width,c.height);
  const edge=(dy,col)=>{const[e,ex]=ctxOf(c.width,c.height);ex.fillStyle=col;ex.fillRect(0,0,e.width,e.height);ex.globalCompositeOperation='destination-out';ex.drawImage(m,0,dy);x.drawImage(e,0,0)};
  const px=Math.max(1.5,ppu*.012);if(rim){edge(px,`rgba(255,214,150,${rim})`);edge(-px*1.6,'rgba(0,0,20,.34)')}
  const g=new T.Group(),f=plane(w+2*P,h+2*P,basic(texOf(c)));g.add(f);g.face=f;
  if(shadow){const s=.25,[q,qx]=ctxOf(c.width*s,c.height*s);qx.filter=`blur(${blur*ppu*s}px)`;qx.drawImage(m,0,0,q.width,q.height);qx.filter='none';qx.globalCompositeOperation='source-in';qx.fillStyle='#02040f';qx.fillRect(0,0,q.width,q.height);
    const p=plane(w+2*P,h+2*P,basic(texOf(q),{opacity:shadow}));p.position.set(off*.6,-off,-sz);g.add(p);g.shadow=p}
  g.w=w;g.h=h;return g}
const op=(g,o)=>{g.visible=o>.003;g.face.material.opacity=o;if(g.shadow)g.shadow.material.opacity=.6*o};
const [gc,gcx]=ctxOf(256,256);{const g=gcx.createRadialGradient(128,128,0,128,128,128);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.25,'rgba(255,255,255,.5)');g.addColorStop(.6,'rgba(255,255,255,.12)');g.addColorStop(1,'rgba(255,255,255,0)');gcx.fillStyle=g;gcx.fillRect(0,0,256,256)}
const glowT=texOf(gc),glow=(w,h,col,o)=>plane(w,h,basic(glowT,{color:col,opacity:o,blending:T.AdditiveBlending}));
const arch=(x,cx,y0,w,h)=>{const l=cx-w/2,r=cx+w/2,s=y0+h-w*.42;x.moveTo(l,y0);x.lineTo(r,y0);x.lineTo(r,s);x.quadraticCurveTo(r,y0+h-w*.1,cx,y0+h);x.quadraticCurveTo(l,y0+h-w*.1,l,s);x.closePath()};
const rr=(x,a,b,w,h,r)=>{x.beginPath();x.roundRect(a,b,w,h,r)};
const txt=(x,s,cx,cy,font,size,col,al='center')=>{x.save();x.translate(cx,cy);x.scale(size/100,-size/100);x.font=`100px ${font}`;x.textAlign=al;x.textBaseline='middle';x.fillStyle=col;x.fillText(s,0,0);x.restore()};
const flake=(x,cx,cy,r,col,lw=.07)=>{x.strokeStyle=col;x.lineWidth=r*lw*2;x.lineCap='round';x.beginPath();for(let i=0;i<6;i++){const a=i*Math.PI/3+Math.PI/6,u=Math.cos(a),v=Math.sin(a);x.moveTo(cx,cy);x.lineTo(cx+u*r,cy+v*r);for(const[f,l]of[[.45,.34],[.72,.24]])for(const s of[-1,1]){const b=a+s*Math.PI/4;x.moveTo(cx+u*r*f,cy+v*r*f);x.lineTo(cx+u*r*f+Math.cos(b)*r*l,cy+v*r*f+Math.sin(b)*r*l)}}x.stroke()};
// ---------- clips
const clips={};
class Clip{constructor(n,count){this.n=n;this.c=count;this.tex=new T.Texture();this.tex.colorSpace=T.SRGBColorSpace;this.tex.flipY=false;this.tex.generateMipmaps=true;this.tex.minFilter=T.LinearMipmapLinearFilter;this.f=-1}
 async set(t,t0){const n=this.c,p=2*(n-1);let k=Math.round((t-t0)*30);k=((k%p)+p)%p;if(k>=n)k=p-k;if(k===this.f)return;this.f=k;const b=await(await fetch(`/fr/${this.n}/${String(k+1).padStart(3,'0')}.jpg`)).blob();const im=await createImageBitmap(b,{imageOrientation:'flipY'});this.tex.image?.close?.();this.tex.image=im;this.tex.needsUpdate=true}}
const strip=(s,o={})=>{const size=o.size||.2,[,m]=ctxOf(4,4);m.font=`100px ${o.font||'PF'}`;const w=m.measureText(s).width*size/100+size*2,h=size*1.9;
  return sheet(w,h,x=>{x.fillStyle=o.bg||CREAM;x.beginPath();const n=h*.5;x.moveTo(0,0);x.lineTo(w,0);x.lineTo(w-n*.4,h/2);x.lineTo(w,h);x.lineTo(0,h);x.lineTo(n*.4,h/2);x.closePath();x.fill();txt(x,s,w/2,h/2-size*.02,o.font||'PF',size,o.col||NAVY)},{ppu:o.ppu||420,blur:.05,off:.05,sz:.02})};
// ---------- shared: camera-space curtain, vignette
const S1=new T.Scene(),S2=new T.Scene(),S3=new T.Scene();
const bgSky=(s,top,bot,z,w=70,h=70,y=10)=>{const[c,x]=ctxOf(16,512),g=x.createLinearGradient(0,0,0,512);g.addColorStop(0,top);g.addColorStop(1,bot);x.fillStyle=g;x.fillRect(0,0,16,512);const p=plane(w,h,new T.MeshBasicMaterial({map:texOf(c),depthWrite:false}));p.position.set(0,y,z);p.renderOrder=-10;s.add(p)};
function snow(scene,n,box,size,seed,col=0xffffff){const r=rng(seed),p=new Float32Array(n*3),q=[];for(let i=0;i<n;i++)q.push([r(),r(),r(),.5+r()*.8,r()*6.3]);const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));const m=new T.Points(g,new T.PointsMaterial({map:glowT,size,transparent:true,depthWrite:false,color:col,opacity:.95}));m.frustumCulled=false;m.renderOrder=50;scene.add(m);
 return t=>{q.forEach(([a,b,c,v,f],i)=>{const h=box[3]-box[2];p[i*3]=box[0]+a*(box[1]-box[0])+.25*Math.sin(t*.9+f);p[i*3+1]=box[3]-((b*h+v*t*1.1)%h);p[i*3+2]=box[4]+c*(box[5]-box[4])});g.attributes.position.needsUpdate=true}}
const fr=[];let upd={};
async function build(){
 for(const f of['GV','PF','MS'])await document.fonts.load(`100px ${f}`,'Yʻ');
 const cnt=await(await fetch('/counts')).json();for(const k in cnt)clips[k]=new Clip(k,cnt[k]);
 const logo=new Image();logo.src='/logo.png';await logo.decode();
 // ===== S1 the house
 bgSky(S1,'#060b26','#2b3f86',-30,90,90,14);
 {const r=rng(8),st=sheet(40,30,x=>{x.fillStyle='#fff';for(let i=0;i<260;i++){x.globalAlpha=.25+r()*.7;x.beginPath();x.arc(r()*40,r()*30,.02+r()*.045,0,7);x.fill()}},{ppu:50,rim:0,shadow:0});st.position.set(0,25,-28);S1.add(st)}
 const moonG=glow(17,17,0xffdf9e,.75);moonG.position.set(0,26.3,-3);S1.add(moonG);
 const moon=sheet(5.8,5.8,x=>{x.fillStyle='#fff3d4';x.beginPath();x.arc(2.9,2.9,2.85,0,7);x.fill()},{ppu:170});moon.position.set(0,26.3,-2.6);S1.add(moon);
 const lg=plane(4.3,4.3,basic(texOf(logo)));lg.position.set(0,26.25,-2.5);S1.add(lg);
 const skyline=(col,seed,z,y,o)=>{const r=rng(seed),s=sheet(44,12,x=>{x.fillStyle=col;x.fillRect(0,0,44,2.2);let a=0;while(a<44){const w=1.6+r()*2.6,h=2.4+r()*3;x.fillRect(a,0,w,h);if(r()<.45){x.beginPath();x.ellipse(a+w/2,h,w*.42,w*.5,0,0,Math.PI);x.fill();x.fillRect(a+w/2-.04,h+w*.45,.08,.5)}if(r()<.5){for(let k=0;k<w-.3;k+=.42)x.fillRect(a+k,h,.24,.24)}a+=w+r()*.3}
   x.fillStyle='#ffc777';for(let i=0;i<46;i++){x.globalAlpha=.35+r()*.6;x.fillRect(r()*44,.5+r()*2.6,.16,.26)}x.globalAlpha=1},{ppu:70,...o});s.position.set(0,y+6,z);S1.add(s)};
 skyline('#4f67ad',11,-16,1);const hz=glow(60,22,0x8fa6ff,.35);hz.position.set(0,6,-14);S1.add(hz);skyline('#30458c',12,-9,-1);
 // Vobkent-like minaret: tapering banded shaft + lantern
 const mina=sheet(2.2,18.6,x=>{x.fillStyle='#3a4f9a';x.beginPath();x.moveTo(.3,0);x.lineTo(1.9,0);x.lineTo(1.5,15);x.lineTo(.7,15);x.closePath();x.fill();x.fillRect(.5,15,1.2,.35);x.fillRect(.62,15.35,.96,1.5);x.fillRect(.45,16.85,1.3,.3);x.beginPath();x.moveTo(.55,17.15);x.quadraticCurveTo(1.1,18.5,1.1,18.6);x.quadraticCurveTo(1.1,18.5,1.65,17.15);x.fill();
   x.fillStyle='#24356f';for(let y=1;y<15;y+=1.1){const e=.4*y/15;x.fillRect(.33+e,y,1.54-2*e,.1);for(let k=0;k<6;k++)x.fillRect(.45+e+k*(1.3-2*e)/6,y+.3,.1,.34)}x.fillStyle='#ffc777';for(const k of[.72,1.02,1.32]){x.beginPath();arch(x,k+.06,15.55,.2,1);x.fill()}},{ppu:110});mina.position.set(4.75,9.3,-1.8);S1.add(mina);
 // facade
 const FW=8.9,FH=14.6,PX=2.75,WW=1.98,WH=3.36,cx=c=>(c-1)*PX,cy=r=>12.25-4.62*r;
 const fac=sheet(FW,FH+1.2,x=>{x.fillStyle='#263a7d';x.fillRect(0,0,FW,FH);for(let k=0;k<FW-.2;k+=.62){x.beginPath();x.moveTo(k,FH);x.lineTo(k+.42,FH);x.lineTo(k+.42,FH+.3);x.lineTo(k+.21,FH+.5);x.lineTo(k,FH+.3);x.fill()}
   x.strokeStyle='#40589f';x.lineWidth=.035;for(let r=0;r<3;r++){x.strokeRect(.18,cy(r)-WH/2-.98,FW-.36,4.42);for(let c=0;c<3;c++){x.beginPath();arch(x,FW/2+cx(c),cy(r)-WH/2-.1,WW+.24,WH+.26);x.stroke()}for(const m of[FW/2-PX/2,FW/2+PX/2])flake(x,m,cy(r)+1.55,.2,'#5570bd')}
   x.globalCompositeOperation='destination-out';x.fillStyle='#000';for(let r=0;r<3;r++)for(let c=0;c<3;c++){x.beginPath();arch(x,FW/2+cx(c),cy(r)-WH/2,WW,WH);x.fill()}x.globalCompositeOperation='source-over'},{ppu:250,off:.13,blur:.13,sz:.06});fac.position.set(0,(FH+1.2)/2,0);
 // snow on parapet and sills
 const white='#eef3ff',capR=rng(21);const cap=(w,h,s=1)=>sheet(w,h,x=>{x.fillStyle=white;x.beginPath();x.moveTo(0,h*.15);const n=Math.ceil(w/.35);for(let i=0;i<=n;i++)x.lineTo(i*w/n,h*(.55+.4*Math.sin(i/n*Math.PI)**.4*(.7+.3*capR())));x.lineTo(w,h*.15);for(let i=n;i>=0;i--)x.lineTo(i*w/n,h*(.18*capR()));x.closePath();x.fill()},{ppu:200,blur:.05,off:.05,sz:.02});
 const wins=[],slot={w1:[0,0],w2:[1,0],w3:[2,0],w4:[2,1],w0:[1,1],w8:[0,1],w6:[0,2],w5:[1,2],w7:[2,2]},capt={w1:'Bir dasturxon atrofida',w2:'Shirin suhbat',w3:'Toʻkin dasturxon',w4:'Samimiy tilaklar',w5:'Birga boʻlganimiz — baxt'};
 for(const k in slot){const[c,r]=slot[k],m=plane(WW+.1,(WW+.1)*16/9,new T.MeshBasicMaterial({map:clips[k].tex,transparent:true,depthWrite:false}));m.position.set(cx(c),cy(r),-.14);S1.add(m);const g=glow(5.2,6.4,0xffb45c,0);g.position.set(cx(c),cy(r),.03);wins.push({k,m,g,c,r})}
 S1.add(fac);
 for(const w of wins){S1.add(w.g);const s=cap(WW+.42,.24);s.position.set(cx(w.c),cy(w.r)-WH/2+.02,.12);S1.add(s);if(capt[w.k]){w.p=strip(capt[w.k],{size:w.k==='w5'||w.k==='w1'?.185:.215});w.p.position.set(cx(w.c),cy(w.r)-WH/2-.42,.16);S1.add(w.p)}}
 const rc=cap(FW+.3,.42);rc.position.set(0,FH+.12,.1);S1.add(rc);
 // ground, firs
 const hill=(col,z,y,seed)=>{const r=rng(seed),s=sheet(34,6,x=>{x.fillStyle=col;x.beginPath();x.moveTo(0,0);for(let i=0;i<=34;i++)x.lineTo(i,4+.5*Math.sin(i*.5+seed)+.25*Math.sin(i*1.3));x.lineTo(34,0);x.fill()},{ppu:80});s.position.set(0,y,z);S1.add(s)};
 hill('#c9d6f6',.8,-2.7,2);
 const fir=(x0,y,z,s,col)=>{const f=sheet(3,5,x=>{x.fillStyle=col;x.fillRect(1.36,0,.28,.8);for(const[y,w,h]of[[.6,1.4,1.7],[1.7,1.1,1.6],[2.8,.8,1.9]]){x.beginPath();x.moveTo(1.5-w,y);x.quadraticCurveTo(1.5-w*.3,y+h*.35,1.5,y+h);x.quadraticCurveTo(1.5+w*.3,y+h*.35,1.5+w,y);x.quadraticCurveTo(1.5,y+.22,1.5-w,y);x.fill()}x.fillStyle='rgba(235,242,255,.85)';for(const[y,w]of[[1.65,.5],[2.75,.42],[4,.3]]){x.beginPath();x.moveTo(1.5-w,y);x.quadraticCurveTo(1.5,y+.5,1.5,y+.75);x.quadraticCurveTo(1.5,y+.5,1.5+w,y);x.quadraticCurveTo(1.5+w*.5,y+.2,1.5,y+.05);x.quadraticCurveTo(1.5-w*.5,y+.2,1.5-w,y);x.fill()}},{ppu:120});f.scale.setScalar(s);f.position.set(x0,y,z);S1.add(f)};
 fir(-4.7,1.6,1.4,.95,'#15305e');fir(4.6,1.3,1.8,.85,'#15305e');hill('#8ea4dc',2.4,-4,5);fir(-3.6,-.1,3,.62,'#0d1d42');fir(3.4,-.3,3.2,.7,'#0d1d42');
 // title and finale papers
 const t1=sheet(8,3,x=>txt(x,'Yangi yil',4,1.45,'GV',2.45,GOLD),{ppu:210,off:.12}),t2=strip('kechasi  2027',{size:.78,ppu:230});t1.position.set(-.1,19.5,.3);t2.position.set(0,17.35,.35);S1.add(t1,t2);
 const e1=sheet(8.8,2.4,x=>txt(x,'Yangi yilingiz',4.4,1.15,'GV',1.75,GOLD),{ppu:210,off:.1}),e2=sheet(8.8,2.4,x=>txt(x,'muborak!',4.4,1.15,'GV',1.75,GOLD),{ppu:210,off:.1});e1.position.set(0,21.75,.3);e2.position.set(0,20,.32);
 const e3=sheet(7.4,2.25,x=>{x.fillStyle=CREAM;rr(x,0,0,7.4,2.25,.3);x.fill();x.strokeStyle='#c4922e';x.lineWidth=.045;rr(x,.12,.12,7.16,2.01,.22);x.stroke();txt(x,'Habibullo Shams klinikasi',3.7,1.77,'PF',.42,NAVY);txt(x,'+998 93 963 10 95',3.7,1.13,'MS',.6,RED);txt(x,'t.me/HabibulloShams',3.7,.52,'MS',.38,NAVY)},{ppu:210});e3.position.set(0,17.1,.4);S1.add(e1,e2,e3);
 // fireworks of light
 const fw=[];{const r=rng(77),L=[[-3.3,29,17.35],[3.4,28.6,17.6],[-3.9,23.6,17.95],[3.9,24,18.2],[-2.6,30,18.6],[3,30,18.95],[-4,26,19.25]];L.forEach(([x,y,b],i)=>{const n=80,p=new Float32Array(n*3),d=[];for(let j=0;j<n;j++){const a=r()*6.283,v=.55+r()*.45;d.push([Math.cos(a)*v,Math.sin(a)*v])}const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));const m=new T.Points(g,new T.PointsMaterial({map:glowT,size:.6,transparent:true,depthWrite:false,blending:T.AdditiveBlending,color:[0xffd27a,0xff8a7a,0x9fd0ff][i%3]}));m.frustumCulled=false;S1.add(m);const f=glow(6,6,[0xffd27a,0xff8a7a,0x9fd0ff][i%3],0);f.position.set(x,y,-1);S1.add(f);fw.push({x,y,t:b*B,p,d,g,m,f})})}
 const sn1=snow(S1,420,[-9,9,-2,32,-6,8],.2,31);
 const order={w0:-1,w8:.5,w4:.75,w2:1,w5:1.125,w1:1.25,w3:1.375,w6:1.5,w7:1.625},t0={w0:0,w1:5.1,w2:7.7,w3:10.3,w4:12.9,w5:39,w6:42,w7:42,w8:1};
 const K=[[0,0,7.55,4.5],[.7,0,7.55,4.75],[3.1,0,12.7,17.6],[4.75,0,12.85,18.2],[5.75,cx(0),cy(0)-.32,5],[7.35,cx(0),cy(0)-.32,4.8],[8.25,cx(1),cy(0)-.32,4.8],[9.95,cx(1),cy(0)-.32,5],[10.85,cx(2),cy(0)-.32,5],[12.55,cx(2),cy(0)-.32,4.8],[13.45,cx(2),cy(1)-.32,4.8],[15.7,cx(2),cy(1)-.2,4.2],
  [38.9,0,cy(2)-.32,5.3],[41.9,0,cy(2)-.3,4.7],[44.3,0,8.1,18.4],[45.3,0,8.3,18.5],[47.4,0,22.35,17.8],[52.6,0,22.4,17.3]];
 upd.a=async t=>{let i=0;while(i<K.length-2&&t>=K[i+1][0])i++;const a=K[i],b=K[i+1],u=eio(seg(t,a[0],b[0])),l=(k)=>lerp(a[k],b[k],u);const h=Math.exp(lerp(Math.log(a[3]),Math.log(b[3]),u));
  cam.position.set(l(1)+.03*Math.sin(t*.7),l(2)+.03*Math.sin(t*.9),dist(h));cam.lookAt(l(1),l(2),0);
  if(COVER){cam.position.set(0,19.45,dist(25.6));cam.lookAt(0,19.45,0)}
  for(const w of wins){const on=t>20?1:eo(seg(t,order[w.k]*B,order[w.k]*B+.45)),fl=1+.05*Math.sin(7.3*t+w.c)*Math.sin(3.1*t+w.r);w.m.material.color.setRGB(lerp(.02,1,on),lerp(.03,1,on),lerp(.09,1,on));w.g.material.opacity=.3*on*fl;
   // only decode the clips the lens can see
   const vh=COVER?99:h/2+2.2,vw=h*W/H/2+1.4;if(on>.01&&Math.abs(cx(w.c)-cam.position.x)<vw&&Math.abs(cy(w.r)-cam.position.y)<vh)await clips[w.k].set(t,t0[w.k]);
   if(w.p){const s=t0[w.k]+(w.k==='w5'?.45:.25),u=t>s+30?1:seg(t,s,s+.55),q=back(u);const late=t>42&&w.k!=='w5';w.p.visible=u>0&&!late;w.p.scale.set(Math.max(.001,q),1,1);if(w.k==='w5')op(w.p,u?1-seg(t,42.2,42.8):0)}}
  const A=seg(t,1.75,2.5),A2=seg(t,2.4,2.95),off=t<10?1-seg(t,5,5.5):0;op(t1,A*off);t1.scale.setScalar(.85+.15*back(A));op(t2,A2>0?off:0);t2.scale.set(Math.max(.001,back(A2)),1,1);
  const E=(g,a,d=.6)=>{const u=seg(t,a,a+d);op(g,u);g.scale.setScalar(.8+.2*back(u))};const fin=t>40;for(const g of[e1,e2,e3])g.visible=false;if(fin){E(e1,46.4);E(e2,46.85);E(e3,47.6);if(COVER)e3.visible=false}
  lg.material.opacity=fin?seg(t,45.9,46.8):0;lg.visible=fin;
  for(const f of fw){const u=t-f.t,on=u>=0&&u<1.9;f.m.visible=on;f.f.visible=on;if(!on)continue;const r=3.0*(1-Math.exp(-u*3.2));f.d.forEach(([a,b],j)=>{f.p[j*3]=f.x+a*r;f.p[j*3+1]=f.y+b*r-.5*u*u;f.p[j*3+2]=-1.2});f.g.attributes.position.needsUpdate=true;f.m.material.opacity=(1-u/1.9)**.8;f.m.material.size=.75*(1-.5*u/1.9);f.f.material.opacity=.7*Math.exp(-u*5)}
  sn1(t);return S1};
 // ===== S2 ring of lanterns
 bgSky(S2,'#0b1238','#1d2c6b',-22,60,60,0);
 const flakes=[];{const r=rng(5);for(let i=0;i<9;i++){const s=2+r()*2.6,f=sheet(s*2,s*2,x=>flake(x,s,s,s*.95,i%2?'#2c3f86':'#3a509c'),{ppu:60});f.position.set(-7+r()*14,-7+r()*17,-9-r()*8);S2.add(f);flakes.push(f)}}
 const warm=glow(17,17,0xff9d45,.55);warm.position.set(0,.6,-6);S2.add(warm);
 const RN=8,RR=4.6,CW=2.1,CH=3.6,ring=[];
 const frame=()=>sheet(CW+.5,CH+1.5,x=>{const w=CW+.5;x.fillStyle=RED;rr(x,0,.55,w,CH+.5,.24);x.fill();x.fillStyle='#d9a441';x.fillRect(.5,CH+1.0,w-1,.16);x.fillRect(.85,CH+1.16,w-1.7,.12);x.fillRect(w/2-.03,CH+1.25,.06,.25);x.fillRect(.5,.42,w-1,.16);x.fillRect(w/2-.05,.2,.1,.25);for(let i=-3;i<=3;i++)x.fillRect(w/2+i*.035-.01,0,.02,.24);
   x.strokeStyle='#e9bd5f';x.lineWidth=.035;rr(x,.1,.65,w-.2,CH+.3,.17);x.stroke();x.globalCompositeOperation='destination-out';rr(x,.25,.8,CW,CH,.1);x.fill();x.globalCompositeOperation='source-over'},{ppu:230,off:.07,blur:.07,sz:.02});
 const proto=frame();
 for(let i=0;i<RN;i++){const g=new T.Group(),m=plane(CW+.06,(CW+.06)*16/9,new T.MeshBasicMaterial({map:clips['r'+i].tex,transparent:true,depthWrite:false}));m.position.set(0,.05,-.04);const f=proto.clone();f.children=[];f.clear();const ff=plane(proto.w+.6,proto.h+.6,proto.face.material.clone()),sh=plane(proto.w+.6,proto.h+.6,proto.shadow.material.clone());sh.position.copy(proto.shadow.position);sh.position.z=-.02;g.add(m,sh,ff);S2.add(g);ring.push({g,m,ff,sh})}
 const rcap=[[6,8,'Qorbobo va Qorqiz'],[8,11,'Oʻyin va kulgi']].map(([a,b,s])=>{const p=strip(s,{size:.25});p.position.set(0,-2.62,RR+.35);S2.add(p);return{a:a*B,b:b*B,p}});
 const sn2=snow(S2,160,[-6,6,-6,7,-6,7],.13,41,0xffe2b0);
 upd.b=async t=>{const u=(t-6*B)/B,k=Math.floor(u),f=u-k,step=k+eio(seg(f,.72,1.0)),spin=(step+(f-.4)*.06)*Math.PI/4;
  const h=6.5-.35*seg(t,6*B,11*B),d=dist(h);cam.position.set(0,1.15,RR+d);cam.lookAt(0,-.05,RR);
  for(let i=0;i<RN;i++){const a=i*Math.PI/4-spin,c=Math.cos(a),s=Math.sin(a),r=ring[i],lift=eo(cl(1-Math.abs(Math.atan2(s,c))/.45));r.g.position.set(s*(RR+lift*.25),.12*Math.sin(t*1.1+i),c*(RR+lift*.25));r.g.rotation.set(0,c>=0?a*.85:a+Math.PI,.012*Math.sin(t*1.3+i*2));
   const L=lerp(.16,1,((c+1)/2)**1.6);r.m.material.color.setRGB(L,L,L*1.03);r.ff.material.color.setRGB(L,L,L);const o=Math.round((c+1)*100)*4;r.m.renderOrder=o;r.sh.renderOrder=o+1;r.ff.renderOrder=o+2;r.g.visible=true;if(c>-.3)await clips['r'+i].set(t,(6+i)*B);else if(clips['r'+i].f<0)await clips['r'+i].set(0,0)}
  flakes.forEach((f,i)=>f.rotation.z=.05*t*(i%2?1:-1));
  for(const c of rcap){const a=seg(t,c.a+.35,c.a+.85);c.p.visible=a>0&&t<c.b;c.p.scale.set(Math.max(.001,back(a)),1,1);for(const m of c.p.children)m.renderOrder=m===c.p.face?1002:1001}sn2(t);return S2};
 // ===== S3 the gift box
 bgSky(S3,'#1a0a1e','#4a1530',-20,60,60,0);{const r=rng(6);for(let i=0;i<8;i++){const s=1.6+r()*2.2,f=sheet(s*2,s*2,x=>flake(x,s,s,s*.95,i%2?'#5d1f3c':'#6f2745'),{ppu:60});f.position.set(-6+r()*12,-6+r()*15,-7-r()*7);S3.add(f)}}
 const burst=glow(13,15,0xffc46a,0);burst.position.set(0,-1.2,-1.5);S3.add(burst);
 const rays=[];for(let i=0;i<11;i++){const r=sheet(.9,9,x=>{const g=x.createLinearGradient(0,0,0,9);g.addColorStop(0,'rgba(255,214,130,.65)');g.addColorStop(1,'rgba(255,214,130,0)');x.fillStyle=g;x.beginPath();x.moveTo(.4,0);x.lineTo(.5,0);x.lineTo(.9,9);x.lineTo(0,9);x.fill()},{ppu:50,rim:0,shadow:0});const p=new T.Group();r.position.y=4.5;p.add(r);p.position.set(0,-2.6,-1.3);p.rotation.z=(i-5)*.2;S3.add(p);rays.push([r,p,i])}
 const bk=sheet(3.6,.5,x=>{x.fillStyle='#6d0f1c';x.fillRect(0,0,3.6,.5)},{ppu:160});bk.position.set(0,-2.55,-.9);S3.add(bk);
 const gc3=['g0','g1','g2'].map((k,i)=>{const g=new T.Group(),m=plane(2.36,2.36*16/9,new T.MeshBasicMaterial({map:clips[k].tex,transparent:true,depthWrite:false})),f=sheet(2.6,4.44,x=>{x.fillStyle=CREAM;rr(x,0,0,2.6,4.44,.12);x.fill();x.globalCompositeOperation='destination-out';rr(x,.13,.13,2.34,4.18,.06);x.fill();x.globalCompositeOperation='source-over';flake(x,.1,4.34,.2,'#c4922e');flake(x,2.5,.1,.2,'#c4922e')},{ppu:230});m.position.z=-.03;g.add(m,f);S3.add(g);return{g,m,f,k,t:(11.75+i*(STORY?(i>1?9:.5):1))*B}});
 const box=sheet(3.6,2.6,x=>{x.fillStyle=RED;x.fillRect(0,0,3.6,2.6);x.fillStyle='#d9a441';x.fillRect(1.6,0,.4,2.6);x.fillRect(0,1.1,3.6,.34);for(const[a,b]of[[.75,1.9],[2.85,1.9],[.75,.5],[2.85,.5]])flake(x,a,b,.3,'#cf5560')},{ppu:200,off:.12});box.position.set(0,-3.9,.6);S3.add(box);
 const lid=sheet(4,1.7,x=>{x.fillStyle='#bf2a39';x.fillRect(0,0,4,.7);x.fillStyle='#e3b253';x.fillRect(1.8,0,.4,.7);x.beginPath();x.ellipse(1.5,1.1,.52,.3,-.45,0,7);x.ellipse(2.5,1.1,.52,.3,.45,0,7);x.fill();x.beginPath();x.arc(2,.92,.2,0,7);x.fill();x.fillStyle='#8f6417';x.beginPath();x.ellipse(1.45,1.12,.26,.12,-.45,0,7);x.fill();x.beginPath();x.ellipse(2.55,1.12,.26,.12,.45,0,7);x.fill()},{ppu:200});S3.add(lid);
 const gcap=strip('Sovgʻalar ham bor!',{size:.3});gcap.position.set(0,-3.35,1.6);S3.add(gcap);
 const sn3=snow(S3,150,[-5,5,-6,6,-4,3],.12,43,0xffd9a0);
 upd.c=async t=>{const s=11*B,o=s+2*BT,h=lerp(9.6,8.5,eio(seg(t,s,15*B)));cam.position.set(0,-.4,dist(h));cam.lookAt(0,-.4,0);
  const shake=t<o?.035*Math.sin(t*38)*seg(t,s+.5,o):0,u=eo(seg(t,o,o+.8));lid.position.set(shake+u*3.6,-2.35+u*5.2-3.5*u*u*(t>o?seg(t,o+.2,o+1.2):0),.8);lid.rotation.z=shake-u*1.3;const lo=1-seg(t,o+.5,o+1);op(lid,lo);
  const L=eo(seg(t,o,o+.6))*(1+.05*Math.sin(t*6.1));burst.material.opacity=.95*L;for(const[r,p,i]of rays){op(r,.85*L*(.6+.4*Math.sin(t*1.7+i*2.1)));p.rotation.z=(i-5)*.2+.04*Math.sin(t*.6+i)}
  const drop=eio(seg(t,gc3[0].t-.2,gc3[0].t+.7));box.position.y=-3.9-drop*1.0;bk.position.y=-2.55-drop*1.0;
  for(const[i,c]of gc3.entries()){const a=t-c.t;c.g.visible=a>-.35;if(!c.g.visible)continue;const e=eio(seg(a,-.35,.45)),n=gc3[i+1],q=n?eio(seg(t,n.t-.3,n.t+.4)):0,sd=i%2?1:-1;const x=Math.sin(e*Math.PI)*sd*1.1+q*sd*1.75,y=lerp(-3.6,.55,e)+Math.sin(e*Math.PI)*.9+q*1.0,z=lerp(-.6,.9,e)-q*2.6;c.g.position.set(x,y+.04*Math.sin(t*1.4+i),z);c.g.scale.setScalar(lerp(.18,1.18,e));c.g.rotation.set(0,(1-e)*sd*2.2+q*sd*-.35,lerp(sd*.9,sd*.02,e)+q*sd*-.13);const v=1-.5*q;c.m.material.color.setRGB(v,v,v);c.f.face.material.color.setRGB(v,v,v);const ro=e<.35?1:10+i*5;c.m.renderOrder=ro;c.f.shadow.renderOrder=ro+1;c.f.face.renderOrder=ro+2;await clips[c.k].set(t,c.t)}
  for(const m of box.children)m.renderOrder=m===box.face?6:5;for(const m of lid.children)m.renderOrder=m===lid.face?8:7;
  const a=seg(t,gc3[0].t+.5,gc3[0].t+1);gcap.visible=a>0;gcap.scale.set(Math.max(.001,back(a)),1,1);for(const m of gcap.children)m.renderOrder=m===gcap.face?42:41;sn3(t);return S3};
 // ===== curtain + vignette, in camera space
 for(const S of[S1,S2,S3]){const g=new T.Group();const half=s=>{const p=sheet(6,18,x=>{x.fillStyle='#0c1640';x.fillRect(0,0,6,18);x.globalCompositeOperation='destination-out';const r=rng(9);for(let i=0;i<14;i++){flake(x,4.72+(i%2)*.72+r()*.12,5.9+i*.46,.2+r()*.17,'#000')}x.globalCompositeOperation='source-over'},{ppu:200,off:.03,blur:.05,sz:.01});p.children.forEach((m,i)=>{m.renderOrder=3000-i;m.material.depthTest=false});const b=plane(6,18,new T.MeshBasicMaterial({color:0xe0a050,transparent:true,depthTest:false}));b.renderOrder=2998;b.position.z=-.02;p.add(b);g.add(p);return p};const l=half(-1),r=half(1);r.scale.x=-1;r.children.forEach(m=>m.material.side=T.DoubleSide);
  const[vc,vx]=ctxOf(270,480),vg=vx.createRadialGradient(135,230,150,135,240,330);vg.addColorStop(0,'rgba(2,4,16,0)');vg.addColorStop(1,'rgba(2,4,16,.62)');vx.fillStyle=vg;vx.fillRect(0,0,270,480);const hh=2*10*Math.tan(FOV*Math.PI/360),v=plane(hh*W/H,hh,basic(texOf(vc),{depthTest:false}));v.renderOrder=2000;g.add(v);S.add(g);fr.push({S,g,l,r})}
}
const cuts=[6*B,11*B,15*B];
// 20 s story cut: [story start, film start, lens shift in px]; content is drawn at 85 % to stay clear of the app's top and bottom bars
const COVER=new URLSearchParams(location.search).has('cover'); // still for the video cover; title and logo sit inside the 3:4 grid crop
const STORY=new URLSearchParams(location.search).has('story'),SEG=[[0,0,-60],[5.2,18.2,115],[7.8,28.6,60],[13,44.2,60]],ZM=.85;
window.renderT=async t=>{const st=t;let sg;if(STORY){sg=SEG.filter(s=>t>=s[0]-1e-6).pop();t=t-sg[0]+sg[1]+1e-6;cam.zoom=ZM;cam.setViewOffset(W,H,0,sg[2],W,H)}const S=await(t<cuts[0]?upd.a:t<cuts[1]?upd.b:t<cuts[2]?upd.c:upd.a)(t);cam.updateMatrixWorld();
 const f=fr.find(q=>q.S===S);f.g.position.copy(cam.position).add(new T.Vector3(0,0,-10).applyQuaternion(cam.quaternion));f.g.quaternion.copy(cam.quaternion);let c=0;const ct=STORY?st:t;for(const k of STORY?SEG.slice(1).map(s=>s[0]):cuts)c=Math.max(c,ct<k?eio(seg(ct,k-.42,k-.04)):1-eio(seg(ct,k+.06,k+.55)));if(STORY){f.g.scale.setScalar(1/ZM);f.g.position.add(new T.Vector3(0,-sg[2]/H*20*Math.tan(FOV*Math.PI/360)/ZM,0).applyQuaternion(cam.quaternion))}
 f.l.visible=f.r.visible=c>.001;f.l.position.set(-3-3.6*(1-c),0,.1);f.r.position.set(3+3.6*(1-c),0,.1);
 R.render(S,cam)};
window.grab=q=>R.domElement.toDataURL('image/jpeg',q);
build().then(()=>{window.READY=true}).catch(e=>{window.ERR=e.stack||String(e)});
