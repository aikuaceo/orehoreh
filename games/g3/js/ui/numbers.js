// 피해 숫자. 붓으로 쓴 숫자 그림을 2D 캔버스에 얹는다. 세게 들어간 숫자일수록 크고, 튀어 올랐다가 무게를 싣고 떨어진다.
// 서로 포개지지 않게 한다: 가까운 곳에 이어 들어온 숫자는 하나로 합치고(급소는 따로), 한꺼번에 보이는 수를 갈래마다 정해 두고, 빈자리를 찾아 앉힌다.
// 신들의 얼굴과 주인공의 몸(app.muHud.faces), 왼쪽 위의 글, 오른쪽의 연격 숫자 위에는 앉지 않는다. 십만부터는 만 단위로 줄여 쓴다.
import {loadImg} from './ink.js'; import {uiMeta,dprOf} from './dom.js'; import {app} from './app.js';
const CAP={n:7,c:5,h:3,g:2}, JOIN=.34, LIVE={n:.80,c:1.02,h:.8,g:.8}, RISE={n:27,c:35,h:24,g:30}; let M=null,im=null; export async function loadDigits(){ [im,M]=await Promise.all([loadImg('./assets/ui/digits.webp'),uiMeta('digits')]); return M }
export const digits=()=>M;
/** 붓글씨 글자 사이의 숫자를 붓 숫자 그림으로 바꾼다(붓 글꼴의 1 은 빗금처럼 보인다). 크기는 글자 크기(em)를 따른다. 꼬리표가 span 이면 '.an span{font:…}' 같은 규칙에 걸려 숫자만 작아지므로 x-n 을 쓴다 */
export function brushText(t,H=.86){ const B=M?.big; if(!B) return [String(t)]; const k=H/B.ch, g=6; return (String(t).match(/\d+|\D+/g)||[]).map(s=>{ if(!/\d/.test(s)) return s; const e=document.createElement('x-n'); e.className='bn'; e.style.height=H+'em'; e.setAttribute('role','img'); e.setAttribute('aria-label',s); for(const c of s){ const [a,b]=B.adv[c], i=document.createElement('x-d'), z=`${(B.cw*10*k).toFixed(3)}em ${H}em`, x=`${(-(+c*B.cw+a-g)*k).toFixed(3)}em 0`; i.style.width=((b-a+g*2)*k).toFixed(3)+'em'; for(const p of ['webkitMaskSize','maskSize']) i.style[p]=z; for(const p of ['webkitMaskPosition','maskPosition']) i.style[p]=x; e.append(i) } return e }) }
const wide=t=>{ let w=0; for(const c of t) w+=(M.adv[c]?M.adv[c][1]-M.adv[c][0]:40)*.94; return w };
/** 짧게 쓴다: 99999 까지는 그대로, 그 위는 27만, 1억2714만 */
export const short=v=>{ if(v<1e5) return String(v); if(v<1e8) return Math.floor(v/1e4)+'만'; const r=Math.floor(v%1e8/1e4); return Math.floor(v/1e8)+'억'+(r?r+'만':'') };
// 맞은 자리에서 가까운 빈자리부터 살핀다(u 단위)
const SEAT=[[0,0],[0,-26],[44,-8],[-44,-8],[44,-32],[-44,-32],[0,-52],[80,-18],[-80,-18],[26,22],[-26,22],[84,-46],[-84,-46],[40,-60],[-40,-60],[118,-28],[-118,-28],[0,-80],[70,-76],[-70,-76],[124,-60],[-124,-60],[150,-14],[-150,-14],[0,46],[60,40],[-60,40],[196,-20],[-196,-20],[230,10],[-230,10]];
export class Numbers{
  constructor(canvas,stage){ this.c=canvas; this.s=stage; this.x=canvas.getContext('2d'); this.a=[]; this.on=true; this.f=[]; this.fit(); stage.onResize(()=>this.fit()) }
  fit(){ const r=dprOf(this.s.w,this.s.h,2,1.6e6); this.r=r; this.c.width=Math.round(this.s.w*r); this.c.height=Math.round(this.s.h*r);
    /* 글자와 단추가 있는 자리: 왼쪽 위의 동료와 할 일, 보따리, 오른쪽 위의 차림, 연격 숫자, 위 가운데의 목표, 아래의 단추들 */ const u=this.s.u, W=this.s.w, H=this.s.h; this.zone=[[0,0,168,172],[0,172,64,224],[W/u-300,0,W/u,84],[W/u-184,88,W/u,168],[W/u/2-96,0,W/u/2+96,76],[W/u-272,H/u-150,W/u,H/u],[0,H/u-62,238,H/u]].map(z=>z.map(v=>v*u)) }
  /** 멈춰 앉았을 때의 반 너비와 반 높이 */
  hw(q,s=q.s){ return q.w*21*this.s.u/M.ch*s*.5+2*this.s.u } hh(q,s=q.s){ return 9.6*this.s.u*s }
  /** 그 자리에 앉으면 얼마나 가리는가. [겹친 넓이, 모두 더한 값] */
  cost(N,X,Y,skip){ const u=this.s.u, w=this.hw(N), h=this.hh(N); let o=0,z=0; for(const q of this.a){ if(q===skip) continue; const px=w+this.hw(q)-Math.abs(X-q.x), py=h+this.hh(q)-Math.abs(Y-q.y); if(px>0&&py>0) o+=px*py/(u*u) }
    if(N.k==='n'||N.k==='c') for(const f of this.f){ const dx=Math.max(0,Math.abs(X-f.x)-w), dy=Math.max(0,Math.abs(Y-f.y)-h), d=f.r-Math.hypot(dx,dy); if(d>0) z+=d/u*9 }
    if(Y-h<58*u) z+=(58*u-Y+h)/u*8; for(const [x0,y0,x1,y1] of this.zone){ const p=Math.min(X+w-x0,x1-X+w,Y+h-y0,y1-Y+h); if(p>0) z+=20+p/u*5 } return [o,o+z] }
  join(n,v){ n.v+=v; n.n++; n.t=short(n.v); n.w=wide(n.t); n.a=Math.min(n.a,.10); n.p=Math.min(n.p,n.p>.12?0:n.p); n.s=Math.min(n.k==='c'?1.8:1.3,n.s+.04) }
  /** 같은 갈래 가운데 가장 가까운 것(u 단위 거리) */
  near(k,x,y,young){ let b=null,d=1e9; const u=this.s.u; for(const n of this.a) if(n.k===k&&(!young||n.age<young)){ const z=Math.hypot((n.ox-x)*.62,n.oy-y)/u; if(z<d){ d=z; b=n } } return [b,d] }
  /** x,y 무대 px. kind: 'n' 보통, 'c' 급소, 'h' 우리 쪽이 맞음, 'g' 회복 */
  add(x,y,v,{kind='n',big=0}={}){ if(!this.on||!M||!(x>-40&&x<this.s.w+40)) return; const u=this.s.u, W=this.s.w, H=this.s.h; /* 단추와 위쪽 줄 위에는 띄우지 않는다(글자가 겹쳐 둘 다 못 읽는다) */ if((kind==='n'||kind==='c')&&((x>W-272*u&&y>H-128*u)||(x<238*u&&y>H-62*u)||y<56*u)) return; v=Math.max(1,Math.round(v));
    const cap=CAP[kind]||3, [nb,nd]=this.near(kind,x,y,JOIN+.16); if(nb&&nd<(kind==='c'?24:34)&&nb.age<JOIN+Math.min(.16,nb.n*.03)) return this.join(nb,v);
    const mine=this.a.filter(q=>q.k===kind); if(mine.length>=cap){ if(nb&&nd<150&&nb.age<.5) return this.join(nb,v); /* 가장 오래된 것이 자리를 내준다 */ let o=mine[0]; for(const q of mine) if(q.a/q.life-q.n*.02>o.a/o.life-o.n*.02) o=q; this.a.splice(this.a.indexOf(o),1) }
    const t=short(v), s=(kind==='c'?1.42:kind==='h'?.95:.98)*(1+big*.25), N={ox:x,oy:y,x,y,v,n:1,t,w:wide(t),s,k:kind,a:0,age:0,p:0,life:LIVE[kind]||.8,r:(Math.random()-.5)*.07};
    // 앉을 자리: 겹치지 않고, 얼굴을 가리지 않고, 맞은 곳에서 가까운 곳. y 는 솟아오른 뒤의 높이다
    const Y0=y-(RISE[kind]||27)*u; let best=null,bz=1e9,bo=0; for(const [dx,dy] of SEAT){ const w=this.hw(N)+6*u, X=Math.max(w,Math.min(W-w,x+dx*u)), Y=Y0+dy*u, [o,z]=this.cost(N,X,Y), c=z+Math.hypot(dx,dy)*.42; if(c<bz){ bz=c; bo=o; best=[X,Y] } if(c<6) break }
    if(bo>70){ if(kind==='n'){ const [m,d]=this.near('n',x,y); if(m&&d<190&&m.age<.6) return this.join(m,v); return } /* 급소는 보통 숫자를 밀어내고 앉는다 */ N.x=best[0]; N.y=best[1]; this.a=this.a.filter(q=>q.k!=='n'||Math.abs(q.x-N.x)>this.hw(N)+this.hw(q)||Math.abs(q.y-N.y)>this.hh(N)+this.hh(q)) }
    N.x=best[0]; N.y=best[1]; this.a.push(N) }
  tick(dt){ const {x:g,a,r}=this; if(!a.length){ if(this.dirty){ g.clearRect(0,0,this.c.width,this.c.height); this.dirty=false } this.ft=0; this.f=[]; return } this.dirty=true; g.setTransform(1,0,0,1,0,0); g.clearRect(0,0,this.c.width,this.c.height); const u=this.s.u, H=21*u;
    /* 얼굴 자리는 0.1초에 한 번만 다시 잰다 */ if((this.ft=(this.ft||0)-dt)<=0){ this.ft=.1; try{ this.f=app.muHud?.faces?.()||[] }catch{ this.f=[] } }
    for(let i=a.length-1;i>=0;i--){ const n=a[i]; n.a+=dt; n.age+=dt; n.p+=dt; if(n.a>=n.life||n.age>1.7) a.splice(i,1) }
    a.sort((p,q)=>(p.k==='c')-(q.k==='c')||p.n-q.n);
    for(const n of a){ /* 훅 솟았다가 조금 내려앉아 머문다. 모두 같은 몸짓이라 앉은 뒤에는 서로 부딪치지 않는다 */ const R=(RISE[n.k]||27)*u, e=1-Math.exp(-n.age*13), dy=R*(1-e)-5*u*Math.sin(Math.min(1,n.age/.26)*Math.PI), q=n.a/n.life, pop=n.p<.06?.72+n.p/.06*.56:n.p<.16?1.28-(n.p-.06)/.10*.28:1, sc=H*n.s*pop/M.ch, al=q>.70?1-(q-.70)/.30:1; g.globalAlpha=al; g.setTransform(r,0,0,r,n.x*r,(n.y+dy-(q>.7?(q-.7)*22*u:0))*r); g.rotate(n.r-.05); g.scale(sc,sc); let px=-n.w/2; const row=n.k==='c'||n.k==='h'?M.ch:0; for(const c of n.t){ const i=M.chars.indexOf(c), b=M.adv[c]; if(i<0) continue; g.drawImage(im,i*M.cw,row,M.cw,M.ch,px-b[0],-M.ch/2,M.cw,M.ch); px+=(b[1]-b[0])*.94 } }
    g.globalAlpha=1 }
}
