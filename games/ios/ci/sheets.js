// 1안(방어선)의 그림 담기를 시험기에서 되풀이해 보는 글. smoke.sh 의 sheets 가 앱의 상자로 넣어 돌린다. 게임의 코드는 고치지 않는다.
//   ("game")  지금 게임에 들어 있는 방법 그대로
//   ("copy")  큰 그림에서 조각을 하나씩 그려 옮기는(drawImage) 대신, 게임이 이미 읽어 둔 화소를 그대로 옮긴다(putImageData). 담긴 그림은 똑같다
//   ("plain") 큰 그림을 풀 때 붙이는 두 가지 부탁(알파를 곱하지 말 것, 색을 바꾸지 말 것)만 뺀다. 나머지는 게임의 방법 그대로
// 열 사람과 탈것 둘의 그림을 새 창고에 담고(담기), 창고의 쪽들을 WebGL 로 넘긴 뒤(올리기), 모두 버린다: 새 전투를 여는 것과 같은 일이다. 한 단계가 끝날 때마다 한 줄을 적는다.
(function (how) {
  var app = window.__game.app, P = app.A.constructor.prototype, C = CanvasRenderingContext2D.prototype, T = window.__sheets = window.__sheets || {read: P._read, draw: C.drawImage, open: window.createImageBitmap, px: new WeakMap()};
  P._read = function (path) { return T.read.call(this, path).then(function (s) { if (s && s.img && s.u32) T.px.set(s.img, s); return s; }); };
  window.createImageBitmap = how !== 'plain' ? T.open : function (b) { return T.open.call(window, b); };
  C.drawImage = how !== 'copy' ? T.draw : function (img, sx, sy, sw, sh, dx, dy) {
    var s = arguments.length === 9 && T.px.get(img); if (!s) return T.draw.apply(this, arguments);
    var c = new ImageData(sw, sh), q = new Uint32Array(c.data.buffer), o = sy * s.w + sx, j; for (j = 0; j < sh; j++, o += s.w) q.set(s.u32.subarray(o, o + sw), j * sw); this.putImageData(c, dx, dy);
  };
  var t = performance.now(), A = new app.A.constructor(), cv = document.createElement('canvas'), gl;
  var say = function (what) { console.warn('그림 ' + what + ' ' + how + ' ' + Math.round(performance.now() - t) + 'ms, 2048x2048 ' + A.pages.length + '장'); };
  A.add({units: ['rok_rifle', 'rok_bar', 'rok_mg', 'rok_officer', 'nk_rifle', 'nk_mg', 'civ_man', 'civ_woman', 'us_rifle', 'pva_rifle'], vehicles: ['t34', 'su76']}).then(function () {
    A.pages.forEach(function (p) { p.ctx.getImageData(0, 0, 1, 1); }); say('담기');      // 화소 하나를 읽으면, 맡긴 그리기가 모두 끝날 때까지 기다리게 된다
    setTimeout(function () {
      cv.width = cv.height = 16; gl = cv.getContext('webgl2'); t = performance.now(); A.glArray(gl); gl.finish(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); say('올리기');
    }, 5000);
    setTimeout(function () {
      var x = gl && gl.getExtension('WEBGL_lose_context'); if (x) x.loseContext(); A.pages.forEach(function (p) { p.canvas.width = p.canvas.height = 1; }); C.drawImage = T.draw; P._read = T.read; window.createImageBitmap = T.open; say('버리기'); A = gl = cv = null;
    }, 10000);
  });
  return 'sheets ' + how;
})
