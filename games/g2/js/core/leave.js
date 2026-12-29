// 떠난 그리는이(WebGLRenderer)를 창고의 그림·모양·재질이 붙들고 있지 않게 한다.
// three 는 그림칩에 올린 것마다 'dispose' 듣는이를 하나씩 달고, renderer.dispose() 는 그것을 떼지 않는다. 임무가 끝나도 남겨 두는 자료(총 그림, 옷, 탈것 …)에
// 옛 그리는이와 화면판이 줄줄이 매달려 임무마다 메모리가 쌓였다. 여는 동안 듣는이가 달린 것을 적어 두었다가, 떠날 때 한 번씩 알려 스스로 떼게 한다.
// 자료는 그대로 남으므로 다음 임무가 다시 올리면 된다.
//   const kept=tracker();   …   (다 그린 뒤, 그림판을 놓기 전에) kept.end()
import * as THREE from 'three';
const P=THREE.EventDispatcher.prototype, add0=P.addEventListener, open=new Set();
P.addEventListener=function(type,f){ if(type==='dispose') for(const t of open) t.add(this); return add0.call(this,type,f) };
export function tracker(){
  const seen=new WeakSet(), L=[], t={
    add(o){ if(!seen.has(o)){ seen.add(o); L.push(new WeakRef(o)) } },
    end(){ if(!open.delete(t)) return 0; let n=0; for(const r of L){ const o=r.deref(); if(!o) continue; try{ o.dispatchEvent({type:'dispose'}); n++ }catch(e){ console.warn('[놓기]',e.message) } } L.length=0; return n } };
  open.add(t); return t }
