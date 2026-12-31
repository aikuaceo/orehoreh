// 아이폰 앱이 게임 화면에 심는 다리. 문서가 만들어지자마자(게임의 어떤 스크립트보다 먼저) 돈다. App/Phone.swift 가 읽어 넣는다.
//   ① window.OrehPhone: 안드로이드 앱(Phone.java)이 주는 것과 같은 이름, 같은 꼴이다. status() 는 묻는 자리에서 바로 답해야 하므로, 앱이 미리 밀어 넣어 둔 글(JSON)을 그대로 돌려준다
//      home() 은 대문이 든 앱에만 있다. 게임은 이것이 있을 때만 '게임 고르기'를 띄우므로(shared/app.js), 게임 하나만 담은 앱에는 그 단추가 나오지 않는다
//   ② navigator.vibrate: 아이폰의 웹 화면에는 없다. 같은 꼴로 만들어 앱의 진동으로 잇는다(게임 쪽은 고치지 않는다)
//   ③ 화면 안에서 난 오류(console.error, 잡지 못한 오류, 받아 주지 않은 약속)를 앱에 알린다. 앱은 적어 두었다가 점검표에 싣는다
//   ④ 글씨가 저절로 커지거나, 길게 눌러 그림 저장 창이나 글 고르는 손잡이가 뜨거나, 두 손가락으로 대문이 커지지 않게 한다(안드로이드 앱의 setTextZoom(100), 길게 누르기 막기, 확대 막기와 같은 일)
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
    buzz: function (pattern) { post('buzz', String(pattern == null ? '[]' : pattern)); }
  };
  if (first === 'hub') P.home = function () { post('home', null); };
  Object.defineProperty(window, 'OrehPhone', {value: Object.freeze(P)});
  Object.defineProperty(window, '__orehPhoneState', {value: function (s) { if (typeof s === 'string') state = s; }});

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
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', late, {once: true}); else late();
})();
