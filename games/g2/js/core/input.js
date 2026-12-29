// 손가락·마우스·키보드를 임무 명령으로 바꾼다. HUD 가 스스로 입력을 받을 때는 쓰지 않는다(createMission({input:false})).
//  빈 곳을 끌면 둘러보고, 톡 누르면 그곳으로 조준경을 연다(열린 채로 있다). 다시 톡 누르면 쏜다.
//  조준판을 누르고 있으면 조준경이 올라오고, 끌어서 겨누고, 놓으면 쏜다. 두 번째 손가락·X·Esc 는 취소.
export function attachInput(m, el, {toLocal = (x, y) => ({x, y}), pad = null, u = () => 1} = {}) {
  const P = new Map(), keys = {}, off = [];
  let aim = null;
  const on = (t, n, f, o) => { t.addEventListener(n, f, o); off.push(() => t.removeEventListener(n, f, o)) }, loc = e => toLocal(e.clientX, e.clientY), auto = () => m.weaponKind === 'auto';
  const press = () => auto() ? m.mountedFire(true) : m.aimStart(), release = () => auto() ? m.mountedFire(false) : m.aimRelease();

  const down = (e, isPad) => {
    const p = loc(e), mouseAim = e.button === 2;
    if (aim != null && aim !== e.pointerId) { m.aimCancel(); aim = null; return }                 // 두 번째 손가락 = 취소
    P.set(e.pointerId, {...p, x0: p.x, y0: p.y, t: performance.now(), aim: isPad || mouseAim});
    if (isPad || mouseAim) { aim = e.pointerId; press() }
  };
  const move = e => {
    const s = P.get(e.pointerId);
    if (!s) return;
    const p = loc(e), dx = (p.x - s.x) / u(), dy = (p.y - s.y) / u();
    s.x = p.x; s.y = p.y;
    if (s.aim && !auto()) m.aimMove(dx, dy); else m.look(dx, dy);
  };
  const up = e => {
    const s = P.get(e.pointerId);
    if (!s) return;
    P.delete(e.pointerId);
    if (aim === e.pointerId) { aim = null; if (e.type === 'pointercancel') m.aimCancel(); else release(); return }
    const tap = performance.now() - s.t < 260 && Math.hypot(s.x - s.x0, s.y - s.y0) < 10 * u();
    if (tap && e.type !== 'pointercancel') { if (m.state.phase === 'bulletcam') m.bc.skip(); else if (m.latched && m.scope.ready) m.trigger(); else m.tapAim(s.x, s.y) }
  };
  on(el, 'pointerdown', e => { e.preventDefault(); el.setPointerCapture?.(e.pointerId); down(e, false) });
  if (pad) on(pad, 'pointerdown', e => { e.preventDefault(); e.stopPropagation(); pad.setPointerCapture?.(e.pointerId); down(e, true) });
  for (const t of pad ? [el, pad] : [el]) { on(t, 'pointermove', move); on(t, 'pointerup', up); on(t, 'pointercancel', up); on(t, 'contextmenu', e => e.preventDefault()) }

  on(window, 'keydown', e => {
    if (e.repeat) return;
    const k = e.key.toLowerCase(); keys[k] = 1;
    if (k === ' ' || k === 'f') { e.preventDefault(); press() } else if (k === 'escape' || k === 'x') m.aimCancel(); else if (k === 'r') m.reload(); else if (k === 'c' || k === 'control') m.duck(true);
    else if (k === 'm') m.mark(); else if (k >= '1' && k <= '3') m.support(+k - 1); else if (k === 'enter') m.skipIntro();
  });
  on(window, 'keyup', e => { const k = e.key.toLowerCase(); keys[k] = 0; if (k === ' ' || k === 'f') release(); else if (k === 'c' || k === 'control') m.duck(false) });
  const tick = setInterval(() => {
    const s = m.state.phase === 'scope' ? 2.2 : 7, x = (keys.arrowright || keys.d ? 1 : 0) - (keys.arrowleft || keys.a ? 1 : 0), y = (keys.arrowdown || keys.s ? 1 : 0) - (keys.arrowup || keys.w ? 1 : 0);
    if (x || y) m.look(x * s, y * s);
  }, 16);
  off.push(() => clearInterval(tick));
  return () => { for (const f of off) f(); off.length = 0 };
}
