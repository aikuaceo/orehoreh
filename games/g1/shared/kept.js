// 설치 앱에서 방금 이긴 기록을 잃지 않게 한다. pace.js 와 대문이 맨 먼저 불러온다(게임이 저장을 읽기 전이어야 한다).
// 안드로이드의 웹 화면은 localStorage 에 적은 것을 5초에서 길게는 1분까지, 아이폰의 것은 0.5초쯤 모았다가 디스크에 적는다. 그 사이에 앱을 밀어 닫거나 전화기가 앱을 닫으면 그동안의 기록이 사라진다.
// 그래서 적을 때마다 앱 쪽(안드로이드는 Phone.java 의 keep, 아이폰은 App/Kept.swift)에도 곧바로 적어 두고, 켤 때 앱 쪽의 것으로 맞춘다. 웹에는 keep 이 없으므로 아무 일도 하지 않는다.
const P = globalThis.OrehPhone, MARK = 'oreh.kept';
if (P?.keep) try {
  const L = localStorage, S = Storage.prototype, set = S.setItem, del = S.removeItem, K = JSON.parse(P.kept() || '{}');
  if (MARK in K) { delete K[MARK]; for (const k of Object.keys(L)) if (!(k in K)) del.call(L, k); for (const k in K) if (L.getItem(k) !== K[k]) set.call(L, k, K[k]) }
  else { for (const k of Object.keys(L)) P.keep(k, L.getItem(k)); P.keep(MARK, '1') }      // 이 장치가 없던 판 위에 깔린 첫 번: 있던 기록을 옮겨 적는다
  S.setItem = function (k, v) { set.call(this, k, v); if (this === L) P.keep(String(k), String(v)) };
  S.removeItem = function (k) { del.call(this, k); if (this === L) P.drop(String(k)) };
} catch (e) { console.warn('저장', e) }
