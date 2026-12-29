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
