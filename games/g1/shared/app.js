// 설치 앱(android/) 안에서만 쓰는 것. pace.js 가 앱의 다리(window.OrehPhone)를 보면 부른다. 인터넷으로 연 게임에서는 받지도 않는다.
// 제목 화면의 오른쪽 위에 '게임 고르기'를 띄워 대문으로 돌아가게 한다. 싸우는 동안에는 전화기의 뒤로 가기가 '잠시 멈췄습니다' 창을 연다.
const P = window.OrehPhone;
if (P?.home) {
  const b = document.createElement('button'); b.type = 'button'; b.textContent = '게임 고르기';
  b.style.cssText = 'position:fixed;right:14px;top:12px;z-index:2147482000;display:none;appearance:none;min-height:44px;padding:0 18px;border-radius:999px;border:1px solid #ffffff3d;background:#0b0d0f9e;color:#f4efe2;font:700 14px/1 "Noto Sans KR",system-ui,sans-serif;letter-spacing:0';
  for (const n of ['pointerdown', 'touchstart', 'mousedown']) b.addEventListener(n, e => e.stopPropagation()); b.addEventListener('click', e => { e.stopPropagation(); P.home() });
  document.body.append(b); setInterval(() => { const on = window.__game?.state?.screen === 'title' && !document.getElementById('oc')?.querySelector('.sheet,.pill'); b.style.display = on ? '' : 'none' }, 400);
}
