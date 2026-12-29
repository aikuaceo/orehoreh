// 인물 그림을 끝내 받지 못했을 때만 쓰는 먹 그림자. 임시 인형은 게임에 없다.
// 군중은 같은 편의 진짜 군인으로 먼저 대신하고(near), 군중 묶음 자체가 없을 때만 먹으로 번진 사람 그림자가 선다. 붓으로 찍은 한 덩어리라 다른 사람으로 잘못 보이지 않는다.
import * as THREE from 'three';
import * as toon from './toon.js';
import {vatFrom,makeCrowd} from './vat.js';
const PI=Math.PI, LOOP={idle:2.4,run:.6,charge:.5,aim:1.6,flee:.5,cheer:.9,blow:1.2,walk:1.05,air:.8}, ONCE={shoot:.34,stab:.7,swing:.74,throw:.9,hit:.42,lie:.3,getup:.7};
const A_LOOP={idle:2.6,ready:1.6,run:.56,sprint:.46,walk:1.05,fall:.6,shoot_run:.56,carry:1,victory:2,talk:2.4,sit:3,kneel:3}, A_ONCE={dash:.34,combo1:.44,combo2:.42,combo3:.46,combo4:.52,combo5:.72,spin:.5,upper:.5,slam:.62,jump:.4,land:.3,cast_sky:1,cast_ring:.8,cast_push:.7,throw:.7,shoot:.34,heal:1.2,hit:.42,down:.3,getup:.7};
export const STAND_CLIPS={actor:[...Object.keys(A_LOOP),...Object.keys(A_ONCE)],crowd:[...Object.keys(LOOP),...Object.keys(ONCE)]};
/** 몸짓을 숫자 셋으로: 앞으로 숙임, 오르내림, 좌우 흔들림 */
const pose=(n,u)=>n==='lie'||n==='down'?[-1.5,.16,0]:n==='getup'?[-1.5*(1-u),.16*(1-u),0]:n==='air'||n==='hit'||n==='fall'?[-.5,.05,.2*Math.sin(u*PI*2)]:n==='sit'||n==='kneel'?[.15,-.5,0]:/run|charge|flee|sprint|dash|walk|carry/.test(n)?[/walk|carry/.test(n)?.08:.30,.05*Math.abs(Math.sin(u*PI*2)),.07*Math.sin(u*PI*2)]:/stab|swing|combo|slam|cast|throw|upper|spin/.test(n)?[.45*Math.sin(u*PI),.06*Math.sin(u*PI),.25*Math.sin(u*PI*2)]:[0,.012*Math.sin(u*PI*2),0];
let GEO=null; function shape(){ if(GEO) return GEO; const P=[[0,0],[.20,.02],[.17,.30],[.19,.60],[.25,.86],[.27,1.12],[.24,1.32],[.12,1.42],[.10,1.46],[.15,1.52],[.165,1.60],[.13,1.69],[0,1.74]].map(([x,y])=>new THREE.Vector2(x,y)), g=new THREE.LatheGeometry(P,9); g.scale(1,1,.72); const n=g.attributes.position.count; g.setAttribute('skinIndex',new THREE.Uint8BufferAttribute(new Uint8Array(n*4),4)); g.setAttribute('skinWeight',new THREE.Float32BufferAttribute(new Float32Array(n*4).map((_,i)=>i%4?0:1),4)); toon.smoothNormals(g); return GEO=g }
let VAT=null; function vat(){ if(VAT) return VAT; const F=10, clips={}, all=[...Object.entries(LOOP).map(e=>[...e,true]),...Object.entries(ONCE).map(e=>[...e,false])]; let total=0; for(const [n,d,l] of all){ const c=Math.max(2,Math.round(d*F)+(l?0:1)); clips[n]={start:total,count:c,dur:d,loop:l}; total+=c }
  const D=new Float32Array(total*12), m=new THREE.Matrix4(), e=new THREE.Euler(); for(const [n] of all) for(let f=0;f<clips[n].count;f++){ const c=clips[n],[a,y,r]=pose(n,f/Math.max(1,c.loop?c.count:c.count-1)); m.makeRotationFromEuler(e.set(a,0,r)); m.elements[13]=y; const o=(c.start+f)*12,q=m.elements; for(let i=0;i<3;i++) for(let j=0;j<4;j++) D[o+i*4+j]=q[j*4+i] } VAT=vatFrom({data:D,bones:1,frames:total,fps:F,clips,weights:1}); return VAT }
const INK={color:'#1a1522',rim:.62,rimPower:.5,brush:.2,brushScale:1.4};
/** 같은 편의 진짜 군인 가운데 가장 가까운 것 */
const near=(CR,t)=>{ const a=/^(nk|pvas|pva|rok|us|gb|cw|tr|fr|gr|et|co|ph|th|nl|ind)_/.exec(t)?.[1], want=a==='nk'?['nk_rifle']:a==='pvas'?['pvas_rifle','pva_rifle']:a==='pva'?['pva_rifle','pvas_rifle']:/^(civ|porter|ref)/.test(t)?['civ','porter',...CR.types.filter(x=>/^civ/.test(x))]:['rok_rifle','us_rifle']; return want.find(x=>CR.has(x)) };
export async function loadChars({quality='high'}={}){
  let CR=null; try{ CR=await (await import('../chars_crowd.js')).loadCrowd({THREE,toon,quality}) }catch(e){ console.warn('군중 묶음을 받지 못했습니다',e?.message) }
  const ink=(t,max)=>makeCrowd({geometry:shape(),vat:vat(),max,height:1.72,material:INK,outline:quality==='low'?0:1,name:t});
  return {standin:true, has:t=>!!CR&&!!near(CR,t),
    crowd(t,o={}){ const n=CR&&near(CR,t); if(n&&n!==t) try{ return CR.crowd(n,o) }catch(e){ console.warn('먹 그림자로 대신합니다',t,e?.message) } return ink(t,o.max||120) },
    actor(id){ const child=/child|boy|girl/.test(id), g=new THREE.Group(), inner=new THREE.Group(), mat=toon.toonMat({...INK,state:true}), m=new THREE.Mesh(shape(),mat); m.name=id; m.castShadow=true; inner.add(m); g.add(inner); const line=toon.outlineMesh(m,{width:1.4,state:true}); if(child) g.scale.setScalar(.66);
      const at=(x,y,z)=>{ const o=new THREE.Object3D(); o.position.set(x,y,z); inner.add(o); return o }, st=mat.userData.u.uState.value, st2=line.material.userData.u.uState.value, ev={}, clips=Object.fromEntries([...Object.entries(A_LOOP).map(([n,d])=>[n,{dur:d,loop:true}]),...Object.entries(A_ONCE).map(([n,d])=>[n,{dur:d,loop:false}])]), no=()=>{}; let name='idle',t=0,sp=1,done=false;
      return {group:g,id,standin:true,height:child?1.12:1.72,socket:{handR:at(-.3,1,.2),handL:at(.3,1,.2),back:at(0,1.2,-.2),head:at(0,1.6,0)},clips,get clip(){ return name },has:()=>true,
        play(c,o={}){ if(!clips[c]) c='idle'; if(c===name&&clips[c].loop&&!o.restart){ sp=o.speed||1; return } name=c; t=o.at||0; sp=o.speed||1; done=false },
        onEvent(n,f){ (ev[n]||=[]).push(f) }, offEvent(n,f){ const L=ev[n], i=L?L.indexOf(f):-1; if(i>=0) L.splice(i,1) }, stopUpper:no,lookAt:no,mood:no,wind:no,squash:no,showWeapon:no,muzzle:()=>null,
        setEmissive(c,k=0){ mat.emissive.set(c); mat.emissiveIntensity=k }, state(o){ if(o.flash!==undefined) st.x=o.flash; if(o.ink!==undefined) st.y=st2.y=o.ink; if(o.fade!==undefined) st.z=st2.z=o.fade },
        update(dt){ const c=clips[name]; t+=dt*sp; const u=c.loop?(t/c.dur)%1:Math.min(1,t/c.dur), [a,y,r]=pose(name,u); inner.rotation.set(a,/combo4|spin/.test(name)?u*PI*2:0,r); inner.position.y=y; if(!c.loop&&t>=c.dur&&!done){ done=true; for(const f of ev.end||[]) f(name) } },
        dispose(){ g.removeFromParent(); mat.dispose(); line.material.dispose() }} } };
}
