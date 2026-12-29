// vtest.mjs — 브라우저 없이 vehicles.js 와 나온 모델을 모두 시험한다: node tools/vehicles/vtest.mjs [id…]
// 크기, 구역, 자리, 움직임(바퀴·궤도·봉·돌개), 포탑, 열고 닫기, 부서짐, 치우기를 돌려 보고 이상한 값(NaN, 바닥 밑, 엉뚱한 자리)을 알린다.
import '../../test/g2sim/boot.mjs';
const THREE=await import('three'); const V=await import('../../g2/js/vehicles.js'); const ids=process.argv.slice(2).length?process.argv.slice(2):[...V.HAVE]; let bad=0; const say=(...a)=>{ bad++; console.log('  !!',...a) };
const fin=g=>{ let n=0; g.traverse(o=>{ for(const e of o.matrixWorld.elements) if(!Number.isFinite(e)) n++; if(o.isInstancedMesh) for(const e of o.instanceMatrix.array) if(!Number.isFinite(e)) n++ }); return n };
const SEE={t34:[3,2.72,8.15],su76:[2.7,2.1,5],m4a3e8:[3,2.97,7.5],jeep:[1.58,1.62,3.35] /* 1.83 은 포장을 씌운 높이. 접은 모습이라 앞유리 높이로 어림 */,pc701:[7,16,52.9],mika_loco:[3.2,4.5,22],gmc_truck:[2.24,2.76,6.85],zis_truck:[2.2,2.2,6],gaz_jeep:[1.7,1.7,3.85]};
for(const id of ids){ let t0=performance.now(); let v; try{ v=await V.createVehicle(id,{THREE,quality:'high'}) }catch(e){ say(id,e.message); continue }
  const T=v.T, g=v.group, sc=new THREE.Scene(); sc.add(g); g.updateMatrixWorld(true); const tri=T.geo.map(x=>x?.index.count/3|0); const s=v.size.map(x=>x.toFixed(2)).join('x');
  console.log(id.padEnd(14),v.kind.padEnd(6),s.padEnd(18),'면',tri.join('/').padEnd(18),'자리',String(v.seats.length).padEnd(3),'구역',String(v.zones.length).padEnd(3),'소켓',Object.keys(v.sockets).length,'바퀴',v.wheels.length,'궤도',v.tracks.length,'뼈',v.bones.length,(performance.now()-t0|0)+'ms');
  const SZ=[v.size[0],v.kind==='ship'?T.box.max.y:v.size[1],v.size[2]]; if(SEE[id]) SEE[id].forEach((x,i)=>{ if(Math.abs(SZ[i]/x-1)>.12) say(id,'크기',['폭','높이','길이'][i],SZ[i].toFixed(2),'≠',x) }); // 배의 높이는 물 위만
  if(!['plane'].includes(v.kind)&&v.kind!=='ship'&&T.box.min.y<-.06) say(id,'바닥 밑으로',T.box.min.y.toFixed(3)); if(v.kind!=='plane'&&v.kind!=='ship'&&T.box.min.y>.05) say(id,'떠 있음',T.box.min.y.toFixed(3));
  if(!v.zones.length) say(id,'구역 없음'); for(const z of v.zones) if(!(z.box.min.x<z.box.max.x&&z.box.min.y<z.box.max.y&&z.box.min.z<z.box.max.z)) say(id,'뒤집힌 구역',z.name);
  const big=T.box.clone().expandByScalar(.7); for(const q of v.seats){ const p=new THREE.Vector3(...q.pos); if(!big.containsPoint(p)) say(id,'자리가 밖에',q.name,q.pos.map(x=>x.toFixed(2)).join()); const a=v.at(q.name); if(!a||a.pos.distanceTo(p)>.02) say(id,'at()',q.name,a?.pos.toArray(),q.pos) }
  if(!v.muzzle) say(id,'포구 없음'); const m0=v.muzzle.getWorldPosition(new THREE.Vector3());
  for(let i=0;i<60;i++) v.drive(6,.3,1/30); v.aim(.6,.1); v.fire(); for(let i=0;i<20;i++) v.drive(3,-.2,1/30); v.setSpin(140); v.drive(1,0,1/30); g.updateMatrixWorld(true); let n=fin(g); if(n) say(id,'NaN',n);
  if(v.info.poses) for(const k of Object.keys(v.info.poses)){ const b=Object.keys(v.info.poses[k])[0], q0=v.bone[b].quaternion.clone(); v.pose(k,1); if(v.bone[b].quaternion.angleTo(q0)<.5) say(id,'pose 안 됨',k,b) }
  if(v.parts.turret&&v.zones.some(z=>z.rest)&&v.zones.some(z=>!Number.isFinite(z.box.min.x))) say(id,'포탑 구역'); const D=v.wreck(); g.updateMatrixWorld(true); n=fin(g); if(n) say(id,'부순 뒤 NaN',n); if(!['plane','ship'].includes(v.kind)&&v.info.burnt&&!D.length) say(id,'떨어진 조각 없음'); console.log('    부순 조각',D.map(d=>d.name).join(' ')||'-','소켓:',Object.keys(v.sockets).join(' ').slice(0,150)); v.dispose() }
console.log(bad?`이상 ${bad}`:'모두 좋음'); process.exit(bad?1:0);
