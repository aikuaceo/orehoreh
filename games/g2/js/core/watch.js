// 지켜보기: 쏘지 않는 임무에서 조준경(쌍안경) 가운데에 1초쯤 머문 무리를 '보았다'고 센다.
// 무리에 look:'글' 이나 look:{who, text, mark} 이 있으면 처음 본 순간 그 말을 들려준다. 목표 {type:'look', of} 와 조건 {look:'무리'} 가 이것을 쓴다.
import * as THREE from 'three';
import {wrapAngle, DEG} from './util.js';

const NEED = 1, _d = new THREE.Vector3();             // 머물러야 하는 시간(초)

export const Watch = {
  // 대본과 같은 때(0.1초마다) 부른다
  updateLook(dt) {
    if (!this.canLook() || this.scope.k < .8) { this.lookT = 0; return }
    const d = this.aimDir(_d), yaw = Math.atan2(-d.x, -d.z), pitch = Math.asin(d.y), cone = (this.lensFov || 6) * DEG * .24;
    let best = null, near = 1;
    for (const a of this.actors) {
      if (!a.def.look || !a.alive || this.tally.looks?.[a.gid]) continue;
      const A = this.angleTo(a.pos.x, a.pos.y + (a.low ? .7 : 1.1), a.pos.z), k = Math.hypot(wrapAngle(A[0] - yaw), A[1] - pitch) / cone;
      if (k < near && a.visible !== false) { near = k; best = a }
    }
    if (best?.gid !== this.lookG) { this.lookG = best?.gid; this.lookT = 0 }
    if (!best || (this.lookT += dt) < NEED) return;
    const g = best.gid, w = typeof best.def.look === 'string' ? {text: best.def.look} : best.def.look;
    (this.tally.looks ||= {})[g] = true; this.lookT = 0;
    this.emit('look', {group: g, n: this.looks(), text: w.text || ''});
    if (w.text) this.radio(w.who || '노을 하사', w.text, w.mark, w.portrait);
  },
  looks(ids) { const L = this.tally.looks || {}; return ids ? ids.filter(g => L[g]).length : Object.keys(L).length },
};
