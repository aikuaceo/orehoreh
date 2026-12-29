// 개발용: 임무 엔진으로 장소 사진과 제목 그림을 굽는다(tools/g2/ui/photos.mjs, title.mjs 가 부른다). 게임에서는 쓰지 않는다.
import * as THREE from 'three';
import {createMission} from '../mission.js';
import {MISSIONS, getMission} from '../data/missions.js';
import {measure} from './measure.js';
const canvas=document.getElementById('c'); let m=null, base0=null; const Q=new URLSearchParams(location.search);
const A=window.ART={ THREE, missions:MISSIONS, get m(){ return m },
  async open(id,{w=780,h=520,dpr=1.5,rs=1,parts,extra={}}={}){ m?.destroy(); const base=base0=typeof id==='string'?getMission(id):id; m=await createMission({canvas,mission:{...base,intro:[],script:[],...extra},viewport:{w,h,dpr},input:false,parts:parts||{},loadout:{parts:{},support:[]},settings:{quality:Q.get('q')||'high',seed:7,renderScale:rs,bulletcam:'off'}}); m.gfx.tier.dpr=dpr; m.resize({w,h,dpr}); m.manual=true; m.start(); return {env:m.env.id,requested:m.env.requested,photo:m.env.photo} },
  cam(pos,look,fov){ m.dbgCam=pos?{pos,look,fov}:null; m.hideView=!!pos },
  // 시간을 흘린다(적이 쏘지 않도록 사람은 멈춰 두고 연기와 물만)
  run(sec,{freeze=true}={}){ for(let i=0;i<sec*30;i++){ if(freeze) m.player.health=100; m.advance(1/30) } return m.phase },
  grade(o){ Object.assign(m.gfx.grade,o); m.gfx.applyGrade() },
  shot(type='image/png',q=.92){ m.fxv.dark=0; m.fxv.hurt=0; m.updateCamera(0); m.gfx.refitShadow?.(); m.render(0); m.gfx.refitShadow?.(); m.render(0); return canvas.toDataURL(type,q) },
  info(){ const keep=m.def; m.def={...keep,script:base0.script}; try{ return measure(m) } finally { m.def=keep } },
  // 무기만: 세계를 검정·회색으로 두 번 그려 투명도를 셈한다 → [검정, 회색]
  viewLayer(){ const s=m.gfx.scene, keep=s.children.map(c=>c.visible), bg=s.background, g=m.gfx.grade, old={...g}, out=[]; s.children.forEach(c=>{ if(!c.isLight&&!c.isCamera) c.visible=false }); m.fxv.dark=0; for(const k of [0,.35]){ s.background=new THREE.Color(k,k,k); m.gfx.grade.vignette=0; m.gfx.grade.grain=0; m.gfx.grade.bloom=0; m.gfx.applyGrade(); m.render(0); out.push(canvas.toDataURL('image/png')) } s.background=bg; s.children.forEach((c,i)=>c.visible=keep[i]); Object.assign(m.gfx.grade,old); m.gfx.applyGrade(); return out } };
window.__game={ready:true,state:{},goto(){},step(){},stats:()=>m?.stats?.()||{}};
