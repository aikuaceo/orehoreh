import './kept.js';
const mem={};
export function load(key, fallback=null){ try{ const s=localStorage.getItem('jikyeo.'+key); if(s) return JSON.parse(s) }catch{} return mem[key] ?? fallback }
export function store(key, value){ mem[key]=value; try{ localStorage.setItem('jikyeo.'+key, JSON.stringify(value)) }catch{} }
export function clear(key){ delete mem[key]; try{ localStorage.removeItem('jikyeo.'+key) }catch{} }
export function bootWithHot(getState, start){ const h=window.claude?.hot; try{ h?.snapshot?.(getState) }catch{} if(h?.ready) h.ready(d=>start(d||{})); else start(h?.data||{}) }
