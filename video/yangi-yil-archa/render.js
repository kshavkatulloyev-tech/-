const{chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const[,,N,part,parts,W,out,lang,list]=process.argv;
(async()=>{const srv=http.createServer((q,s)=>{const f=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{const t={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.json':'application/json','.png':'image/png','.ttf':'font/ttf'}[path.extname(f)]||'';s.writeHead(e?404:200,{'content-type':t});s.end(d)})}).listen(0);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage();p.on('console',m=>m.type()=='error'&&console.log(m.text()));p.on('pageerror',e=>console.log('PE',e.message));
await p.goto(`http://localhost:${srv.address().port}/scene.html?w=${W}&t=${lang}`);await p.waitForFunction('window.ready',null,{timeout:40000});fs.mkdirSync(out,{recursive:true});
const fr=list?list.split(',').map(Number):[...Array(+N).keys()].filter(i=>i%parts==part);
for(const i of fr){const f=`${out}/${String(i).padStart(4,'0')}.jpg`;if(fs.existsSync(f)&&!list)continue;const t=Date.now();const d=await p.evaluate(u=>draw(u),i/N);fs.writeFileSync(f+'.t',Buffer.from(d.split(',')[1],'base64'));fs.renameSync(f+'.t',f);if(list)console.log(i,Date.now()-t)}
await b.close();srv.close()})()
