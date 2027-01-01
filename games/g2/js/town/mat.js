// 마을 재질: 재질 스무 칸을 한 장에 담아 점마다 골라 쓴다. 조립 연출, 바람, 창불, 팔다리 움직임도 여기서 한다.
import * as THREE from 'three';
export const U={ uTime:{value:0}, uLive:{value:1}, uNight:{value:0}, uTex:{value:null}, uNor:{value:null} };
// 마을은 거리만 보는 제 안개(scene.fog)를 쓴다. 임무를 한 번 열면 쪽 전체의 안개 글이 임무의 것으로 바뀌어(core/gfx.js installFog) 마지막 임무의 안개 색이 마을에 끼었다
const FOG={'<fog_pars_vertex>':'varying float vFd;','<fog_vertex>':'vFd=-mvPosition.z;','<fog_pars_fragment>':'uniform vec3 fogColor; uniform float fogNear,fogFar; varying float vFd;','<fog_fragment>':'gl_FragColor.rgb=mix(gl_FragColor.rgb,fogColor,smoothstep(fogNear,fogFar,vFd));'};
const ownFog=s=>{ for(const k in FOG) for(const w of ['vertexShader','fragmentShader']) s[w]=s[w].replace('#include '+k,()=>'#ifdef USE_FOG\n'+FOG[k]+'\n#endif') };
const VDECL=`attribute vec4 aCol; attribute vec4 aMeta; uniform float uTime,uBuild,uSink; varying vec4 vCol; flat varying vec4 vMeta; varying vec2 vUvT;
  #ifdef FOLK
  attribute vec4 aFolk; // 위상, 걸음 크기, 빠르기, 일하는 팔
  vec3 limb(vec3 p,float py,float a){ p.y-=py; float c=cos(a),s=sin(a); p=vec3(p.x,p.y*c-p.z*s,p.y*s+p.z*c); p.y+=py; return p; }
  #endif
  float outB(float x){ x=1.-x; return 1.-(1.-x*x*(2.7*x-1.7)); }`;
const VPOS=`vCol=aCol; vMeta=aMeta; vUvT=uv; float fl=aMeta.z, pt=aMeta.y/255.;
  #ifdef FOLK
  { float ph=uTime*aFolk.z+aFolk.x, sw=sin(ph)*aFolk.y; if(fl==10.) transformed=limb(transformed,.88,sw); else if(fl==11.) transformed=limb(transformed,.88,-sw); else if(fl==12.) transformed=limb(transformed,1.32,-sw*.8); else if(fl==13.) transformed=limb(transformed,1.32,sw*.8+(aFolk.w>0.?(sin(ph*1.)*.5-.35)*aFolk.w:0.)); transformed.y+=abs(cos(ph))*aFolk.y*.055; }
  #else
  if(fl==2.){ float w=sin(uTime*2.1+position.x*1.3+position.z*.9)+.5*sin(uTime*4.3+position.x*2.7); transformed+=vec3(.02,.012,.055)*w*(.5+.5*uvw()); }
  if(fl==3.){ float w=sin(uTime*1.3+position.x*.35+position.z*.3)+.6*sin(uTime*2.9+position.x*1.1+position.z*.8); transformed.xz+=vec2(.035,.02)*w; }
  if(uBuild<1.){ float k=clamp((uBuild-pt*.78)/.22,0.,1.); float e=outB(k); transformed.y+=(1.-e)*(2.6+aMeta.w*4.); if(k<=0.) transformed=vec3(0.,-400.,0.); }
  if(uSink>0.){ transformed.y-=uSink*3.4*(.6+aMeta.w*.8); }
  #endif`;
export function townMaterial(THREE_,{quality='high',folk=false}={}){
  const m=new THREE.MeshStandardMaterial({roughness:.9,metalness:0,side:THREE.DoubleSide,envMapIntensity:.6}); const u={uBuild:{value:1},uSink:{value:0},uLit:{value:1},uLeafy:{value:0}}; m.alphaToCoverage=!folk; m.userData.u=u; m.defines={}; if(folk) m.defines.FOLK=1; if(quality!=='low') m.defines.NRM=1;
  const patch=s=>{ s.uniforms.uTime=U.uTime; s.uniforms.uBuild=u.uBuild; s.uniforms.uSink=u.uSink; if(folk){ s.vertexShader='#define FOLK 1\n'+s.vertexShader } s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\n'+VDECL.replace('float outB','float uvw(){ return clamp(uv.x,0.,1.); }\n  float outB')).replace('#include <begin_vertex>','#include <begin_vertex>\n'+VPOS) };
  m.onBeforeCompile=s=>{ patch(s); ownFog(s); s.uniforms.uTex=U.uTex; s.uniforms.uNor=U.uNor; s.uniforms.uNight=U.uNight; s.uniforms.uLit=u.uLit; s.uniforms.uLive=U.uLive; s.uniforms.uLeafy=u.uLeafy;
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
      precision highp sampler2DArray; uniform sampler2DArray uTex,uNor; uniform float uNight,uLit,uTime,uLive,uLeafy; varying vec4 vCol; flat varying vec4 vMeta; varying vec2 vUvT; float vAO; vec3 tSmp;`)
     .replace('#include <map_fragment>',`vAO=vCol.a; vec4 t4=texture(uTex,vec3(vUvT,vMeta.x)); tSmp=t4.rgb; diffuseColor.rgb=tSmp*vCol.rgb*1.6;
        if(vMeta.x==13.){ vec2 dx=dFdx(vUvT*512.),dy=dFdy(vUvT*512.); float mip=max(0.,.5*log2(max(dot(dx,dx),dot(dy,dy)))); float a=t4.a*(1.+mip*.30); a=(a-.45)/max(fwidth(a),1e-3)+.5; if(a<.12) discard; diffuseColor.a=clamp(a,0.,1.); diffuseColor.rgb*=vUvT.y>.5?pow(max(vCol.rgb,vec3(.02)),vec3(1.05))*1.9:pow(max(vCol.rgb,vec3(.02)),vec3(.4))*1.35; if(uLeafy>0.){ float l=dot(diffuseColor.rgb,vec3(.3,.59,.11)); diffuseColor.rgb=mix(mix(vec3(l),diffuseColor.rgb,.30)*vec3(.80,.72,.62),diffuseColor.rgb,uLive); } }`)
     .replace('#include <roughnessmap_fragment>',`float roughnessFactor=vMeta.x==16.||vMeta.x==1.?.62:vMeta.x==14.?.72:vMeta.x==9.?.55:.93;`)
     .replace('#include <normal_fragment_begin>',`vec3 normal=normalize(vNormal); vec3 nonPerturbedNormal=normal; if(!gl_FrontFacing&&vMeta.z!=3.) normal=-normal;`)
     .replace('#include <normal_fragment_maps>',`#ifdef NRM
        if(vMeta.x!=13.&&vMeta.x!=15.){ vec3 nt=texture(uNor,vec3(vUvT,vMeta.x)).xyz*2.-1.; vec3 q0=dFdx(-vViewPosition),q1=dFdy(-vViewPosition); vec2 s0=dFdx(vUvT),s1=dFdy(vUvT); vec3 N=normal,q1p=cross(q1,N),q0p=cross(N,q0); vec3 T=q1p*s0.x+q0p*s1.x,B=q1p*s0.y+q0p*s1.y; float det=max(dot(T,T),dot(B,B)); float sc=det==0.?0.:inversesqrt(det); normal=normalize(T*(nt.x*sc*.9)+B*(nt.y*sc*.9)+N*nt.z); }
        #endif`)
     .replace('#include <emissivemap_fragment>',`{ float f=vMeta.z, fk=.86+.14*sin(uTime*7.+vMeta.w*40.)*sin(uTime*11.3+vMeta.w*17.); vec3 warm=vec3(1.,.56,.20);
        if(f==6.) totalEmissiveRadiance+=tSmp*tSmp*warm*uNight*uLit*2.6*(.65+.35*step(.22,fract(vMeta.w*7.7))); else if(f==1.){ float on=step(.18,fract(vMeta.w*5.3)); diffuseColor.rgb*=mix(1.,.6,uNight); totalEmissiveRadiance+=vec3(1.,.62,.27)*uNight*uLit*on*2.1; }
        else if(f==5.) totalEmissiveRadiance+=vCol.rgb*1.6*vec3(1.,.70,.38)*(.10+uNight*uLit*3.2*fk); else if(f==4.) totalEmissiveRadiance+=vec3(1.,.30,.05)*(1.6+1.2*uNight)*fk*uLit; }`)
     .replace('#include <aomap_fragment>',`reflectedLight.indirectDiffuse*=vAO; reflectedLight.indirectSpecular*=vAO; reflectedLight.directDiffuse*=mix(.55,1.,vAO);
        if(vMeta.z==3.){ reflectedLight.directDiffuse*=1.12; }`) };
  const d=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:THREE.DoubleSide}); if(folk) d.defines={FOLK:1}; d.onBeforeCompile=s=>{ patch(s); if(folk) return; s.uniforms.uTex=U.uTex; s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nprecision highp sampler2DArray; uniform sampler2DArray uTex; flat varying vec4 vMeta; varying vec2 vUvT;').replace('#include <map_fragment>','if(vMeta.x==13.&&texture(uTex,vec3(vUvT,13.)).a<.4) discard;') }; m.userData.depth=d; m.customProgramCacheKey=()=>'town'+(folk?'f':'')+quality; d.customProgramCacheKey=()=>'townd'+(folk?'f':''); return m;
}
// 땅: 그림 한 장 + 구역마다 폐허/복구 섞기 + 가까이 볼 때 결
export function groundMaterial({map,mask,rect,blocks}){
  const m=new THREE.MeshStandardMaterial({roughness:.96,metalness:0,envMapIntensity:.45}), n=blocks.length, u={ uMap:{value:map}, uMask:{value:mask}, uRect:{value:new THREE.Vector4(...rect)}, uBlk:{value:blocks.map(b=>new THREE.Vector4(b[0],b[1],b[3],b[4]))}, uRot:{value:new Float32Array(blocks.map(b=>b[2]))}, uSt:{value:new Float32Array(n)}, uAll:{value:0} }; m.userData.u=u;
  m.onBeforeCompile=s=>{ ownFog(s); Object.assign(s.uniforms,u,{uTex:U.uTex,uNor:U.uNor,uNight:U.uNight}); s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vWp;').replace('#include <begin_vertex>','#include <begin_vertex>\nvWp=position;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
      precision highp sampler2DArray; uniform sampler2DArray uTex,uNor; uniform sampler2D uMap,uMask; uniform vec4 uRect,uBlk[${n}]; uniform float uRot[${n}],uSt[${n}],uAll,uNight; varying vec3 vWp; float gAO; vec2 gGrass;`)
     .replace('#include <map_fragment>',`vec2 w=vWp.xz; vec2 guv=vec2((w.x-uRect.x)/uRect.z,1.-(w.y-uRect.y)/uRect.w); vec3 c=texture2D(uMap,guv).rgb; vec3 mk=texture2D(uMask,guv).rgb;
        float nz=texture(uTex,vec3(w*.07,14.)).r; nz=clamp((nz-.86)*7.,-1.,1.); float ru=clamp((1.-uAll)*1.05-.05,0.,1.)*.62;
        for(int i=0;i<${n};i++){ vec2 d=w-uBlk[i].xy; float cs=cos(uRot[i]),sn=sin(uRot[i]); d=vec2(cs*d.x-sn*d.y,sn*d.x+cs*d.y); vec2 q=abs(d)-uBlk[i].zw+3.; float sd=length(max(q,0.))+min(max(q.x,q.y),0.)-3.; float a=smoothstep(3.6,-1.2,sd+nz*1.2); float st=uSt[i]; float rr=length(d)/length(uBlk[i].zw); float done=smoothstep(0.,.25,st*1.35-rr*1.05); ru=mix(ru,1.-done,a); }
        vec3 fine=texture(uTex,vec3(w/2.6,7.)).rgb; float fl=dot(fine,vec3(.33)); c*=mix(.72+.62*fl,1.,mk.b*.75); float gl=texture(uTex,vec3(w/1.7,19.)).g; c*=mix(1.,.80+.62*gl,mk.b*.5);
        vec3 ash=texture(uTex,vec3(w/3.4,19.)).rgb*vec3(.92,.94,.98); vec3 rub=texture(uTex,vec3(w/2.4,12.)).rgb*.62; float lum=dot(c,vec3(.3,.59,.11)); vec3 dead=mix(vec3(lum),c,.20)*vec3(.66,.67,.69); dead=mix(dead,mix(ash,rub,.35),.46+.30*nz); c=mix(c,dead,ru); gAO=mix(mk.g,mk.r,ru); diffuseColor.rgb=c;`)
     .replace('#include <normal_fragment_maps>',`{ vec3 nt=texture(uNor,vec3(w/2.6,7.)).xyz*2.-1.; vec3 vx=normalize((viewMatrix*vec4(1.,0.,0.,0.)).xyz), vz=normalize((viewMatrix*vec4(0.,0.,-1.,0.)).xyz); normal=normalize(normal+(vx*nt.x+vz*nt.y)*mix(.75,.42,mk.b)); }`)
     .replace('#include <aomap_fragment>',`reflectedLight.indirectDiffuse*=gAO; reflectedLight.directDiffuse*=mix(.5,1.,gAO); reflectedLight.indirectSpecular*=gAO; reflectedLight.directSpecular*=.5;`) };
  return m;
}
// 개울: 얕은 자갈이 비치는 가장자리, 짙은 가운데, 하늘빛과 해 반짝임
const NOISE=`float h(vec2 p){ return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5); } float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }`;
export function waterMaterial(){
  return new THREE.ShaderMaterial({ transparent:true, uniforms:{ uTime:U.uTime, uNight:U.uNight, uSun:{value:new THREE.Vector3(-.5,.6,.6)}, uSunC:{value:new THREE.Color(1,.85,.6)}, uSky:{value:new THREE.Color('#9fb7c4')}, uFogC:{value:new THREE.Color()}, uFog:{value:new THREE.Vector2(80,200)}, uLive:{value:0} },
    vertexShader:`varying vec2 vU; varying vec3 vW; void main(){ vU=uv; vW=position; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`,
    fragmentShader:`varying vec2 vU; varying vec3 vW; uniform float uTime,uNight,uLive; uniform vec3 uSun,uSunC,uSky,uFogC; uniform vec2 uFog; ${NOISE}
      float hgt(vec2 p){ return n(vec2(p.x*.8-uTime*.5,p.y*2.0))*.50+n(vec2(p.x*2.1-uTime*.95,p.y*4.4+uTime*.15))*.27+n(vec2(p.x*5.2-uTime*1.7,p.y*9.-uTime*.2))*.15+n(vec2(p.x*12.-uTime*2.7,p.y*18.))*.08; }
      void main(){ vec2 p=vec2(vU.x,vU.y*7.8); float e=.07, a=hgt(p); vec3 N=normalize(vec3((a-hgt(p+vec2(e,0.)))*1.7,1.,(a-hgt(p+vec2(0.,e)))*1.7)); vec3 V=normalize(cameraPosition-vW); float ed=min(vU.y,1.-vU.y)+.05*(n(vec2(p.x*.6,3.))-.5); float dp=smoothstep(.10,.40,ed); float F=.03+.97*pow(1.-max(dot(N,V),0.),3.6);
        vec3 body=mix(vec3(.24,.25,.17),mix(vec3(.10,.13,.12),vec3(.045,.12,.115),uLive),dp)*mix(1.,.20,uNight); vec3 sky=mix(uSky,uSky*vec3(.55,.66,.62),smoothstep(.5,.0,N.z+.45+.4*n(p*.5))); vec3 c=mix(body,sky,clamp(F*1.5+.05+.16*(a-.5),0.,1.)); vec3 H=normalize(V+normalize(uSun)); float sp=max(dot(N,H),0.); c+=uSunC*(pow(sp,240.)*1.5+pow(sp,32.)*.10);
        float fo=smoothstep(.70,.86,n(vec2(p.x*.9-uTime*.7,p.y*7.)))*smoothstep(.52,.80,n(vec2(p.x*.22,p.y*.5)+4.))*.55; fo+=smoothstep(.15,.10,ed)*smoothstep(.42,.70,n(vec2(p.x*3.2-uTime*.8,p.y*5.)))*.55; c=mix(c,mix(vec3(.74,.80,.78),vec3(.14,.19,.27),uNight),clamp(fo,0.,1.)*.62);
        float d=length(cameraPosition-vW); c=mix(c,uFogC,smoothstep(uFog.x,uFog.y,d)*.8); gl_FragColor=vec4(c,mix(.50,.93,dp)*smoothstep(.045,.12,ed));
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` });
}
// 먼 하늘과 겹겹이 선 산줄기
export function backdrop(){
  const G=new THREE.Group(), fog={value:new THREE.Color()}, sky={value:new THREE.Color()}, mt={value:new THREE.Color()}, T={value:0};
  const dome=new THREE.Mesh(new THREE.PlaneGeometry(1500,420),new THREE.ShaderMaterial({depthWrite:false,uniforms:{uA:fog,uB:sky,uTime:U.uTime,uNight:U.uNight},vertexShader:'varying vec2 v; void main(){ v=position.xy; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',fragmentShader:`varying vec2 v; uniform vec3 uA,uB; uniform float uTime,uNight; ${NOISE} void main(){ float y=(v.y+60.)/190.; vec3 c=mix(uA,uB,smoothstep(0.,1.,y)); float q=n(v*vec2(.012,.035)+vec2(uTime*.01,0.))*.6+n(v*vec2(.03,.08)+vec2(uTime*.016,2.))*.3+n(v*vec2(.07,.17))*.1; c=mix(c,uA*1.10,smoothstep(.48,.78,q)*.7*(1.-uNight*.8)); if(uNight>.5){ vec2 g=floor(v*.55); float s=step(.988,h(g)); c+=s*(uNight-.5)*vec3(.9,.95,1.)*smoothstep(.30,.05,length(fract(v*.55)-.5))*smoothstep(.1,.5,y); } gl_FragColor=vec4(c,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }`})); dome.position.set(0,60,-330); dome.renderOrder=-20; G.add(dome);
  const rnd=s=>{ const f=Math.sin(s*127.1)*43758.5; return f-Math.floor(f) }, no=(x,s)=>{ const i=Math.floor(x), f=x-i, k=f*f*(3-2*f); return rnd(i+s*57)*(1-k)+rnd(i+1+s*57)*k };
  [[-104,5,11,.018,.30],[-128,10,17,.013,.48],[-165,18,26,.010,.66],[-220,30,40,.0075,.82]].forEach(([z,b,am,fr,k],i)=>{ const P=[],I=[]; let j=0; for(let x=-320;x<=320;x+=3,j++){ const h=b+am*(no(x*fr+9,i+1)*.62+no(x*fr*2.7,i+11)*.25+no(x*fr*7,i+21)*.10+no(x*fr*19,i+31)*.04); P.push(x,-14,0,x,h,0); if(x<320) I.push(j*2,j*2+2,j*2+1,j*2+1,j*2+2,j*2+3) } const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(P,3)); g.setIndex(I); const me=new THREE.Mesh(g,new THREE.ShaderMaterial({uniforms:{uA:fog,uM:mt,uK:{value:k},uH:{value:b+am}},vertexShader:'varying vec3 v; void main(){ v=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',fragmentShader:`varying vec3 v; uniform vec3 uA,uM; uniform float uK,uH; ${NOISE} void main(){ float t=clamp(v.y/uH,0.,1.); float tx=n(v.xy*vec2(.35,.6))*.5+n(v.xy*vec2(1.1,1.7))*.5; vec3 c=uM*(.78+.44*tx); c=mix(c,uA,clamp(uK+(1.-t)*(1.-t)*.55,0.,1.)); gl_FragColor=vec4(c,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }`})); me.position.z=z; me.frustumCulled=false; G.add(me) });
  G.userData={fog,sky,mt}; return G;
}
// 연기·김: 카메라를 보는 네모 여러 장을 셰이더로 흘려보낸다
export function smokeSystem(list,{n=9}={}){  // list: [{p:[x,y,z], kind:'home'|'ruin'|'steam'|'train', size, on}]
  const N=list.length*n, g=new THREE.InstancedBufferGeometry(); g.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-1,-1,0,1,-1,0,1,1,0,-1,1,0]),3)); g.setIndex([0,1,2,0,2,3]); const A=new Float32Array(N*4), B=new Float32Array(N*4), K={home:[0,.9,1],ruin:[1,1.5,1.5],steam:[2,.6,.6],train:[3,1.8,1.4]};
  list.forEach((s,i)=>{ for(let j=0;j<n;j++){ const k=i*n+j, t=K[s.kind]; A.set([s.p[0],s.p[1],s.p[2],(j+Math.random()*.6)/n],k*4); B.set([t[0],(s.size||1)*t[1],Math.random()*6.28,s.on?1:0],k*4) } }); const at=new THREE.InstancedBufferAttribute(A,4), bt=new THREE.InstancedBufferAttribute(B,4); g.setAttribute('aP',at); g.setAttribute('aQ',bt); g.instanceCount=N;
  const m=new THREE.ShaderMaterial({ transparent:true, depthWrite:false, uniforms:{uTime:U.uTime,uNight:U.uNight,uWarm:{value:new THREE.Color(1,.9,.76)}}, vertexShader:`attribute vec4 aP,aQ; uniform float uTime; varying vec2 vU; varying float vA; flat varying float vK; void main(){ float r=aQ.x==2.?.42:aQ.x==1.?.10:.15, t=fract(aP.w+uTime*r), s=aQ.y*(.22+t*(aQ.x==2.?.7:1.5)); vec3 p=aP.xyz; float hh=aQ.x==2.?1.1:aQ.x==1.?7.5:5.2; p.y+=t*hh; p.x+=t*t*(aQ.x==2.?.3:2.6)+sin(uTime*.7+aQ.z+t*5.)*.22*t; p.z+=cos(uTime*.5+aQ.z*2.+t*4.)*.2*t; vA=smoothstep(0.,.12,t)*(1.-t)*(1.-t)*aQ.w; vK=aQ.x; float a=aQ.z+uTime*.15; vec2 q=mat2(cos(a),-sin(a),sin(a),cos(a))*position.xy; vU=position.xy; vec4 mv=viewMatrix*vec4(p,1.); mv.xy+=q*s; gl_Position=projectionMatrix*mv; if(aQ.w<.01) gl_Position=vec4(2.,2.,2.,1.); }`,
    fragmentShader:`varying vec2 vU; varying float vA; flat varying float vK; uniform float uNight; uniform vec3 uWarm; float h(vec2 p){ return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5); } float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); } void main(){ float r=length(vU); float a=smoothstep(1.,.1,r+.45*(n(vU*2.3+vK*7.+4.)-.5))*vA; vec3 c=vK==1.?vec3(.16,.16,.165):vK==3.?vec3(.62,.61,.60):vec3(.86,.86,.85); c*=mix(uWarm,vec3(.22,.27,.38),uNight); gl_FragColor=vec4(c,a*(vK==1.?.50:.42));
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }` });
  const mesh=new THREE.Mesh(g,m); mesh.frustumCulled=false; mesh.renderOrder=6; mesh.userData={ set(i,on,p){ for(let j=0;j<n;j++){ const k=i*n+j; if(on!=null) B[k*4+3]=on; if(p){ A[k*4]=p[0]; A[k*4+1]=p[1]; A[k*4+2]=p[2] } } bt.needsUpdate=true; if(p) at.needsUpdate=true } }; return mesh;
}
// 등불 번짐: 빛나는 점(카메라를 봄)과 바닥에 고인 빛
export function glowSystem(list){ // [{p:[x,y,z], r, ground:y, b:구역번호}]
  const mk=flat=>{ const N=list.length, g=new THREE.InstancedBufferGeometry(); g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(flat?[-1,0,1,1,0,1,1,0,-1,-1,0,-1]:[-1,-1,0,1,-1,0,1,1,0,-1,1,0]),3)); g.setIndex([0,1,2,0,2,3]); const A=new Float32Array(N*4), B=new Float32Array(N); list.forEach((l,i)=>{ A.set([l.p[0]+(flat?(l.nx||0)*1.3:0),flat?l.ground+.09:l.p[1],l.p[2]+(flat?(l.nz||0)*1.5:0),flat?l.r*2.5:l.r*.62],i*4); B[i]=0 }); const b=new THREE.InstancedBufferAttribute(B,1); g.setAttribute('aP',new THREE.InstancedBufferAttribute(A,4)); g.setAttribute('aOn',b); g.instanceCount=N;
    const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{uNight:U.uNight,uTime:U.uTime},vertexShader:`attribute vec4 aP; attribute float aOn; varying vec2 vU; varying float vA; uniform float uTime,uNight; void main(){ vU=${flat?'position.xz':'position.xy'}; vA=aOn*uNight*(.9+.1*sin(uTime*6.+aP.x*9.)); vec4 mv; ${flat?'mv=viewMatrix*vec4(aP.xyz+position*aP.w,1.);':'mv=viewMatrix*vec4(aP.xyz,1.); mv.xy+=position.xy*aP.w; mv.z+=.3;'} gl_Position=projectionMatrix*mv; if(vA<.005) gl_Position=vec4(2.,2.,2.,1.); }`,fragmentShader:`varying vec2 vU; varying float vA; void main(){ float r=length(vU); float a=pow(max(0.,1.-r),${flat?'2.0':'2.6'})*vA; gl_FragColor=vec4(vec3(1.,.52,.18)*a*${flat?'.42':'.9'},1.); }`}); const me=new THREE.Mesh(g,m); me.frustumCulled=false; me.renderOrder=flat?3:7; if(flat){ m.polygonOffset=true; m.polygonOffsetFactor=-3; m.polygonOffsetUnits=-3 } return {me,B,b} };
  const a=mk(false), c=mk(true), G=new THREE.Group(); G.add(a.me,c.me); G.userData.set=(blk,on)=>{ list.forEach((l,i)=>{ if(l.b===blk){ a.B[i]=c.B[i]=on } }); a.b.needsUpdate=c.b.needsUpdate=true }; return G;
}
