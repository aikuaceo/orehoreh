// ptest.mjs — 뱃머리 문이 어느 쪽으로 열리는지 숫자로 본다: node tools/vehicles/ptest.mjs lst
import '../../test/g2sim/boot.mjs';
const THREE=await import('three'); const V=await import('../../g2/js/vehicles.js');
for(const id of process.argv.slice(2)){ const v=await V.createVehicle(id,{THREE,quality:'high'}), g=v.T.geo[0], P=g.attributes.position, S=g.attributes.skinIndex; v.group.updateMatrixWorld(true);
  const box=(n)=>{ const b=v.bone[n], k=v.bones.indexOf(b), B=new THREE.Box3(), p=new THREE.Vector3(); v.group.updateMatrixWorld(true); const mesh=v.mesh||v.group.getObjectByProperty('isSkinnedMesh',true); for(let i=0;i<P.count;i++) if(S.getX(i)===k){ mesh.getVertexPosition(i,p); p.applyMatrix4(mesh.matrixWorld); B.expandByPoint(p) } const f=x=>x.toArray().map(q=>q.toFixed(1)).join(','); return f(B.min)+' ~ '+f(B.max) };
  for(const n of Object.keys(v.info.poses?.open||{})){ v.pose('open',0); const a=box(n); v.pose('open',1); console.log(id,n,'축',v.bone[n].getWorldPosition(new THREE.Vector3()).toArray().map(q=>q.toFixed(1)).join(),'닫힘',a,'열림',box(n)) } }
