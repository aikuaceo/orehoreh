// 깊이(2.5D) 스위치 하나. ?depth=0|1|n,l,s,h,a,b,w,p  또는 settings.depth.
//   n 법선  l 빛  s 그림자  h 높이(땅의 솟음)  g 서 있는 풀·땅의 기복  a 공기  b 번짐·초점  w 물  p 원근
// 앞뒤 그림으로 나아진 것이 보인 조각만 ON 에 적는다. 품질: 낮음(low) · 보통(mid) · 높음(high)
export const PARTS = 'nlshgabwp';
export const ON = {low: 'nls', mid: 'nlshgab', high: 'nlshgabwp'};
export const depthOf = (v, q = 'high') => {
  const Q = q === 'low' || q === 'mid' ? q : 'high', all = s => { const o = {}; for (const k of PARTS) o[k] = s.includes(k); o.any = [...PARTS].some(k => o[k]); o.q = Q; return o; };
  if (v === undefined || v === null || v === '' || v === true || v === '1' || v === 1) return all(ON[Q]); if (v === false || v === 0 || v === '0') return all(''); if (v === 'all') return all(PARTS); return all(String(v).toLowerCase());
};
// 주소의 ?depth= 가 있으면 그것이 이긴다(시험용)
export const depthQuery = () => { try { return new URLSearchParams(globalThis.location?.search || '').get('depth') ?? undefined; } catch { return undefined; } };
