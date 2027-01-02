// 무인의 제목 화면: 의뢰인의 그림(사람과 백호)을 오려 살아 움직이게 한다. 그림 석 장을 셰이더 하나가 겹친다.
//   바탕 → 백호 등 뒤의 푸른 불 → 백호(숨쉬고 꼬리를 젓는다) → 그림의 불꽃 → 사람(숨·머리·띠) → 주먹의 불 → 불티
import {h,tap,icon,btn,dprOf} from './dom.js'; import {ask,nav,sfx,app} from './app.js'; import {loadInk,Reveal,loadImg} from './ink.js'; import {P,hasSave,resetProfile} from '../data/profile.js'; import {putFace} from './art.js'; import {KIT} from '../data/kit.js';
const D='./assets/ui/muin/', wait=ms=>new Promise(r=>setTimeout(r,ms)), AW=830, AH=1250;
const VS=`#version 300 es
in vec2 a; uniform vec4 uV; out vec2 p; void main(){ p=uV.xy+vec2(a.x,1.-a.y)*uV.zw; gl_Position=vec4(a*2.-1.,0.,1.); }`;
const FS=`#version 300 es
precision highp float; in vec2 p; out vec4 o; uniform sampler2D M,G,F; uniform float t,k; uniform vec2 par;
float hs(vec2 q){ q=fract(q*vec2(.1031,.1030)); q+=dot(q,q.yx+33.33); return fract((q.x+q.y)*q.x*7.31); }
float vn(vec2 q){ vec2 i=floor(q), f=fract(q); f=f*f*(3.-2.*f); return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y); }
float fb(vec2 q){ return vn(q)*.55+vn(q*2.13+7.7)*.29+vn(q*4.3+3.1)*.16; }
vec3 ramp(float i){ vec3 c=mix(vec3(.03,.13,.46),vec3(.16,.52,1.),smoothstep(.05,.5,i)); c=mix(c,vec3(.56,.86,1.),smoothstep(.45,.8,i)); return mix(c,vec3(1.),smoothstep(.82,1.15,i)); }
vec3 fire(vec2 q){ if(q.x<0.||q.y<0.||q.x>830.||q.y>760.) return vec3(0.); return texture(F,q/vec2(830.,760.)).rgb; }
vec4 pic(sampler2D s,vec2 q,vec2 sz){ vec2 u=q/sz; vec4 c=texture(s,u); vec2 e=step(vec2(.001),u)*step(u,vec2(.999)); return c*e.x*e.y; }
void main(){
  float br=sin(t*1.7), up=t*1.15; vec2 pt=p+par*2.2, pm=p+par*.7;
  float n1=fb(vec2(p.x*.011,p.y*.0085+up*.62)), n2=fb(vec2(p.x*.0125+9.,p.y*.009+up*.5)), n3=fb(vec2(p.x*.03+3.,p.y*.019+up*1.25));
  // 백호: 숨, 고개, 꼬리
  vec2 q=pt; float wt=smoothstep(200.,40.,q.x)*smoothstep(420.,300.,q.y); q+=vec2(sin(t*1.15+q.y*.012)*9.,cos(t*1.15+q.x*.02)*5.)*wt;
  float wh=exp(-dot((q-vec2(560.,190.))/vec2(150.,150.),(q-vec2(560.,190.))/vec2(150.,150.))); q+=vec2(sin(t*.85)*3.2,br*2.6)*wh; q.y+=(620.-q.y)*.0055*br*smoothstep(80.,300.,q.x);
  vec4 tg=pic(G,q,vec2(830.,660.));
  // 눈빛: 열 초에 한 번쯤 번득인다
  float gt=pow(max(0.,sin(t*.62-1.25)),30.); vec2 e1=q-vec2(544.7,150.7), e2=q-vec2(620.7,152.7); vec3 eye=gt*(vec3(1.,.93,.66)*(exp(-dot(e1,e1)/70.)+exp(-dot(e2,e2)/70.))+vec3(.42,.78,1.)*(exp(-abs(e1.x)/20.-abs(e1.y)/1.5)+exp(-abs(e2.x)/20.-abs(e2.y)/1.5)+.35*exp(-dot(e1,e1)/900.)+.35*exp(-dot(e2,e2)/900.)));
  // 불: 윤곽에서 위로 핥아 오른다
  float a=0.; for(int i=0;i<5;i++){ float f=float(i); a=max(a,fire(q+vec2((n1-.5)*(10.+f*26.),4.+f*17.+(n2-.5)*20.)).g*(1.-f*.17)); }
  float lick=smoothstep(.30+n3*.42,1.02,a*(.62+.62*n2)), halo=fire(q+vec2(0.,8.)).g;
  vec2 wq=pt+(vec2(n1,n2)-.5)*vec2(30.,40.); float own=fire(wq).r*(.7+.75*n3);
  float I=max(lick*.95,own*1.15); vec3 C=ramp(I)*I+vec3(.03,.12,.34)*halo*.8; float A=clamp(I*.55+halo*.18,0.,1.);
  vec3 tc=tg.rgb*(1.+.05*br)+tg.a*vec3(.02,.05,.09)*(.5+.5*sin(t*2.3+p.y*.02)); C=C*(1.-tg.a)+tc; A=A*(1.-tg.a)+tg.a;
  float edge=smoothstep(.98,.55,halo)*tg.a; C+=vec3(.10,.30,.55)*edge*(.4+.8*n3);
  C+=ramp(own)*own*.55*(1.-tg.a*.4)+eye;
  // 사람: 숨, 머리카락, 날리는 띠
  q=pm; q.y+=(660.-q.y)*.0038*sin(t*1.7-.5)*step(q.y,660.); q.x+=sin(t*2.1+q.y*.035)*3.*smoothstep(335.,238.,q.y);
  float wb=smoothstep(205.,60.,q.x)*smoothstep(628.,650.,q.y)*smoothstep(790.,742.,q.y); q+=vec2(cos(t*2.6+q.x*.03)*4.,sin(t*2.6+q.x*.035)*11.)*wb;
  vec4 mn=pic(M,q,vec2(830.,1250.)); float fz=fire(p).b;
  // 사람 가장자리에 백호의 푸른 빛
  C=C*(1.-mn.a)+mn.rgb; A=A*(1.-mn.a)+mn.a;
  // 주먹의 불
  float fs=fz*(.35+.95*fb(vec2(p.x*.021+5.,p.y*.017+up*1.5))); fs=smoothstep(.42,.98,fs)*(.75+.25*sin(t*7.)); C+=ramp(fs)*fs*.62; A=max(A,fs*.5);
  // 불티
  for(int l=0;l<2;l++){ float f=float(l), sz=62.-f*18.; vec2 s=(p+vec2(sin(t*.7+p.y*.01+f)*14.,t*(34.+f*26.)))/sz, id=floor(s), g=fract(s)-.5; float r=hs(id+f*17.); if(r>.83){ vec2 c=vec2(hs(id+3.1),hs(id+8.7))-.5; float d=length((g-c*.7)*vec2(1.25,.8)); float s0=smoothstep(.055+.05*hs(id+1.7),0.,d)*(.5+.5*sin(t*5.+r*60.)); float fd=smoothstep(900.,300.,p.y)*smoothstep(-60.,120.,p.y); C+=vec3(.45,.78,1.)*s0*fd; A=max(A,s0*fd*.7); } }
  o=vec4(C,A)*k;
}`;
class Living{
  constructor(cv){ this.c=cv; this.t0=performance.now(); this.k=0; this.m=[0,0]; this.g=null }
  async load(){ const L=await Promise.all(['man.webp','tiger.webp','fire.webp'].map(f=>loadImg(D+f))); if(L.some(i=>!i)) return false; const g=this.c.getContext('webgl2',{alpha:true,premultipliedAlpha:true,antialias:false,powerPreference:'default'}); if(!g) return false;
    const sh=(ty,s)=>{ const q=g.createShader(ty); g.shaderSource(q,s); g.compileShader(q); if(!g.getShaderParameter(q,g.COMPILE_STATUS)) throw Error(g.getShaderInfoLog(q)); return q }, pr=g.createProgram(); try{ g.attachShader(pr,sh(g.VERTEX_SHADER,VS)); g.attachShader(pr,sh(g.FRAGMENT_SHADER,FS)); g.linkProgram(pr); if(!g.getProgramParameter(pr,g.LINK_STATUS)) throw Error(g.getProgramInfoLog(pr)) }catch(e){ console.warn(e); return false }
    g.useProgram(pr); const b=g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER,b); g.bufferData(g.ARRAY_BUFFER,new Float32Array([0,0,1,0,0,1,1,1]),g.STATIC_DRAW); const l=g.getAttribLocation(pr,'a'); g.enableVertexAttribArray(l); g.vertexAttribPointer(l,2,g.FLOAT,false,0,0);
    L.forEach((im,i)=>{ const x=g.createTexture(); g.activeTexture(g.TEXTURE0+i); g.bindTexture(g.TEXTURE_2D,x); g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,i<2); g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,im); g.generateMipmap(g.TEXTURE_2D); for(const [a,v] of [[g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D,a,v); g.uniform1i(g.getUniformLocation(pr,'MGF'[i]),i) });
    this.u=Object.fromEntries(['uV','t','k','par'].map(n=>[n,g.getUniformLocation(pr,n)])); this.g=g; return true }
  draw(S,dt){ const g=this.g; if(!g||g.isContextLost()) return; const dpr=dprOf(S.w,S.h,app.quality?.()==='low'?1.25:2)*(globalThis.__pace?.k||1), w=Math.max(2,Math.round(this.c.clientWidth*dpr*(S.k||1))), hh=Math.max(2,Math.round(this.c.clientHeight*dpr*(S.k||1))); if(this.c.width!==w||this.c.height!==hh){ this.c.width=w; this.c.height=hh } g.viewport(0,0,w,hh);
    const t=window.__titleT??(performance.now()-this.t0)/1000; this.k=window.__fast?1:Math.min(1,this.k+dt*1.1); const sx=S.artW/AW; g.uniform4f(this.u.uV,-S.left/sx,-S.top/sx,S.w/sx,S.h/sx); g.uniform1f(this.u.t,t); g.uniform1f(this.u.k,this.k*this.k*(3-2*this.k)); g.uniform2f(this.u.par,Math.sin(t*.31)*3.2+this.m[0],Math.cos(t*.23)*1.6+this.m[1]); g.clearColor(0,0,0,0); g.clear(g.COLOR_BUFFER_BIT); g.drawArrays(g.TRIANGLE_STRIP,0,4) }
  destroy(){ this.g?.getExtension('WEBGL_lose_context')?.loseContext(); this.g=null }
}
export function title(root,{onNew,onContinue}){
  const st=app.stage, has=hasSave()&&!!P.prog.seen.prologue, ink=h('canvas.mtl-ink'), cv=h('canvas.mtl-gl'), still=h('div.mtl-still',h('i.t'),h('i.m')); let alive=true, last=performance.now(), done=false, L=null;
  const start=async()=>{ if(has){ if(!await ask({title:'처음부터 다시 시작할까요?',text:'지금까지 지나온 길이 지워집니다.',yes:'처음부터',no:'그만두기',red:true})) return; resetProfile() } onNew() };
  const el=h('div.mtl',h('div.mtl-g'),h('div.mtl-m.a'),cv,still,h('div.mtl-m.b'),h('div.mtl-r',ink,h('div.mtl-sub',...[...'늙은 광복군이 다시 일어섭니다'].map((c,i)=>h('i',{style:{animationDelay:i*.045+'s'}},c===' '?'\u00a0':c))),
    h('div.mtl-b',has?btn('이어하기',onContinue,{cls:'big lt'}):null,btn('시작',start,{cls:has?'big dk':'big lt'}),app.openDojang?btn('연무장',()=>app.openDojang(),{cls:'big mtsky',ic:'dojo'}):null),
    h('div.mtl-s',tap(h('button',icon('scroll',17),'기록관'),()=>nav.open('archive')),tap(h('button',icon('settings',17),'설정'),()=>nav.open('settings')),tap(h('button.who',putFace(h('i.fc'),'mumyeong'),'주인공'),()=>nav.open('hero')))),
    h('p.mtl-n','이 게임의 부대와 등장인물은 지어낸 것입니다. 전투의 날짜와 곳, 결과는 기록을 따랐습니다.'));
  root.append(el);
  const lay=()=>{ const u=st.u||1, w=st.w, hh=st.h, artW=Math.min(Math.max(452*u,hh*.70),w*.62), left=Math.max(4*u,(w*.53-artW)*.46), top=hh>artW*1.42?(hh-artW*1.5)*.5:-26*u*(artW/(452*u)); el.style.setProperty('--aw',artW+'px'); el.style.setProperty('--al',left+'px'); el.style.setProperty('--at',top+'px'); return {artW,left,top,w,h:hh,k:1} };
  const mv=e=>{ if(!L) return; const q=st.toLocal(e.clientX,e.clientY); L.g&&(L.tm=[(q.x/st.w-.5)*-9,(q.y/st.h-.5)*-5]) }; addEventListener('pointermove',mv);
  (async()=>{ lay(); const q=new Living(cv); let ok=false; try{ ok=await q.load() }catch(e){ console.warn(e) } if(!alive) return q.destroy(); if(ok){ L=q; el.classList.add('live') } else el.classList.add('flat');
    /* 전화기가 그림 기억을 거두어 가면(다른 앱을 오래 쓰다 돌아왔을 때) 멈춘 그림으로 바꾸어 보이고, 돌려주면 다시 그린다 */ cv.addEventListener('webglcontextlost',e=>{ if(!alive) return; e.preventDefault(); el.classList.remove('live'); el.classList.add('flat') }); cv.addEventListener('webglcontextrestored',async()=>{ let k=false; try{ k=alive&&await q.load() }catch(e){ console.warn(e) } if(k&&alive){ el.classList.remove('flat'); el.classList.add('live') } }) })();
  const show=()=>{ done=true; el.classList.add('on') }; el.addEventListener('pointerdown',()=>{ if(!done) show() });   // 글씨가 다 그려지기를 기다리지 않아도 된다: 화면 아무 데나 누르면 단추가 바로 나온다
  (async()=>{ const im=await loadInk('./assets/ui/title_ink.webp'); if(!im||!alive) return show(); const r=new Reveal(ink,im,{color:[240,232,212]}); r.clear(); if(window.__fast||document.hidden){ r.draw(1); return show() } await wait(700); if(!alive) return; sfx('wind_burst',{vol:.25}); await r.play(2100,{ease:t=>t<.5?t*.96:t*1.04-.04}); if(!alive) return; if(!nav.top) sfx('drum_hit',{vol:.6}); /* 일찍 눌러 단추를 꺼내 설정이나 기록관을 열었으면, 그 위에서 북이 울리지 않게 */ show() })();
  let ac=0; /* 화소마다 셈이 많은 그림이라 1초에 30번만 그린다. 처음 나타날 때와 손가락을 따라 움직일 때도 부드럽다 */ const loop=n=>{ if(!alive) return; ac+=Math.min(.05,(n-last)/1000); last=n; const dt=ac; if(ac>.03&&!document.hidden&&L&&!nav.top){ ac=0; if(L.tm) for(let i=0;i<2;i++) L.m[i]+=(L.tm[i]-L.m[i])*Math.min(1,dt*3); L.draw(lay(),dt) } requestAnimationFrame(loop) }; requestAnimationFrame(loop);
  return {el,get done(){ return done },remove(){ alive=false; removeEventListener('pointermove',mv); L?.destroy(); el.remove() }} }
