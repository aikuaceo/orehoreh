// 화면 맞추기. 가로 게임은 세로로 든 휴대폰에서 90도 돌려 보여 주고, 세로 게임은 넓은 화면에서 가운데에 놓는다.
// 쓰는 법:
//   const stage = createStage(document.getElementById('stage'), {mode:'landscape'});   // 또는 'portrait'
//   stage.w, stage.h : 무대의 CSS 픽셀 크기 (항상 가로 게임은 w>h, 세로 게임은 h>w 기준)
//   stage.toLocal(e.clientX, e.clientY) -> {x,y} : 돌아간 상태를 되돌린 무대 안 좌표. 포인터 이벤트는 반드시 이것을 거친다.
//   stage.onResize(fn)
// CSS 단위: 무대 요소에 --u 가 잡힌다. 가로 게임은 높이 390, 세로 게임은 너비 390 을 기준으로 1px 에 해당한다.
//   예) font-size:calc(14*var(--u)); width:calc(120*var(--u))
export function createStage(el, {mode='landscape', minAspect, maxAspect}={}){
  const land = mode==='landscape', lo = minAspect ?? (land?1.55:0.44), hi = maxAspect ?? (land?2.35:0.66);
  const s = {el, mode, w:0, h:0, rot:0, u:1, _cb:new Set()};
  function fit(){
    const W=document.documentElement.clientWidth||innerWidth, H=innerHeight; let rot=0, w=W, h=H;
    if(land && H>W*1.05){ rot=90; w=H; h=W }
    const a=w/h; if(a>hi) w=Math.round(h*hi); else if(a<lo) h=Math.round(w/lo);
    s.w=w; s.h=h; s.rot=rot; s.u=land?h/390:w/390; s.W=W; s.H=H;
    Object.assign(el.style,{position:'fixed',left:'50%',top:'50%',width:w+'px',height:h+'px',overflow:'hidden',transform:`translate(-50%,-50%) rotate(${rot}deg)`,transformOrigin:'50% 50%',touchAction:'none'});
    el.style.setProperty('--u', s.u+'px'); el.dataset.rot=rot; for(const f of s._cb) f(s);
  }
  s.toLocal=(cx,cy)=>{ const dx=cx-s.W/2, dy=cy-s.H/2; return s.rot ? {x:dy+s.w/2, y:-dx+s.h/2} : {x:dx+s.w/2, y:dy+s.h/2} };
  s.onResize=f=>{ s._cb.add(f); f(s); return ()=>s._cb.delete(f) };
  s.fit=fit; fit(); addEventListener('resize',fit); addEventListener('orientationchange',()=>setTimeout(fit,120)); return s;
}
