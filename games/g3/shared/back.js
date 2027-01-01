const H = globalThis.history, MAX = 3;
if (!globalThis.OrehPhone && H?.pushState) {
const depth = () => { try { return H.state?.oreh | 0; } catch { return 0; } };
let n = depth(), out = false, last = -9e9, box = null;
const arm = () => { if (out || n >= MAX) return; try { H.pushState({oreh: n + 1}, ''); n++; } catch {} };
const leave = () => { out = true; const d = n; H.go(-d - 1); setTimeout(() => { if (d) H.go(-d); setTimeout(() => { n = depth(); out = false; }, 400); }, 600); };
const note = text => {
box?.remove(); box = document.createElement('div'); box.textContent = text; box.setAttribute('role', 'status');
box.style.cssText = 'position:absolute;left:50%;top:17%;transform:translateX(-50%);z-index:99999;padding:.6em 1.2em;background:rgba(14,15,10,.92);color:#f5ecd6;font-size:clamp(14px,3.6vmin,20px);line-height:1.35;white-space:nowrap;border-radius:.3em;pointer-events:none';
(document.getElementById('stage') || document.body).append(box); const b = box; setTimeout(() => b.remove(), 2900);
};
addEventListener('pointerup', arm, true); addEventListener('keydown', e => { if (e.isTrusted) arm(); }, true);
addEventListener('popstate', () => {
const was = n; n = depth(); if (out || n >= was) return;
let r = 'ask'; try { r = globalThis.__game?.back?.() ?? 'title'; } catch (e) { console.warn('뒤로', e); }
if (r === 'shut') return;
if (r === 'title' || performance.now() - last < 3000) return leave();
last = performance.now(); note('한 번 더 누르면 놀이를 닫습니다');
if (n) { out = true; H.go(-n); setTimeout(() => { n = depth(); out = false; }, 400); }
});
}
