// 진동: 필살기처럼 큰 순간에 전화기를 울린다.
//   설치한 앱에서는 전화기 다리(OrehPhone.buzz)가 세기까지 받아 울린다. 그 밖(브라우저)에서는 navigator.vibrate 가 되는 곳에서만 울리고, 세기는 길이로 흉내 낸다.
//   아이폰의 브라우저에는 진동 기능이 없다(can 이 거짓이라 설정에도 나오지 않는다).
//   무늬: [[밀리초, 세기 0~1], …]  세기 0 은 쉼.   buzz.play(BUZZ.burst) · buzz.set(false) · buzz.stop()
export const BUZZ={
  open:[[60,.25],[45,0],[80,.4],[45,0],[120,.6]],          // 필살기를 여는 순간: 차오른다
  cut:[[40,.7]],                                             // 한 번 벤다
  beast:[[70,.9],[35,0],[90,.5]],                            // 사신 하나가 내려친다
  twin:[[70,.9],[35,0],[190,.6]],                            // 한 사신이 내려치고 곧바로 땅이 솟는다
  burst:[[230,1],[50,0],[150,.7],[60,0],[110,.4]],          // 마지막에 터진다
};
let on=true, armed=false, until=0;
const phone=()=>globalThis.OrehPhone, web=()=>typeof navigator!=='undefined'&&typeof navigator.vibrate==='function';
export const buzz={
  /** 이 기기에서 울릴 길이 있는가(설정에 줄을 보일지) */
  get can(){ return typeof phone()?.buzz==='function'||web()&&!!globalThis.matchMedia?.('(pointer: coarse)')?.matches },
  get on(){ return on }, set(v){ on=!!v; if(!on) this.stop() },
  play(p){ if(!on||!p||!p.length||globalThis.document?.hidden) return false; let sum=0; for(const q of p) sum+=q[0]; if(!(sum>0)||sum>4000) return false;
    try{ const P=phone();
      if(typeof P?.buzz==='function'){ P.buzz(JSON.stringify(p.map(([ms,k])=>[Math.round(ms),Math.round(Math.max(0,Math.min(1,k))*255)]))); until=performance.now()+sum; return true }
      if(!web()||!armed) return false;                                                                       // 브라우저는 화면을 한 번 누른 뒤에만 울릴 수 있다
      const v=[]; let gap=0; for(const [ms,k] of p){ if(!(k>0)){ gap+=ms; continue } const d=Math.max(12,Math.round(ms*(.45+.55*k))); /* 세기를 못 주니 여린 것은 짧게 */ if(v.length) v.push(Math.round(gap)); else if(gap>0) v.push(0,Math.round(gap)); v.push(d); gap=ms-d }
      until=performance.now()+sum; return v.length?navigator.vibrate(v)!==false:false
    }catch{ return false } },
  /** 싸움이 서거나 화면이 가려지면 울리던 것도 멈춘다 */
  stop(){ try{ if(performance.now()<until){ const P=phone(); if(typeof P?.buzz==='function') P.buzz('[]'); else if(web()&&armed) navigator.vibrate(0) } }catch{} until=0 },
};
if(typeof addEventListener==='function'){ addEventListener('pointerdown',()=>{ armed=true },{capture:true,passive:true}); globalThis.document?.addEventListener('visibilitychange',()=>{ if(document.hidden) buzz.stop() }) }
