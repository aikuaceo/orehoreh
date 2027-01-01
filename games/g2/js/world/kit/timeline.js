// 밤 → 새벽 → 해 뜸. k.finish({ setTime: dawnTime(k, { grade, … }) }) 로 넣으면 env.setTime(0..1) 이 움직인다.
// 하늘 그림·달·별·빛·연무를 함께 바꾼다. 엔진이 env.onLight = s => {…} 를 달아 두면 {dir,color,intensity,envIntensity,grade} 를 알려 준다(해 방향, 그림자, 색 보정용).
import { clamp, lerp, smooth } from './noise.js';
const mix = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
export function dawnTime(k, { grade, moon = null, stars = null, dir = [.80, .15, -.46], color = [1, .60, .36], power = 7, gain = 4.4, tint = [1.02, .95, .92], hazeColor = [.50, .40, .37], band = [.95, .42, .18], high = [.12, .13, .21], hemi = 1.8, hemiSky = [.80, .80, .92], env = 3.6, exposure = 1.18, fogColor = [.36, .33, .35], fogSun = [1.15, .66, .40], sat = .92 } = {}) {
  if (k.peek || !k.skyM) return () => { };
  const U = k.skyM.userData.U, S = k.light.sun, H = k.light.hemi, g0 = U.uSkyGain.value, t0 = U.uSkyTint.value.toArray(), h0 = U.uHazeC.value.toArray(), d0 = k.light.dir.toArray(), c0 = S.color.toArray(), p0 = S.intensity, i0 = H.intensity, hc0 = H.color.toArray(), e0 = k.light.envIntensity ?? .55;
  const l = Math.hypot(...dir), D = dir.map(v => v / l), gx = Math.hypot(D[0], D[2]), G0 = JSON.parse(JSON.stringify(grade || {})), F0 = G0.fog || {}, m0 = moon?.userData.U.uC.value.clone(), mh = moon?.userData.U.uH.value, s0 = stars?.userData.U.uK.value; let last = -1;
  U.uDawn.value.set(D[0] / gx, D[2] / gx, 0, 0); U.uDawnC.value.set(...band); U.uDawnD.value.set(...high);
  return q => {
    q = clamp(q); if (Math.abs(q - last) < .002) return; last = q; const s = smooth(0, 1, q), E = k.env, hook = E?.onLight, kk = hook ? 1 : .32; // 고리가 없으면 노출을 못 낮추니 조금만 밝힌다
    U.uSkyGain.value = g0 * lerp(1, 1 + (gain - 1) * kk, Math.pow(s, 1.25)); U.uSkyTint.value.fromArray(mix(t0, tint, s)); U.uHazeC.value.fromArray(mix(h0, hazeColor, s * (hook ? 1 : .5))); U.uDawn.value.z = smooth(.06, .85, q) * (hook ? 1 : .4);
    if (moon) { moon.userData.U.uC.value.copy(m0).multiplyScalar(lerp(1, .32, s)); moon.userData.U.uH.value = mh * (1 - s) } if (stars) stars.userData.U.uK.value = s0 * (1 - smooth(.04, .45, q));
    const up = q > .42, w = smooth(.42, .95, q), I = up ? lerp(p0 * .3, power, w) : lerp(p0, p0 * .3, q / .42), C = up ? mix(c0, color, smooth(.42, .62, q)) : c0, dd = up ? D : d0;
    S.color.fromArray(C); S.intensity = I; S.position.set(dd[0], dd[1], dd[2]).multiplyScalar(150); k.light.dir?.set?.(dd[0], dd[1], dd[2]); H.intensity = k._h0 = i0 * lerp(1, hemi, s); H.color.fromArray(k._hc = mix(hc0, hemiSky, s));
    const ei = e0 * lerp(1, 1 + (env - 1) * kk, s), g = E?.grade; if (k.group.parent) k.group.parent.environmentIntensity = ei; k.light.envIntensity = ei;
    if (g) { g.exposure = lerp(G0.exposure ?? 1, exposure, s); g.sat = lerp(G0.sat ?? 1, sat, s); if (g.fog) { g.fog.color = mix(F0.color, fogColor, s); if (F0.sun) g.fog.sun = mix(F0.sun, fogSun, s); if (F0.lowColor) g.fog.lowColor = mix(F0.lowColor, fogColor.map(v => v * 1.35), s) } }
    hook?.({ dir: dd, color: C, intensity: I, envIntensity: ei, grade: g });
  };
}
