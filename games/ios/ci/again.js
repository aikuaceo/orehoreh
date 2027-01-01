// 두 전투를 번갈아 되풀이해 여는 글. 전투를 이어 할수록 메모리가 쌓이는지 보려는 것이다. smoke.sh 의 again 이 앱의 상자로 넣어 돌린다. 게임의 코드는 고치지 않는다.
//   (몇 번, 쉬는 초, 여러 곳)   전투를 열어 싸움의 시계로 6초를 스스로 싸우게 두고, 지도(3안은 두루마리)로 나와 쉬었다가 다음 전투를 연다. 화면을 새로 열지 않고 같은 쪽에서 이어 한다
// 전투를 마칠 때와 다 쉬었을 때 한 줄씩 적는다. 그때의 메모리는 앱이 5초마다 적는 살핌 줄에 있다(read.py 의 again 이 읽는다).
// '여러 곳'이 1 이면 둘이 아니라 서로 다른 전투 넷을 차례로 돈다(smoke.sh 의 long: 오래 이어 하기)
// 게임이 여덟 판마다 스스로 화면을 새로 열어 비우는 일(shared/pace.js 의 renew)은 막아 둔다: 그 일이 없어도 쌓이지 않아야 한다
(function (times, rest, wide) {
  var G = window.__game, g = location.pathname.split('/')[1], t0 = performance.now();
  var way = {g1: ['battle:chuncheon', 'battle:jangjin', 'map'], g2: ['mission:chuncheon', 'mission:seoul', 'map'], g3: ['field:chuncheon', 'field:dabudong', 'scroll']}[g];      // 점검(shared/check.js)이 여는 차례의 앞 둘과 같다
  if (wide) way.splice(2, 0, way[0].split(':')[0] + ':incheon', way[0].split(':')[0] + ':baekma');
  var N = way.length - 1;
  var wait = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); }, most = function (p, ms) { return Promise.race([Promise.resolve(p), wait(ms)]); };
  var clock = function () { var s = G.state || {}, b = s.battle && typeof s.battle === 'object' ? s.battle : s.field && typeof s.field === 'object' ? s.field : s; return typeof b.t === 'number' ? b.t : 0; };
  window.__pace.hold(true);
  (async function () {
    for (var n = 1; n <= times; n++) {
      var to = way[(n - 1) % N], k, t, at = performance.now();
      G.autoplay(true); await most(G.goto(to), 60000);
      if (g === 'g2') { for (k = 0; k < 300 && !(G.ctx.screen && G.ctx.screen.m && G.ctx.screen.m() && G.ctx.screen.m().phase); k++) await wait(100); G.ctx.screen.m().skipIntro(); }
      G.autoplay(true);
      for (k = 0; k < 120 && clock() < 6; k++) await wait(500);
      t = clock(); if (t < 6) throw new Error(to + ' 의 싸움이 흐르지 않음(시계 ' + t + '초)');
      await most(G.goto(way[N]), 8000);
      console.warn('되풀이 ' + n + '번째 전투를 마침 ' + to + ': 싸움 시계 ' + t.toFixed(1) + '초까지 (' + Math.round((performance.now() - at) / 1000) + '초 걸림)');
      await wait(rest * 1000); console.warn('되풀이 ' + n + '번째 쉼 끝 ' + to);
    }
    console.warn('되풀이 끝 (' + Math.round((performance.now() - t0) / 1000) + '초)');
  })().catch(function (e) { console.warn('되풀이 멈춤: ' + (e && e.message || e)); });
  return 'again ' + times;
})
