const http=require('http'),fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const S=__dirname,T='/root/lemo-opuscar/node_modules/three';
const W={w1:['TIZZA OG‘RIG‘I',0xffffff,0xc8433a,118],w2:['ARTROZ',0xff5b3d,0x8e1f16,170],w3:['YEMIRILADI',0xffa24a,0x9a4a14,140],w4:['NERV YO‘Q',0xffd84f,0x9c7414,150],w5:['TORAYADI',0xffa24a,0x9a4a14,150],w6:['O‘SIMTA',0xff5b3d,0x8e1f16,160],w7:['OG‘RIQ',0xff4a36,0x86150f,170]};
(async()=>{const s=http.createServer((q,r)=>{const u=q.url.split('?')[0];const f=u.startsWith('/three/')?T+u.slice(6):S+u;if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('.js')?'text/javascript':f.endsWith('.html')?'text/html':'application/octet-stream'});r.end(fs.readFileSync(f))}).listen(8123);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:1000,height:300}});p.on('console',m=>console.log(m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8123/letters.html');await p.waitForFunction('window.ready',{timeout:40000});const N=+process.argv[2]||60;
for(const k in W){fs.mkdirSync(`${S}/let/${k}`,{recursive:true});await p.evaluate(a=>build(...a),W[k]);for(let i=0;i<N;i++){const d=await p.evaluate(t=>draw(t),process.argv[3]?+process.argv[3]:i/30);fs.writeFileSync(`${S}/let/${k}/${String(i).padStart(3,'0')}.png`,Buffer.from(d.split(',')[1],'base64'))}console.log(k)}
await b.close();s.close()})()
