// 아이폰 앱이 게임 화면에 심는 다리. 문서가 만들어지자마자(게임의 어떤 스크립트보다 먼저) 돈다. App/Phone.swift 가 읽어 넣는다.
//   ① window.OrehPhone: 안드로이드 앱(Phone.java)이 주는 것과 같은 이름, 같은 꼴이다. status() 는 묻는 자리에서 바로 답해야 하므로, 앱이 미리 밀어 넣어 둔 글(JSON)을 그대로 돌려준다
//      home() 은 대문이 든 앱에만 있다. 게임은 이것이 있을 때만 '게임 고르기'를 띄우므로(shared/app.js), 게임 하나만 담은 앱에는 그 단추가 나오지 않는다
//   ② navigator.vibrate: 아이폰의 웹 화면에는 없다. 같은 꼴로 만들어 앱의 진동으로 잇는다(게임 쪽은 고치지 않는다)
//   ③ 화면 안에서 난 오류(console.error, 잡지 못한 오류, 받아 주지 않은 약속)를 앱에 알린다. 앱은 적어 두었다가 점검표에 싣는다
//   ④ 글씨가 저절로 커지거나, 길게 눌러 그림 저장 창이나 글 고르는 손잡이가 뜨거나, 두 손가락으로 대문이 커지지 않게 한다(안드로이드 앱의 setTextZoom(100), 길게 누르기 막기, 확대 막기와 같은 일)
//   ⑤ 캔버스에 그려 둔 그림이 날아갔는지 살펴 앱에 알린다. 앱은 같은 게임을 가볍게 다시 연다
//   ⑥ 알림 센터나 제어 센터, 전화 화면이 위를 덮은 동안 게임이 스스로 멈추게 한다
//   ⑦ 놀던 기록을 앱 쪽에도 곧바로 한 벌 더 적는다. 적자마자 앱이 죽어도 남게
(function () {
  'use strict';
  var H = window.webkit && window.webkit.messageHandlers && window.webkit.messageHandlers.orehPhone;
  if (!H || window.OrehPhone || location.protocol !== 'oreh:') return;
  var first = "__OREH_HOME__";       // 앱이 이 자리에 켜면 여는 쪽을 넣는다: hub, 또는 게임 하나만 담은 앱의 그 게임(g1, g2, g3)
  var state = "__OREH_STATE__";      // 앱이 이 자리에 지금 값을 넣는다. 그 뒤로는 10초마다, 그리고 열 단계나 배터리가 바뀔 때마다 새 값을 밀어 넣는다
  var post = function (t, v) { try { H.postMessage({t: t, v: v}); } catch (e) {} };

  // ── ① 다리
  var P = {
    status: function () { return state; },
    awake: function (on) { post('awake', !!on); },
    checking: function (on) { post('checking', !!on); },
    share: function (text) { post('share', String(text == null ? '' : text)); },
    buzz: function (pattern) { post('buzz', String(pattern == null ? '[]' : pattern)); },
    // ── ⑦ 기록. 부르는 것은 shared/kept.js 이고, 안드로이드의 Phone.java 와 같은 꼴이다. 앱 쪽은 App/Kept.swift
    //    적는 것(keep, drop)은 던지고 간다. 앱은 게임이 보낸 차례대로 받아 그 자리에서 디스크에 적는다
    //    읽는 것(kept)은 게임이 저장을 읽기 전에 바로 답을 받아야 한다. 그래서 쪽이 열릴 때 한 번만 답을 기다리는 길로 묻는다. 받지 못하면 {}: 게임은 웹 화면의 것을 그대로 쓰고 앱 쪽에 다시 옮겨 적는다
    kept: function () { try { var x = new window.XMLHttpRequest(); x.open('GET', '/kept?' + Date.now(), false); x.send(); if (x.status === 200 && x.responseText.charAt(0) === '{') return x.responseText; } catch (e) {} return '{}'; },
    keep: function (k, v) { post('keep', [String(k), String(v)]); },
    drop: function (k) { post('drop', String(k)); }
  };
  if (first === 'hub') P.home = function () { post('home', null); };
  Object.defineProperty(window, 'OrehPhone', {value: Object.freeze(P)});
  Object.defineProperty(window, '__orehPhoneState', {value: function (s) { if (typeof s === 'string') state = s; }});

  // ── ⑥ 덮인 동안. 알림 센터나 제어 센터를 내리면 아이폰은 앱에 '앞에서 물러났다'고만 하고 웹 화면에는 알리지 않는다. 그대로 두면 가려진 채로 싸움이 이어진다.
  //    그래서 그동안은 웹 화면이 뒤로 간 것처럼 보이게 한다(document.hidden 과 visibilitychange). 게임은 뒤로 갔을 때와 똑같이 저장하고, 멈춤 창을 열고, 소리를 멈춘다. 안드로이드 앱의 MainActivity.onWindowFocusChanged 와 같은 일이다
  //    앱이 정말 뒤로 가면 웹 화면도 같은 것을 한 번 더 알린다. 게임이 두 번 듣지 않게, 바뀐 것이 없는 알림은 여기서 삼킨다(이 글이 맨 먼저 돌므로 맨 먼저 듣는다)
  //    손을 한 번도 대지 않은 화면은 그대로 둔다: 켜지는 도중에 세우면 첫 화면이 다 열리지 않는다
  var over = false, played = false, last = false, hid = Object.getOwnPropertyDescriptor(Document.prototype, 'hidden'), vis = Object.getOwnPropertyDescriptor(Document.prototype, 'visibilityState');
  if (hid && hid.get && vis && vis.get) {
    Object.defineProperty(document, 'hidden', {configurable: true, get: function () { return over || hid.get.call(document); }});
    Object.defineProperty(document, 'visibilityState', {configurable: true, get: function () { return over ? 'hidden' : vis.get.call(document); }});
    last = document.hidden;
    addEventListener('visibilitychange', function (e) { if (document.hidden === last) e.stopImmediatePropagation(); else last = document.hidden; }, true);
    var cover = function (on) { on = !!on && played; if (on !== over) { over = on; if (document.hidden !== last) document.dispatchEvent(new Event('visibilitychange', {bubbles: true})); } return over; };
    addEventListener('pointerdown', function () { played = true; if (over) cover(false); }, {capture: true, passive: true});      // 손이 닿았으면 덮여 있지 않다
    Object.defineProperty(window, '__orehCover', {value: cover});
  }

  // ── ② 진동: navigator.vibrate(8) · navigator.vibrate([울림, 쉼, 울림 …]) · navigator.vibrate(0) 은 멈춤
  if (typeof navigator.vibrate !== 'function') {
    var vibrate = function (p) {
      try {
        var a = Array.isArray(p) ? p : [p], out = [], any = false, sum = 0;
        for (var i = 0; i < a.length && i < 64; i++) {
          var ms = Math.max(0, Math.min(1500, Math.round(Number(a[i]) || 0))), on = i % 2 === 0 && ms > 0;
          out.push([ms, on ? (ms <= 35 ? Math.min(255, 110 + ms * 4) : 200) : 0]); sum += ms; any = any || on;      // 짧은 톡(8~30)은 길이만큼 여리게
        }
        if (sum > 6000) return false;
        post('buzz', JSON.stringify(any ? out : [])); return true;
      } catch (e) { return false; }
    };
    try { Object.defineProperty(Navigator.prototype, 'vibrate', {value: vibrate, configurable: true, writable: true}); } catch (e) { try { navigator.vibrate = vibrate; } catch (x) {} }
  }

  // ── ③ 오류 알리기 (한 화면에서 200줄까지만)
  var told = 0, tell = function (s) { if (told++ < 200) post('error', String(s).slice(0, 400)); };
  var where = function (f, l) { if (!f) return ''; try { f = new URL(f, location.href).pathname; } catch (e) {} return ' (' + f + ':' + (l || 0) + ')'; };
  var words = function (a) { try { if (a instanceof Error) return a.stack && a.stack.indexOf(a.message) < 0 ? a.name + ': ' + a.message + ' ' + a.stack.split('\n')[0] : a.name + ': ' + a.message; if (typeof a === 'object' && a !== null) return JSON.stringify(a); } catch (e) {} return String(a); };
  addEventListener('error', function (e) {
    if (e.target && e.target !== window) return;                                              // 그림이나 파일을 못 읽은 것: 앱의 선반이 '없는 파일'로 따로 적는다
    tell((e.message || '오류') + where(e.filename, e.lineno));
  }, true);
  addEventListener('unhandledrejection', function (e) { tell('Unhandled Promise Rejection: ' + words(e.reason)); });
  addEventListener('webglcontextlost', function () { tell('그림 장치를 잃음 (webglcontextlost)'); }, true);
  var err = console.error;
  console.error = function () { try { tell(Array.prototype.map.call(arguments, words).join(' ')); } catch (e) {} return err.apply(console, arguments); };

  // ── ④ 겉모습
  var late = function () {
    try {
      var m = document.querySelector('meta[name="viewport"]'); if (m && !/user-scalable/.test(m.content)) m.content += ',user-scalable=no';
      var s = document.createElement('style'); s.textContent = 'html{-webkit-text-size-adjust:100%;-webkit-touch-callout:none;-webkit-user-select:none}input,textarea{-webkit-user-select:text}'; (document.head || document.documentElement).appendChild(s);
    } catch (e) {}
  };

  // ── ⑤ 그려 둔 그림이 남아 있는지. 아이폰은 캔버스의 그림을 웹 화면과 따로 된 과정에 맡긴다. 메모리가 모자라 그 과정만 죽으면 곧 새로 켜지지만, 그때까지 캔버스에 그려 둔 것은 모두 빈 그림이 된다.
  //    게임은 그것을 모르므로 병사가 보이지 않거나 전투가 열리지 않는다. 그래서 게임 화면에서는 작은 캔버스에 점을 하나 찍어 두고 5초마다, 그리고 앞으로 돌아왔을 때 읽어 본다. 점이 사라졌으면 앱에 한 번만 알린다
  var dot = null, gone = false, shown = -1e9, sure = false;                                 // sure: 한 번은 제대로 읽혔다. 그때부터만 살핀다. 캔버스를 읽지 못하게 막아 둔 전화기에서 멀쩡한 게임을 자꾸 다시 열지 않게
  var look = function () { try { return dot.getImageData(0, 0, 1, 1).data[1] > 99 ? 0 : 5; } catch (e) { return 1; } };      // 0 그대로 있음 · 5 사라짐 · 1 지금은 읽지 못함(그 과정이 밀려 있거나 새로 켜지는 중)
  var peek = function (bad) {
    if (!dot || gone || document.hidden) return;
    var k = look(); if (!k) sure = true; if (!k || !sure) return;
    bad = (bad || 0) + k; if (bad < 10) { setTimeout(function () { peek(bad); }, 1000); return; }      // 1초 뒤에 다시 보아도 사라져 있거나, 10초쯤 내내 읽지 못할 때만
    gone = true; post('blank', performance.now() - shown < 15000);                            // 앞으로 돌아온 지 얼마 되지 않았으면, 뒤에 있는 동안 아이폰이 자리를 비운 것이다
  };
  // 발열 점검을 하던 중에 이 일로 닫히는 것은 스스로 나간 것이 아니다. '도중에 나감'이 아니라 '꺼짐'으로 적히도록 점검이 닫히는 때를 적지 못하게 한다(shared/check.js). 놀던 기록은 점검이 따로 맡아 두므로 잃을 것이 없다
  var hush = function (e) { try { if (gone && localStorage.getItem('oreh.check.run')) e.stopImmediatePropagation(); } catch (x) {} };
  var draw = function () {
    if (!/^\/g[1-3]\//.test(location.pathname)) return;
    try { var c = document.createElement('canvas'); c.width = c.height = 2; var g = c.getContext('2d'); g.fillStyle = '#0c0'; g.fillRect(0, 0, 2, 2); dot = g; sure = !look(); } catch (e) {}
    setInterval(function () { peek(); }, 5000);
    document.addEventListener('visibilitychange', function () { if (!document.hidden) { shown = performance.now(); peek(); } });
  };
  addEventListener('pagehide', hush, true); document.addEventListener('visibilitychange', hush, true);
  var ready = function () { late(); draw(); };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ready, {once: true}); else ready();
})();
