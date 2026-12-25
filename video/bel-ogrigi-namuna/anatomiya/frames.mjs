// Renders single frames of index.html: node frames.mjs <outDir> <scale> <workers> t1,t2,...   or   0:12:30 (from:to:fps)
// Finished frames are skipped, so an interrupted render continues where it stopped.
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import {pathToFileURL} from 'node:url';
const root=process.env.EXPLAINER_ROOT||path.join(process.env.XDG_CACHE_HOME||path.join(os.homedir(),'.cache'),'doorlessai/explainer-video');
const imp=f=>import(pathToFileURL(path.join(root,'core/render',f)));
const {startStaticServer,REPO_ROOT}=await imp('server.mjs'), {launchHeadlessBrowser,resolveTargetUrl}=await imp('browser.mjs');
const [out,scale='1',workers='1',spec]=process.argv.slice(2); fs.mkdirSync(out,{recursive:true});
let ts; if(spec.includes(':')){const [a,b,f]=spec.split(':').map(Number); ts=Array.from({length:Math.round((b-a)*f)},(_,i)=>a+i/f);} else ts=spec.split(',').map(Number);
const r=resolveTargetUrl(path.join(import.meta.dirname,'index.html'),'',REPO_ROOT), srv=await startStaticServer({rootDir:REPO_ROOT,extraMount:r.extraMount});
let next=0, failed=false;
await Promise.all(Array.from({length:+workers},async()=>{ const b=await launchHeadlessBrowser(); try{
  const p=await (await b.newContext({viewport:{width:1080,height:1920},deviceScaleFactor:+scale})).newPage();
  p.on('pageerror',e=>{failed=true;console.error('PAGE',e.message)}); p.on('console',m=>m.type()==='error'&&console.error(m.text().slice(0,600)));
  await p.goto(`${srv.baseUrl}${r.urlPath}?aspect=9%3A16&capture=1`); await p.waitForFunction(()=>window.READY===true&&window.seekTo,null,{timeout:60000});
  while(next<ts.length&&!failed){ const i=next++, f=path.join(out,`f_${String(i).padStart(4,'0')}.jpg`); if(fs.existsSync(f)) continue;
    await p.evaluate(t=>window.seekTo(t),ts[i]); fs.writeFileSync(f+'.tmp',await p.screenshot({type:'jpeg',quality:93,timeout:120000})); fs.renameSync(f+'.tmp',f); }
 } finally { await b.close(); } }));
await srv.close(); process.exit(failed?1:0);
