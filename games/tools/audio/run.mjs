// 소리 시험용 브라우저 실행기: node run.mjs <폴더(games 기준)> <페이지> [최대 초] [--click]
// 페이지가 window.DONE=true 를 세우면 window.R 을 찍고 끝난다.
import {createRequire} from 'module'; import {spawn} from 'child_process'; import path from 'path'; import {fileURLToPath} from 'url'; import net from 'net';
const H=path.dirname(fileURLToPath(import.meta.url)), T=path.resolve(H,'../../test'); let pw; for(const b of ['/usr/local/lib/node_modules/','/usr/lib/node_modules/','/opt/']){try{pw=createRequire(b)('playwright');break}catch{}} if(!pw) pw=(await import('playwright'));
const [dir,pg,sec='50',...rest]=process.argv.slice(2);
const port=await new Promise(r=>{const s=net.createServer().listen(0,'127.0.0.1',()=>{const p=s.address().port;s.close(()=>r(p))})});
const srv=spawn('node',[path.join(T,'serve.mjs'),dir,String(port)]); await new Promise(r=>srv.stdout.once('data',r));
const b=await pw.chromium.launch({args:['--autoplay-policy=no-user-gesture-required']}); const page=await (await b.newContext({viewport:{width:500,height:400}})).newPage(); let errs=0;
page.on('console',m=>{ if(m.type()==='error') errs++; console.log('['+m.type()+']',m.text().slice(0,400)) }); page.on('pageerror',e=>{errs++;console.log('[pageerror]',String(e.stack||e).slice(0,600))}); page.on('response',r=>{if(r.status()>=400){errs++;console.log('[http '+r.status()+']',r.url())}});
await page.goto(`http://127.0.0.1:${port}/${pg}`); if(rest.includes('--click')) await page.mouse.click(50,50);
const t0=Date.now(); let done=false; while(Date.now()-t0<+sec*1000){ done=await page.evaluate(()=>window.DONE===true); if(done) break; await new Promise(r=>setTimeout(r,200)) }
console.log(done?'done':'TIME OUT',((Date.now()-t0)/1000).toFixed(1)+'s'); console.log(JSON.stringify(await page.evaluate(()=>window.R),null,rest.includes('--pretty')?1:0)); console.log('errors',errs); await b.close(); srv.kill(); process.exit(errs||!done?1:0);
