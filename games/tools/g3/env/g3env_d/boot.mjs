// 브라우저 없이 무대 코드를 부른다(그림은 1x1 대역). check.mjs 와 pv.mjs 가 함께 쓴다
import fs from 'fs'; import path from 'path'; import { fileURLToPath, pathToFileURL } from 'url'; import { registerHooks } from 'node:module';
export const G=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../../../..'), g3=G+'/g3/';
const vend=[g3+'shared/vendor/three.module.js',G+'/shared/vendor/three.module.js'].find(f=>fs.existsSync(f));
registerHooks({resolve(sp,ctx,next){ if(sp==='three') return next(pathToFileURL(vend).href,ctx); if(sp.startsWith('three/addons/')) return next(pathToFileURL(path.dirname(vend)+'/addons/'+sp.slice(13)).href,ctx); if(/^\.\.?\//.test(sp)&&ctx.parentURL){ const u=new URL(sp,ctx.parentURL).href; if(u.includes('/g3/shared/')) return next(u.replace('/g3/shared/','/shared/'),ctx) } return next(sp,ctx) }});
export const THREE=await import(pathToFileURL(vend));
globalThis.fetch=async(u)=>{ const f=path.resolve(g3,String(u)); if(!fs.existsSync(f)) return {ok:false}; const t=fs.readFileSync(f,'utf8'); return {ok:true,json:async()=>JSON.parse(t)} };
globalThis.Image=class{ set src(v){ setTimeout(()=>this.onerror&&this.onerror(),0) } };
THREE.TextureLoader.prototype.load=function(u,ok){ const t=new THREE.DataTexture(new Uint8Array([128,128,128,255]),1,1); setTimeout(()=>ok&&ok(t),0); return t };
export const warn=[]; console.warn=(...a)=>warn.push(a.join(' ')); console.error=(...a)=>warn.push('E '+a.join(' '));
export const { buildEnv }=await import(pathToFileURL(g3+'js/world/env.js')); export const { Stage }=await import(pathToFileURL(g3+'js/world/kit.js')); export const { Mesher, toGeometry, rgb, rng }=await import(pathToFileURL(g3+'js/world/mesh.js'));
