// 화면 맞추기. 가로 게임은 세로로 든 휴대폰에서 90도 돌려 보여 주고, 세로 게임은 넓은 화면에서 가운데에 놓는다.
// 쓰는 법:
//   const stage = createStage(document.getElementById('stage'), {mode:'landscape'});   // 또는 'portrait'
//   stage.w, stage.h : 무대의 CSS 픽셀 크기 (항상 가로 게임은 w>h, 세로 게임은 h>w 기준)
//   stage.toLocal(e.clientX, e.clientY) -> {x,y} : 돌아간 상태를 되돌린 무대 안 좌표. 포인터 이벤트는 반드시 이것을 거친다.
//   stage.onResize(fn)
// CSS 단위: 무대 요소에 --u 가 잡힌다. 가로 게임은 높이 390, 세로 게임은 너비 390 을 기준으로 1px 에 해당한다.
//   예) font-size:calc(14*var(--u)); width:calc(120*var(--u))
//   fill(가로 게임만, 기본은 없음): 거의 네모인 화면(펴는 전화기의 안쪽, 태블릿)에서 위아래를 비우지 않고 화면을 다 쓴다. 너비가 fill 단위보다 좁아지지 않게 --u 를 줄이므로 무대의 높이가 390 단위보다 커지고(stage.h/stage.u), 이런 화면은 세로로 들어도 돌리지 않는다
//   wide(세로 게임만, 기본은 없음): 거의 네모인 화면(접는 전화기의 안쪽, w/h 가 maxAspect~wide)에서 양옆을 비우지 않고 다 쓴다. 그때 stage.wide 가 참이고 --u 는 높이(wideH 칸)로 잡힌다
export function createStage(el, {mode='landscape', minAspect, maxAspect, fill=0, wide=0, wideH=722}={}){
  const land = mode==='landscape', lo = minAspect ?? (land?(fill?.78:1.55):0.44), hi = maxAspect ?? (land?2.35:0.66);
  const s = {el, mode, w:0, h:0, rot:0, u:1, wide:false, pad:0, _cb:new Set()};
  function fit(){
    const W=document.documentElement.clientWidth||innerWidth, H=innerHeight-s.pad; let rot=0, w=W, h=H;
    if(land && H>W*(fill?1.25:1.05)){ rot=90; w=H; h=W }
    const a=w/h; s.wide=!land&&a>hi&&a<=wide; if(a>hi&&!s.wide) w=Math.round(h*hi); else if(a<lo) h=Math.round(w/lo);
    s.w=w; s.h=h; s.rot=rot; s.u=land?Math.min(h/390,fill?w/fill:1e9):s.wide?Math.min(w/390,h/wideH):w/390; s.W=W; s.H=H;
    Object.assign(el.style,{position:'fixed',left:W/2+'px',top:H/2+'px',width:w+'px',height:h+'px',overflow:'hidden',transform:`translate(-50%,-50%) rotate(${rot}deg)`,transformOrigin:'50% 50%',touchAction:'none'});
    el.style.setProperty('--u', s.u+'px'); el.dataset.rot=rot; for(const f of s._cb) f(s);
  }
  s.toLocal=(cx,cy)=>{ const dx=cx-s.W/2, dy=cy-s.H/2; return s.rot ? {x:dy+s.w/2, y:-dx+s.h/2} : {x:dx+s.w/2, y:dy+s.h/2} };
  s.onResize=f=>{ s._cb.add(f); f(s); return ()=>s._cb.delete(f) };
  // 다른 앱의 창 안에서 열리면(클로드 앱 따위) 안드로이드의 아래 단추 줄이 우리 화면의 맨 아래를 덮을 수 있는데, 웹 쪽에는 그것을 알려 주는 값이 없다.
  // 손가락이 닿은 곳의 '전화기 화면에서의 자리'와 '이 창 안의 자리'를 견주면 창이 전화기의 맨 끝까지 내려가 있는지 알 수 있다. 맨 끝까지 내려가 있으면 그 줄만큼(44) 비우고 화면을 올린다.
  // 설치한 앱(OrehPhone)은 단추 줄을 숨기고 화면을 다 쓰므로 해당이 없다
  // 눕혀 든 전화기(짧은 쪽이 600 보다 좁다)는 빼놓는다: 단추 줄이 옆에 서거나 가는 손잡이 줄뿐이라 아래를 가리지 않는데, 올리면 화면만 작아진다. 펼친 접는 전화기와 태블릿은 눕혀도 단추 줄이 아래에 있으므로 그대로 올린다
  addEventListener('pointerup',e=>{ if(e.pointerType!=='touch'||globalThis.OrehPhone||!/Android/.test(navigator.userAgent)) return; const gap=screen.height-(e.screenY-e.clientY+innerHeight), lying=screen.width>screen.height&&Math.min(screen.width,screen.height)<600, p=!document.fullscreenElement&&!lying&&Math.abs(gap)<12?44:0; if(p!==s.pad){ s.pad=p; setTimeout(fit,60) } },{capture:true,passive:true});
  s.fit=fit; fit(); addEventListener('resize',fit); addEventListener('orientationchange',()=>{ s.pad=0; /* 돌리면 처음부터: 다음에 손이 닿을 때 다시 잰다 */ setTimeout(fit,120) }); return s;
}
