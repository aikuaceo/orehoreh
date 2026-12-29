// 저장. 브라우저 저장소가 막혀 있어도 게임은 돌아가야 한다.
// 이 저장은 한 기기, 한 브라우저에만 남는다.
const mem={};
export function load(key, fallback=null){ try{ const s=localStorage.getItem('jikyeo.'+key); if(s) return JSON.parse(s) }catch{} return mem[key] ?? fallback }
export function store(key, value){ mem[key]=value; try{ localStorage.setItem('jikyeo.'+key, JSON.stringify(value)) }catch{} }
export function clear(key){ delete mem[key]; try{ localStorage.removeItem('jikyeo.'+key) }catch{} }
// 페이지가 새 판으로 바뀔 때 하던 상태를 이어 준다. getState 는 순수 JSON 을 돌려준다. start(state|{}) 로 시작한다.
export function bootWithHot(getState, start){ const h=window.claude?.hot; try{ h?.snapshot?.(getState) }catch{} if(h?.ready) h.ready(d=>start(d||{})); else start(h?.data||{}) }
