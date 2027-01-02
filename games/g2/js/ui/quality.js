// 기기 사정에 맞는 그림 품질. 설정에서 고르면 그대로 따른다.
import {profile, save} from '../data/profile.js';
// 아이폰·아이패드의 사파리는 알맹이 수를 실제보다 적게(2나 4로) 알려 주므로 그 값을 보지 않는다. 높음으로 시작하고, 느리면 엔진이 해상도를 저절로 낮춘다(gfx.autoScale)
const N=navigator, APPLE=/iPhone|iPad|iPod/.test(N.userAgent)||(N.platform==='MacIntel'&&N.maxTouchPoints>1), CORES=N.hardwareConcurrency||8;
const WEAK=!APPLE&&((N.deviceMemory||8)<=3||(/Android|Mobile/.test(N.userAgent)&&CORES<=4)), SLIGHT=!APPLE&&CORES<=4;   // 약한 전화기 · 오래된 컴퓨터
export function isLow(){ const q=profile.settings.quality; return q==='low'||(q==='auto'&&WEAK) }
// 임무에서 쓸 품질. '자동'이면 약한 전화기는 가볍게, 오래된 컴퓨터와 앞 임무에서 해상도를 크게 낮춰야 했던 기기는 가운데(mid: 다듬기 2, 그림자 1536)로 연다
export const quality=()=>{ const q=profile.settings.quality; return q!=='auto'?q:WEAK?'low':SLIGHT||(profile.perf?.s||1)<.66?'mid':'high' };
// 앞 임무가 끝날 때의 해상도에서 시작한다(느린 기기가 임무마다 처음 몇 초를 버벅이지 않게). 조금 올려서 시작하므로 나아졌으면 다시 오른다
export const startScale=()=>Math.min(1,(profile.perf?.s||1)*1.15 /* 임무마다 첫머리에서 한 걸음(.88)씩 깎인다: 그만큼은 되돌려 놓고 시작해야 여러 임무에 걸쳐 흐려지지 않는다 */);
export const startHalf=()=>!!profile.perf?.half;   // 절전 상태(초당 30장)로 알려진 전화기
export function keepScale(s,half){ if(s>0&&s<=1){ profile.perf={s:+s.toFixed(2),half:!!half}; save() } }
