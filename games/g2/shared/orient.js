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
addEventListener('pointerup',e=>{ if(e.pointerType!=='touch'||globalThis.OrehPhone||!/Android/.test(navigator.userAgent)) return; const gap=screen.height-(e.screenY-e.clientY+innerHeight), lying=screen.width>screen.height&&Math.min(screen.width,screen.height)<600, p=!document.fullscreenElement&&!lying&&Math.abs(gap)<12?44:0; if(p!==s.pad){ s.pad=p; setTimeout(fit,60) } },{capture:true,passive:true});
s.fit=fit; fit(); addEventListener('resize',fit); addEventListener('orientationchange',()=>{ s.pad=0; setTimeout(fit,120) }); return s;
}
