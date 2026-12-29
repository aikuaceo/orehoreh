// 백호. 모형·동작은 art/sp_tiger/{shape,geo,paint,anim,build}.py 가 만든다.
//   동작: run(질주) walk(어슬렁) leap(뛰어들기, 끝 자세로 머문다) land roar swipeL swipeR stand circle(왼쪽으로 도는 질주)
//   자리: mouth jaw head brow eyeL eyeR pawL pawR footL footR chest back hip tail
import * as THREE from 'three';
const _q=new THREE.Quaternion(), _e=new THREE.Euler(), TAU=Math.PI*2, cl=(x,a,b)=>x<a?a:x>b?b:x;
const TAIL=['tail1','tail2','tail3','tail4','tail5','tail6'];
export const TIGER={id:'tiger',pack:'tiger.json',tex:'tiger.webp',clip:'run', alias:{swipe:'swipeL',idle:'stand',jump:'leap'},
  look:{ body:{rim:'#d2ecff',edge:'#8fd0ff',ink:'#3a6ab4',inkTex:.9,inkLit:.8,lit:'#edf6ff',mid:'#c3def8',shade:'#84b3e6',opacity:.92,rimK:.70,rimP:.58},
    line:{color:'#1c3666',width:2.1}, aura:{color:'#3f9dff',core:'#a8d8ff',size:.075}, flame:{core:'#e9f6ff',mid:'#7cc6ff',edge:'#2b7fea',rise:.95,push:1.0,drag:.5,turb:.50,behind:.55,max:1.9}, drift:[0,.9,-1.8] },
  setup(p){ p.tb=TAIL.map(n=>p.byName[n]); p.rf=['ruffL','ruffR'].map(n=>p.byName[n]); p.wind=1; p.w={y:0,vy:0,x:0,vx:0,dir:0,py:0,pv:0,h:new Float32Array(48),i:0} },
  start(p){ const w=p.w; w.y=w.vy=w.x=w.vx=w.pv=0; w.dir=p.group.rotation.y; w.py=p.group.position.y; w.h.fill(0) },
  // 꼬리와 갈기가 도는 쪽·오르내림을 뒤늦게 따라온다
  update(p,dt){ if(p.flame){ const r=p.group.rotation.y, k=1.15*p.wind; p.flame.wind.set(-Math.sin(r)*k,.15,-Math.cos(r)*k) } if(dt<=0||!p.tb[0]) return; const w=p.w,g=p.group; let a=g.rotation.y-w.dir; a-=TAU*Math.round(a/TAU); w.dir=g.rotation.y; const k=1/Math.max(dt,1/120), vy=(g.position.y-w.py)*k; w.py=g.position.y; const ty=cl(-a*k*.16,-.7,.7), tx=cl(vy*.05,-.5,.5);
    for(let n=0;n<2;n++){ const h=dt/2; w.vy+=((ty-w.y)*70-w.vy*9)*h; w.y+=w.vy*h; w.vx+=((tx-w.x)*60-w.vx*8)*h; w.x+=w.vx*h }
    for(let i=0;i<6;i++){ const f=.10+.05*i; _q.setFromEuler(_e.set(w.x*f*1.2,w.y*f*1.6,0)); p.tb[i].quaternion.premultiply(_q) }
    if(p.rf[0]) for(let i=0;i<2;i++){ _q.setFromEuler(_e.set(w.x*.10,0,(i?-1:1)*(w.x*.12+.02*Math.sin(p.age*17+i)))); p.rf[i].quaternion.premultiply(_q) } } };
