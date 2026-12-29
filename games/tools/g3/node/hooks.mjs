// three 와 shared 의 별명을 풀어 주는 길잡이
import path from 'path'; import {pathToFileURL,fileURLToPath} from 'url'; const G=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../../..'), V=pathToFileURL(G+'/shared/vendor/').href;
export async function resolve(s,c,next){ if(s==='three') s=V+'three.module.js'; else if(s==='three/webgpu'||s==='three/tsl') s=V+'three.module.js'; else if(s.startsWith('three/addons/')) s=V+'addons/'+s.slice(13); else if(s.startsWith('.')&&c.parentURL){ const u=new URL(s,c.parentURL).href; if(u.includes('/games/g3/shared/')) s=u.replace('/games/g3/shared/','/games/shared/') } return next(s,c) }
export async function load(u,c,next){ if(u.startsWith('file:')&&/\.js$/.test(u)) return next(u,{...c,format:'module'}); return next(u,c) }
