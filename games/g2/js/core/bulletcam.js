// 탄환 카메라: 결정적인 한 발을 느린 화면으로 따라간다. 1) 탄 바로 뒤 2) 빠르게 날아감(가장자리가 흐르는 화면) 3) 표적 옆에서 기다리다 맞는 순간.
// 세 발에 한 번을 넘지 않고, 화면을 누르면 건너뛴다. 탄은 따로 그려서(무기 층) 배경만 흐려진다.
import * as THREE from 'three';
import {clamp,lerp,smooth,easeIO,easeOut} from './util.js';
const V=()=>new THREE.Vector3(), a=V(),b=V(),c=V(),d=V(),up=new THREE.Vector3(0,1,0),side=V(),t0=V();
const ROOM=[[1,0,0],[-1,0,0],[0,0,1],[0,0,-1],[.7,0,.7],[-.7,0,.7],[.7,0,-.7],[-.7,0,-.7],[0,1,0],[.6,-.5,.6],[-.6,-.5,-.6]];
const LEAD=6, TAIL=6;                                                     // 느리게 보여 주는 첫 구간·마지막 구간(m)
export class BulletCam{
  constructor(M){ this.M=M; this.eye=V(); this.dim=0; this.on=false; this.used=false; this.last=-9; this.k=0; this.build() }
  reset(){ this.on=false; this.last=-9; this.shot=null; this.hit=null; this.who=null; this.M.fxv.zoom=0; this.M.fxv.dof=0; this.M.fxv.exposure=1 }
  dispose(){ this.scene.traverse(o=>{ o.geometry?.dispose(); o.material?.dispose?.() }); this.mat.map?.dispose() }
  build(){ const s=this.scene=new THREE.Scene(), cam=this.cam=new THREE.PerspectiveCamera(46,.46,.01,30); this.sun=new THREE.DirectionalLight(0xffffff,3); this.hemi=new THREE.HemisphereLight(0xcfdde6,0x5a4a38,.9); s.add(this.sun,this.sun.target,this.hemi);
    const cv=document.createElement('canvas'); cv.width=128; cv.height=256; const x=cv.getContext('2d'); const g=x.createLinearGradient(0,0,0,256); g.addColorStop(0,'#d79460'); g.addColorStop(.5,'#c8804a'); g.addColorStop(1,'#a8683a'); x.fillStyle=g; x.fillRect(0,0,128,256); for(let i=0;i<220;i++){ x.fillStyle=`rgba(${i%2?255:60},${i%2?215:35},${i%2?170:15},${.03+Math.random()*.05})`; x.fillRect(0,Math.random()*256,128,1) } // 강선 자국
    x.lineWidth=9; for(let i=-1;i<6;i++){ x.strokeStyle='rgba(58,30,14,.75)'; x.beginPath(); x.moveTo(i*32,18); x.lineTo(i*32+22,128); x.stroke(); x.strokeStyle='rgba(255,225,190,.35)'; x.lineWidth=2; x.beginPath(); x.moveTo(i*32+6,18); x.lineTo(i*32+28,128); x.stroke(); x.lineWidth=9 }
    x.fillStyle='rgba(50,28,14,.8)'; x.fillRect(0,60,128,7); const tx=new THREE.CanvasTexture(cv); tx.colorSpace=THREE.SRGBColorSpace; tx.wrapS=THREE.RepeatWrapping;
    const pts=[]; for(const [r,y] of [[0,-.0143],[.0030,-.0143],[.0036,-.0135],[.00391,-.0110],[.00391,.0005],[.00375,.0040],[.0034,.0075],[.0027,.0110],[.0018,.0136],[.0009,.0152],[.0003,.0158],[0,.0159]]) pts.push(new THREE.Vector2(r,y)); const L=new THREE.LatheGeometry(pts,40).rotateX(-Math.PI/2); this.mat=new THREE.MeshStandardMaterial({map:tx,metalness:.92,roughness:.30,envMapIntensity:1.5,fog:false});
    const body=this.body=new THREE.Mesh(L,this.mat); body.scale.setScalar(3.1); const shell=this.shell=new THREE.Group(); shell.add(body); s.add(shell);
    // 탄 뒤에 말리는 공기: 원뿔 껍질 두 겹에 나선 무늬
    const tm=(k)=>new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,fog:false,toneMapped:false,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,uniforms:{t:{value:0},k:{value:k},amb:{value:new THREE.Color(.8,.85,.9)},o:{value:1}},vertexShader:'varying vec2 u; varying vec3 n,vp; void main(){ u=uv; n=normalize(normalMatrix*normal); vec4 q=modelViewMatrix*vec4(position,1.); vp=q.xyz; gl_Position=projectionMatrix*q; }',fragmentShader:`varying vec2 u; varying vec3 n,vp; uniform float t,k,o; uniform vec3 amb; float h(vec2 p){ return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5); } float v(vec2 p,float per){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); float a=mod(i.x,per),b=mod(i.x+1.,per); return mix(mix(h(vec2(a,i.y)),h(vec2(b,i.y)),f.x),mix(h(vec2(a,i.y+1.)),h(vec2(b,i.y+1.)),f.x),f.y); }
      void main(){ float z=1.-u.y; float nv=abs(dot(n,normalize(-vp))); float rim=pow(1.-nv,2.2); // 나선 줄무늬 두 가닥이 뒤로 갈수록 풀어진다
        float tw=u.x*2.+pow(z,.55)*k*8.-t*5.; float a1=abs(fract(tw)-.5)*2.; float line=smoothstep(.86,1.,a1)*(1.-smoothstep(.0,.55,z)); float f=v(vec2(u.x*12.+z*30.*k,z*34.*k-t*20.),12.)*.6+v(vec2(u.x*24.-z*20.,z*90.-t*46.),24.)*.4; float wisp=smoothstep(.52,.9,f);
        float al=(line*.55+rim*.16+wisp*.30)*smoothstep(0.,.02,z)*pow(1.-z,1.3); al*=smoothstep(.07,.30,-vp.z)*o; float hot=exp(-z*22.); vec3 c=mix(amb,vec3(1.35,.86,.48),hot*.55); gl_FragColor=vec4(c*al*.78,al*.34); }`});
    const cone=(r,len,m)=>{ const q=new THREE.Mesh(new THREE.CylinderGeometry(.004,r,len,28,24,true).translate(0,-len/2,0).rotateX(-Math.PI/2),m); q.position.z=.03; q.frustumCulled=false; shell.add(q); return q }; this.tr=[cone(.050,1.9,tm(1)),cone(.024,1.2,tm(1.7))]; this.stage={render:(r,wc)=>this.renderStage(r,wc)} }
  renderStage(r,wc){ const k=this.cam; k.position.copy(wc.position); k.quaternion.copy(wc.quaternion); k.projectionMatrix.copy(wc.projectionMatrix); k.projectionMatrixInverse.copy(wc.projectionMatrixInverse); k.updateMatrixWorld(); r.render(this.scene,k) }
  // 특별한 한 발: 쏘는 순간 미리 날려 본 결과(look)를 받아 화면을 짠다
  start(shot,target,{why='special',look}={}){ const M=this.M; if(this.on) return false; this.shot=shot; this.t=0; this.why=why; this.last=M.tally.shots; this.hold=0; this.hit=null; this.cut=false; this.look=look; this.big=why==='chain'; const f=shot.from; this.dist=target?Math.hypot(target[0]-f[0],target[1]-f[1],target[2]-f[2]):200; this.sideS=M.R()<.5?-1:1; d.set(...shot.dir); this.spot=this.chooseSpot(target||[f[0]+d.x*200,f[1]+d.y*200,f[2]+d.z*200],look); if(!this.spot){ this.shot=null; return false } this.on=true; this.used=true; this.who=null; this.eyeOn=false; this.dim=/night|dusk|dawn/.test(M.def.env?.variant?.time||'')?1:0; 
    const sc=M.scene; this.scene.environment=sc.environment; this.scene.environmentIntensity=(sc.environmentIntensity??1)*1.4; const S=M.env.light?.sun; if(S){ this.sun.color.copy(S.color); this.sun.intensity=S.intensity*1.1+.4; this.sun.position.copy(M.gfx.sunDir).multiplyScalar(5) } const A=M.gfx.grade.fog.color; for(const q of this.tr) q.material.uniforms.amb.value.setRGB(A[0]*.9+.12,A[1]*.9+.12,A[2]*.9+.13);
    M.setPhase('bulletcam'); M.audio.duck?.(.25,2.2); M.audio.sfx('slow_in',{vol:.9}); M.audio.sfx('bullet_slow',{vol:1,delay:.12}); M.emit('bulletcam',{on:true,why,dist:Math.round(this.dist)}) }
  // 맞는 순간을 볼 자리: 벽에 막히지 않고, 다른 사람에게 가리지 않고, 땅속이 아니고, 둘레 0.6m 가 빈 곳. 그런 자리가 없으면 null(그 발은 탄환 카메라를 건너뛴다)
  // 사람은 멀찍이(5~9m), 되도록 등 뒤쪽 옆에서 본다. 다친 얼굴을 크게 보여 주지 않으려는 것이다(an 이 0 보다 작으면 등 뒤쪽)
  chooseSpot(T,look){
    const M=this.M, big=this.big, D=big?[15,20,26]:[5.2,6.4,7.8,9.4], sx=-d.z, sz=d.x, n=Math.hypot(sx,sz)||1, all=[], wall=1|8|32, near=1|2|8;
    for(const dist of D) for(const sg of [1,-1]) for(const an of big?[-.35,.15,.6,1.05]:[-1,-.65,-.3,.1,.5]) for(const h of big?[3,6]:[.25,.8,1.5]){
      const c1=Math.cos(an), s1=Math.sin(an), ux=sx/n*c1*sg-d.x*s1, uz=sz/n*c1*sg-d.z*s1, x=T[0]+ux*dist, z=T[2]+uz*dist, gy=M.env.heightAt(x,z), y=Math.max(T[1]+h-.15,gy+.45);
      if(!Number.isFinite(y)) continue;
      let s=-Math.abs(dist-(big?20:6.4))*.12-(y-T[1]>1.9&&!big?2:0)-(!big&&h>1?.35:0)+M.R()*.3+(big?(an>0&&an<1?.25:0):an<0?.55:an>.3?-.9:0);
      for(const o of M.actors){ if(!o.alive&&!o.rag||look?.actor===o) continue; const ex=o.pos.x-x, ez=o.pos.z-z, e=Math.hypot(ex,ez); if(e<1.3) s-=5; const dx=T[0]-x, dz=T[2]-z, l=Math.hypot(dx,dz), k=(ex*dx+ez*dz)/(l*l); if(k>0&&k<.97&&Math.abs(ex*dz-ez*dx)/l<.55) s-=4 }
      all.push([s,x,y,z]);
    }
    all.sort((p,q)=>q[0]-p[0]); const P=M.phys;
    for(const [s,x,y,z] of all){
      if(s<-4) break; const p=[x,y,z];
      if(P.blocked(p,[T[0],T[1]+.05,T[2]],wall,big?3:.45)) continue;
      if(!big&&(P.blocked(p,[T[0],T[1]+.4,T[2]],wall,.45)||P.blocked(p,[T[0],T[1]-.35,T[2]],wall,.45))) continue;   // 가슴 위아래까지 트여야 몸이 보인다
      if(ROOM.some(q=>P.ray(p,q,.6,{mask:near}))) continue;
      return p;
    }
    return null;
  }
  // 화면 가운데에 둘 자리: 맞은 사람의 가슴(쓰러지는 동안에도 따라간다). 사람이 아니면 맞은 자리
  focus(h){ const o=this.who||this.look?.actor; if(!o?.pos) return h; const R=o.rag, q=R&&!R.gone&&(R.by.chest||R.by.spine||R.parts[0]); if(q){ const t=q.rb.translation(); c.set(t.x,t.y,t.z) } else c.set(o.pos.x,Math.max(o.pos.y+.35,Math.min(h.y,o.pos.y+1.2)),o.pos.z);
    // 맞은 자리와 가슴이 멀면(팔, 다리, 빗나간 끝) 가슴 쪽으로 붙인다: 가슴에서 0.16m 넘게 벗어나지 않는다
    const x=h.x-c.x, y=h.y-c.y, z=h.z-c.z, l=Math.hypot(x,z), k=l>.16?.16/l:1; h.set(c.x+x*k,c.y+clamp(y,-.2,.25),c.z+z*k); return h }
  onHit(p,who=null){ if(!this.on||this.hit) return; this.hit=[...p]; this.who=who?.pos?who:null; this.hold=0 }
  skip(){ if(this.on&&this.t>.2) this.stop() }
  stop(){ if(!this.on) return; this.on=false; const M=this.M; M.setPhase('fight'); M.audio.sfx('slow_out',{vol:.8}); M.fxv.dark=Math.max(M.fxv.dark,.85); M.fxv.zoom=0; M.fxv.dof=0; M.fxv.exposure=1; M.emit('bulletcam',{on:false}) }
  // 시간 배율(실제 시간 -> 세계 시간)
  scale(){ if(!this.on) return 1; const h=this.hold; if(this.hit||this.shot.done) return this.big?(h<.12?.12:h<1.4?.42:.8):(h<.34?.04:h<.8?.26:.8); const r=this.shot.round,s=r.dist,left=this.dist-s,v=Math.max(80,r.speed),B=Math.max(60,(this.dist-LEAD-TAIL)/.82); let w=s<LEAD?lerp(8,26,smooth(1,LEAD,s)):left<TAIL?15:Math.min(B,lerp(26,B,smooth(LEAD,LEAD+(this.dist-12)*.35,s))); if(left>TAIL&&left<TAIL+(this.dist-12)*.12) w=Math.max(40,w*lerp(.35,1,(left-TAIL)/((this.dist-12)*.12))); return clamp(w/v,.009,1) }
  update(rdt){ if(!this.on) return false; const M=this.M,sh=this.shot,r=sh.round,cam=M.gfx.camera; this.t+=rdt; const p=r.p,v=r.v,s=r.speed||1, ex=M.shots.acc; if(!sh.done&&!this.hit){ a.set(p[0]+v[0]*ex,p[1]+v[1]*ex,p[2]+v[2]*ex); d.set(v[0]/s,v[1]/s,v[2]/s) } side.crossVectors(d,up).normalize().multiplyScalar(this.sideS);
    const flying=!this.hit&&!sh.done; this.shell.visible=flying; this.shell.position.copy(a); this.shell.lookAt(b.copy(a).sub(d)); this.body.rotation.z+=rdt*30; for(const q of this.tr) q.material.uniforms.t.value=this.t; if(!flying) this.hold+=rdt; let fov=46, zoom=0, dof=0; const run=r.dist, left=this.dist-run;
    if(flying&&left>TAIL){ // 뒤에서 따라간다
      const q=smooth(0,LEAD*1.6,run), z=smooth(LEAD,LEAD+30,run); b.copy(a).addScaledVector(d,-lerp(.055,.30,q)).addScaledVector(side,lerp(.185,.040,q)).addScaledVector(up,lerp(.018,.052,q)); c.copy(a).addScaledVector(d,lerp(.004,.36,q)).addScaledVector(up,lerp(0,-.004,q)); fov=lerp(36,56,z); zoom=.25+.75*z; dof=.9; const j=.0008+z*.0011; b.x+=Math.sin(this.t*61)*j; b.y+=Math.sin(this.t*73)*j;
      // 첫 0.3초는 옆 위에서 앞을 보며 내려앉듯 다가간다: 총구 앞의 흙더미나 모래주머니 속에서 시작하지 않게, 발밑만 보이지 않게
      const w=1-smooth(0,.3,this.t); if(w>0){ b.addScaledVector(up,.50*w).addScaledVector(side,.34*w); c.addScaledVector(d,6*w*w) } if(run<14) b.y=Math.max(b.y,M.env.heightAt(b.x,b.z)+.22) }
    else { if(!this.cut){ this.cut=true; M.fxv.flash=Math.max(M.fxv.flash,.02) } const h=t0; if(this.hit) h.set(...this.hit); else if(sh.done&&sh.end) h.set(...sh.end); else { const A=this.look?.actor; h.copy(a).addScaledVector(d,Math.max(0,left)); if(A) h.y=lerp(h.y,A.pos.y+1.15,.5) } const q=easeOut(clamp(this.hold/2.1)); if(!this.big) this.focus(h); if(!this.eyeOn){ this.eyeOn=true; this.eye.copy(h) } else this.eye.lerp(h,1-Math.exp(-rdt*15)); b.set(...this.spot); c.copy(this.eye); if(!this.big){ c.y-=.06+q*.16; b.lerp(c,.10*q) } else c.y+=1.5+q*2; fov=this.big?44:lerp(50,42,smooth(0,.5,this.hold)); dof=flying?.35:.18*(1-q); this.shell.visible=flying; if(this.hold>(this.big?2.4:2.15)&&!(this.big&&this.hold<3.8&&M.destr.some(x=>!x.dead&&x.fuse!=null&&x.fuse<.7))) { this.stop(); return false } }
    cam.position.copy(b); cam.up.set(0,1,0); cam.lookAt(c); if(flying&&left>TAIL) cam.rotation.z+=.10*this.sideS*(1-smooth(0,20,run)); M.gfx.setView(fov,.48,.012); if(this.dim) M.fxv.exposure=lerp(M.fxv.exposure||1,flying?1.62:1.35,1-Math.exp(-rdt*6)); M.fxv.zoom=zoom; M.fxv.dof=dof; M.bulletInfo={dist:Math.round(run),left:Math.max(0,Math.round(left)),v:Math.round(r.speed)}; if(this.t>7) this.stop(); return this.on } }
