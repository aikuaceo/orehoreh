// 저격수의 조준경 반짝임: 카메라를 보는 작은 별 모양 빛. 깜박이다가 쏘기 직전에 가장 밝다.
import * as THREE from 'three';
const N = 4, _v = new THREE.Vector3();
export class Glints {
  constructor(M) {
    this.M = M; this.list = [];
    const g = new THREE.PlaneGeometry(1, 1);
    this.mat = new THREE.ShaderMaterial({transparent: true, depthWrite: false, fog: false, toneMapped: false, blending: THREE.AdditiveBlending, uniforms: {k: {value: 0}},
      vertexShader: 'varying vec2 u; attribute float a; varying float b; void main(){ u=uv*2.-1.; b=a; vec4 c=modelViewMatrix*instanceMatrix*vec4(0.,0.,0.,1.); float s=length(instanceMatrix[0].xyz)*(-c.z); c.xy+=position.xy*s; c.z+=.6; gl_Position=projectionMatrix*c; }',
      fragmentShader: 'varying vec2 u; varying float b; void main(){ float r=length(u); float core=exp(-r*r*42.)*9.; float ray=exp(-abs(u.y)*46.)*exp(-abs(u.x)*3.6)+.6*exp(-abs(u.x)*52.)*exp(-abs(u.y)*5.); gl_FragColor=vec4(vec3(1.,.96,.86)*(core+ray*3.2)*b*smoothstep(1.,.6,r),1.); }'});
    this.mesh = new THREE.InstancedMesh(g, this.mat, N); this.mesh.frustumCulled = false; this.mesh.count = 0; this.mesh.visible = false; this.mesh.renderOrder = 20;
    this.a = new THREE.InstancedBufferAttribute(new Float32Array(N), 1); g.setAttribute('a', this.a);
    M.scene.add(this.mesh); this.m = new THREE.Matrix4();
  }
  show(actor, dur = 2.1) { this.list.push({actor, t: 0, dur}); if (this.list.length > N) this.list.shift() }
  clear() { this.list.length = 0; this.mesh.count = 0; this.mesh.visible = false }
  update(dt) {
    if (!this.list.length) return;
    const fov = this.M.gfx.camera.fov;
    this.list = this.list.filter(g => (g.t += dt) < g.dur && g.actor.alive && !g.actor.safe);
    this.list.forEach((g, i) => {
      g.actor.muzzle(_v); _v.y += .05;
      const q = g.t / g.dur, blink = .45 + .55 * Math.pow(Math.abs(Math.sin(g.t * 5.2)), 2), k = blink * (.35 + .65 * q) * Math.min(1, (g.dur - g.t) * 8);
      this.m.makeScale(.0016 * fov, 1, 1); this.m.setPosition(_v); this.mesh.setMatrixAt(i, this.m); this.a.setX(i, k);
    });
    this.mesh.count = this.list.length; this.mesh.visible = this.list.length > 0; this.mesh.instanceMatrix.needsUpdate = true; this.a.needsUpdate = true;
  }
  dispose() { this.mesh.removeFromParent(); this.mesh.geometry.dispose(); this.mat.dispose(); this.mesh.dispose() }
}
