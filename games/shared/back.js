// 인터넷 주소로 연 놀이에서 전화기의 '뒤로': 놀이를 통째로 닫아 싸움을 잃지 않고, 설치한 앱과 똑같이 한 걸음만 물러난다(window.__game.back).
// 손이 닿을 때마다 주소 기록에 자리를 하나씩, 셋까지 쌓아 둔다(크롬은 손이 닿지 않은 채 쌓은 자리를 건너뛴다). '뒤로'를 누르면 한 자리가 빠지면서 popstate 가 온다.
//   shut  한 걸음 물러났다    title  제목이고 열린 것이 없다: 쌓은 자리를 모두 지나 앞의 쪽으로 나간다
//   ask   물러날 곳이 없다(이야기, 기록, 여는 중): 한 번 더 누르면 나간다고 알리고, 3초 안에 또 누르면 나간다
// 설치한 앱(window.OrehPhone)은 앱이 스스로 묻는다. 자리를 쌓지 못하는 틀 안에서는 하던 대로 나간다.
const H = globalThis.history, MAX = 3;
if (!globalThis.OrehPhone && H?.pushState) {
  const depth = () => { try { return H.state?.oreh | 0; } catch { return 0; } };
  let n = depth(), out = false, last = -9e9, box = null;          // n: 쌓아 둔 자리 수. 화면을 새로 열어도(pace.js) 기록에 남아 있어 이어진다
  const arm = () => { if (out || n >= MAX) return; try { H.pushState({oreh: n + 1}, ''); n++; } catch {} };
  // 나간다. 앞의 쪽이 없으면(새 창으로 바로 연 때) 맨 처음 자리까지만 가고, 한 번 더 누르면 전화기가 창을 닫는다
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
    if (n) { out = true; H.go(-n); setTimeout(() => { n = depth(); out = false; }, 400); }   // 남은 자리도 비워 둔다: 틀(게시된 주소) 안에서는 스스로 밖으로 나갈 수 없어, 그대로 두면 다음 누름이 아무 일도 하지 않는다
  });
}
