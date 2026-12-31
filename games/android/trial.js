// 게임 하나만 담은 '시험' 앱에만 넣는 것. 제목 화면의 오른쪽 위에 '발열 점검'을 띄워 그 게임의 30분 점검(shared/check.js)을 시작하게 한다.
// 모두 담은 앱에서는 같은 자리에 '게임 고르기'가 있고 점검은 대문에서 시작하므로 넣지 않는다.
// build.mjs 가 --only 로 만들 때 이 파일을 게임 옆에 담고 index.html 에 한 줄을 더한다. --release 를 주면 둘 다 하지 않으므로 정식 앱에는 이 단추가 없다.
const el = (tag, css, ...kids) => { const e = document.createElement(tag); e.style.cssText = css; e.append(...kids); return e };
if (window.OrehPhone && !new URLSearchParams(location.search).get('check')) {                          // 점검하는 동안에는 띄우지 않는다. 결과를 닫으면 게임이 새로 열리면서 다시 나온다
  const all = el('div', ''); let up = null; all.id = 'trial'; for (const n of ['pointerdown', 'pointermove', 'pointerup', 'touchstart', 'touchmove', 'mousedown', 'click', 'wheel']) all.addEventListener(n, e => e.stopPropagation(), {passive: true});      // 아래의 제목 화면이 눌리지 않게
  const press = (text, css, f) => { const b = el('button', 'appearance:none;border-radius:999px;color:#f4efe2;font:700 14px/1 "Noto Sans KR",system-ui,sans-serif;letter-spacing:0;' + css, text); b.type = 'button'; b.addEventListener('click', f); return b };
  const shut = () => { up?.remove(); up = null }, open = q => { location.href = location.pathname + '?check=' + q }, big = 'flex:1 1 auto;min-height:48px;padding:0 18px;border-radius:10px;font-size:15px;';      // 모두 담은 앱의 대문이 여는 주소와 같은 꼴이다
  const ask = () => { shut(); all.append(up = el('div', 'position:fixed;inset:0;z-index:2147482500;display:flex;align-items:center;justify-content:center;background:#000a',
    el('div', 'box-sizing:border-box;width:min(92%,440px);max-height:94%;overflow:auto;padding:18px;border:1px solid #57513f;border-radius:14px;background:#191a17;color:#d6cfbd;font:500 14px/1.6 "Noto Sans KR",system-ui,sans-serif;letter-spacing:0;word-break:keep-all;box-shadow:0 18px 60px #000c',
      el('div', 'margin:0 0 6px;font-size:19px;font-weight:800;line-height:1.35;color:#f4efe2', '발열 점검'),
      el('div', 'margin:0 0 14px', '게임이 스스로 30분 동안 싸움을 이어 갑니다. 그동안 온도, 배터리, 메모리와 1초에 그린 장수를 적어 두었다가 끝나면 보여 드립니다. 충전기를 빼고 ‘30분 점검 시작’을 누른 뒤, 끝날 때까지 그대로 두면 됩니다. 놀던 기록은 바뀌지 않습니다.'),
      el('div', 'display:flex;flex-wrap:wrap;gap:8px', press('30분 점검 시작', big + 'border:1px solid #c9a24a;background:#c9a24a;color:#1b1608', () => open('30&first=1')), ...(localStorage.getItem('oreh.check.last') ? [press('지난 결과 보기', big + 'border:1px solid #7a7159;background:#2b2c26', () => open('last'))] : []), press('닫기', big + 'border:1px solid #7a7159;background:#2b2c26', shut))))) };
  const b = press('발열 점검', 'position:fixed;right:8px;top:8px;z-index:2147482000;display:none;width:56px;min-height:50px;padding:0 10px;border:1px solid #ffffff3d;border-radius:14px;background:#0b0d0f9e;font-size:13.5px;line-height:1.35', ask);      // 두 줄로 좁게: 무명의 제목 글씨를 가리지 않는다
  window.__back = () => { if (!up) return false; shut(); return true };      // 앱의 뒤로 가기: 열어 둔 안내부터 닫는다
  all.append(b); document.body.append(all); setInterval(() => { const on = window.__game?.state?.screen === 'title' && !document.querySelector('.veil,.sheet-back,#oc .pill'); b.style.display = on ? '' : 'none'; if (!on) shut() }, 400);      // 제목 위에 다른 창이 열려 있으면 비켜 있는다
}
