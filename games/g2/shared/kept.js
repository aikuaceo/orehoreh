const P = globalThis.OrehPhone, MARK = 'oreh.kept';
if (P?.keep) try {
const L = localStorage, S = Storage.prototype, set = S.setItem, del = S.removeItem, K = JSON.parse(P.kept() || '{}');
if (MARK in K) { delete K[MARK]; for (const k of Object.keys(L)) if (!(k in K)) del.call(L, k); for (const k in K) if (L.getItem(k) !== K[k]) set.call(L, k, K[k]) }
else { for (const k of Object.keys(L)) P.keep(k, L.getItem(k)); P.keep(MARK, '1') }
S.setItem = function (k, v) { set.call(this, k, v); if (this === L) P.keep(String(k), String(v)) };
S.removeItem = function (k) { del.call(this, k); if (this === L) P.drop(String(k)) };
} catch (e) { console.warn('저장', e) }
