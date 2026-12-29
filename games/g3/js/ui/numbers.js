// 피해 숫자. 붓으로 쓴 숫자 그림을 2D 캔버스에 얹는다. 세게 들어간 숫자일수록 크고, 튀어 올랐다가 무게를 싣고 떨어진다.
// 같은 자리에 0.25초 안에 이어 들어온 숫자는 하나로 합쳐 크게 보이고(급소는 따로), 한꺼번에 18개까지만 보인다. 겹치는 자리는 비켜 앉는다.
import {loadImg} from './ink.js'; import {uiMeta} from './dom.js';
const MAX=18, JOIN=.25; let M=null,im=null; export async function loadDigits(){ [im,M]=await Promise.all([loadImg('./assets/ui/digits.webp'),uiMeta('digits')]); return M }
export const digits=()=>M;
/** 붓글씨 글자 사이의 숫자를 붓 숫자 그림으로 바꾼다(붓 글꼴의 1 은 빗금처럼 보인다). 크기는 글자 크기(em)를 따른다. 꼬리표가 span 이면 '.an span{font:…}' 같은 규칙에 걸려 숫자만 작아지므로 x-n 을 쓴다 */
export function brushText(t,H=.86){ const B=M?.big; if(!B) return [String(t)]; const k=H/B.ch, g=6; return (String(t).match(/\d+|\D+/g)||[]).map(s=>{ if(!/\d/.test(s)) return s; const e=document.createElement('x-n'); e.className='bn'; e.style.height=H+'em'; e.setAttribute('role','img'); e.setAttribute('aria-label',s); for(const c of s){ const [a,b]=B.adv[c], i=document.createElement('x-d'), z=`${(B.cw*10*k).toFixed(3)}em ${H}em`, x=`${(-(+c*B.cw+a-g)*k).toFixed(3)}em 0`; i.style.width=((b-a+g*2)*k).toFixed(3)+'em'; for(const p of ['webkitMaskSize','maskSize']) i.style[p]=z; for(const p of ['webkitMaskPosition','maskPosition']) i.style[p]=x; e.append(i) } return e }) }
const wide=t=>{ let w=0; for(const c of t) w+=(M.adv[c]?M.adv[c][1]-M.adv[c][0]:40)*.94; return w };
export class Numbers{
  constructor(canvas,stage){ this.c=canvas; this.s=stage; this.x=canvas.getContext('2d'); this.a=[]; this.on=true; this.fit(); stage.onResize(()=>this.fit()) }
  fit(){ const r=Math.min(2,devicePixelRatio||1); this.r=r; this.c.width=Math.round(this.s.w*r); this.c.height=Math.round(this.s.h*r) }
  /** x,y 무대 px. kind: 'n' 보통, 'c' 급소, 'h' 우리 쪽이 맞음, 'g' 회복 */
  add(x,y,v,{kind='n',big=0}={}){ if(!this.on||!M||!(x>-40&&x<this.s.w+40)) return; const u=this.s.u, W=this.s.w, H=this.s.h; /* 단추와 위쪽 줄 위에는 띄우지 않는다(글자가 겹쳐 둘 다 못 읽는다) */ if((kind==='n'||kind==='c')&&((x>W-272*u&&y>H-128*u)||(x<238*u&&y>H-62*u)||y<56*u)) return; const R=(kind==='c'?20:30)*u; v=Math.max(1,Math.round(v));
    for(let i=this.a.length-1;i>=0;i--){ const n=this.a[i]; if(n.k!==kind||n.age>JOIN+(n.n>1?.12:0)) continue; if(Math.abs(n.ox-x)<R&&Math.abs(n.oy-y)<R*1.3){ n.v+=v; n.n++; n.t=String(n.v); n.w=wide(n.t); n.a=Math.min(n.a,.05); n.s=Math.min(kind==='c'?1.95:1.5,n.s+.075); n.vy=Math.min(n.vy,-30*u); return } }
    const t=String(v), s=(kind==='c'?1.5:kind==='h'?.95:1)*(1+big*.3), N={ox:x,oy:y,x:x+(Math.random()-.5)*16*u,y:y+(Math.random()-.5)*8*u,v,n:1,t,w:wide(t),s,k:kind,a:0,age:0,vx:(Math.random()-.5)*22*u,vy:-(kind==='c'?92:66)*u,life:kind==='c'?.95:.74,r:(Math.random()-.5)*.08};
    // 이미 보이는 숫자와 겹치면 비켜 앉는다
    const K=21*u/M.ch, bw=q=>q.w*K*q.s*.5, bh=q=>11*u*q.s; let best=null,bo=1e9; for(const [dx,dy] of [[0,0],[0,-20],[30,-8],[-30,-8],[34,-26],[-34,-26],[0,-40]]){ const X=N.x+dx*u, Y=N.y+dy*u; let o=Math.hypot(dx,dy)*.05; for(const q of this.a){ const px=bw(N)+bw(q)-Math.abs(X-q.x), py=bh(N)+bh(q)-Math.abs(Y-q.y); if(px>0&&py>0) o+=px*py/(u*u)*(1-q.a/q.life*.6) } if(o<bo){ bo=o; best=[X,Y] } if(o<4) break } N.x=best[0]; N.y=best[1];
    if(this.a.length>=MAX){ let k=-1,w=1e9; this.a.forEach((q,i)=>{ const z=(q.k==='c'?3:q.k==='h'||q.k==='g'?2:0)+q.n*.2-q.a/q.life*3; if(z<w){ w=z; k=i } }); this.a.splice(k,1) }
    this.a.push(N) }
  tick(dt){ const {x:g,a,r}=this; if(!a.length){ if(this.dirty){ g.clearRect(0,0,this.c.width,this.c.height); this.dirty=false } return } this.dirty=true; g.setTransform(1,0,0,1,0,0); g.clearRect(0,0,this.c.width,this.c.height); const u=this.s.u, H=21*u; for(let i=a.length-1;i>=0;i--){ const n=a[i]; n.a+=dt; n.age+=dt; if(n.a>=n.life) a.splice(i,1) }
    a.sort((p,q)=>(p.k==='c')-(q.k==='c')||p.n-q.n);
    for(const n of a){ n.vy+=230*u*dt; if(n.vy>26*u) n.vy=26*u; n.vx*=.96; n.x+=n.vx*dt; n.y+=n.vy*dt; const q=n.a/n.life, pop=n.a<.07?.6+n.a/.07*.75:n.a<.17?1.35-(n.a-.07)/.10*.35:1, sc=H*n.s*pop/M.ch, al=q>.72?1-(q-.72)/.28:1; g.globalAlpha=al; g.setTransform(r,0,0,r,n.x*r,n.y*r); g.rotate(n.r-.06); g.scale(sc,sc); let px=-n.w/2; const row=n.k==='c'||n.k==='h'?M.ch:0; for(const c of n.t){ const i=M.chars.indexOf(c), b=M.adv[c]; if(i<0) continue; g.drawImage(im,i*M.cw,row,M.cw,M.ch,px-b[0],-M.ch/2,M.cw,M.ch); px+=(b[1]-b[0])*.94 } }
    g.globalAlpha=1 }
}
