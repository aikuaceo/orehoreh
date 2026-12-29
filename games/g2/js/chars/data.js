// 사람 자료(동작·몸)를 불러온다. 만드는 쪽은 tools/g2/chars/pack.py
import {loadBin} from '../../shared/bin.js';
const T={i1:Int8Array,u1:Uint8Array,i2:Int16Array,u2:Uint16Array,u4:Uint32Array,f4:Float32Array}, cache=new Map();
export const BASE=new URL('../../assets/chars/',import.meta.url).href;
export function loadPack(file){ const url=/^https?:|^\//.test(file)?file:BASE+file; if(!cache.has(url)) cache.set(url,(async()=>{ const u=await loadBin(url), ab=u.byteOffset%4?u.slice().buffer:u.buffer, off=u.byteOffset%4?0:u.byteOffset, n=new DataView(ab,off).getUint32(0,true); const m=JSON.parse(new TextDecoder().decode(new Uint8Array(ab,off+4,n))), base=off+4+n; m.get=k=>{ const a=m.arrays[k]; return a?new T[a[0]](ab,base+a[1],a[2]):null }; return m })().catch(e=>{ cache.delete(url); throw e })); return cache.get(url) }
