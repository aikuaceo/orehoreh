// 함께하기: 후원 영상 자리, 마음 보태기, 장부. 지금은 시연이라 결제도 통신도 하지 않는다. (기록 담당)
// 정식으로 내는 앱에는 이 파일을 담지 않는다: 앱을 묶는 도구(android/build.mjs, ios/build.mjs 의 --release)가 아래의 '후원사 영상이 들어갈 자리입니다'가 든 파일을 찾아 뺀다.
// 두 스토어 모두 시연 화면과, 숨겨 두었을 뿐 그대로 든 기능을 돌려보낸다. 부르는 곳은 record.js 한 곳이고, 늘 나중에 부른다(import())
import {h, clamp, won, tap, head, sheet} from './record_ui.js';
import {fit} from './record_scenes.js';

const WHO = '살아 계신 참전유공자와 홀로 남은 배우자, 그리고 참전국의 참전용사와 후손에게 전합니다. 방금 본 분 개인에게 가는 돈은 아닙니다.';
const ZERO = '오레의 몫은 0원입니다. 결제 수수료와 전달 비용은 장부에 공개합니다.';
const TEEN = '만 19세 미만은 결제할 수 없습니다. 영상과 이름 기억하기는 할 수 있습니다.';
const MIN = 1000, MAX = 100000, SUMS = [3000, 5000, 10000];
const demo = () => h('span', {class: 'rec-demo'}, '시연');

function ledger(box) {
  const rows = [['받은 돈', '0원'], ['결제 수수료', '0원'], ['전달 비용', '0원'], ['전한 돈', '0원'], ['전한 곳', '아직 없음'], ['오레의 몫', '0원']];
  sheet(box, '장부', [
    h('p', {}, demo(), ' 이 화면은 시연이라 장부가 비어 있습니다.'),
    h('table', {class: 'rec-ledger'}, h('tbody', {}, rows.map(([k, v]) => h('tr', {}, h('th', {scope: 'row'}, k), h('td', {}, v))))),
    h('p', {class: 'sm'}, '정식 서비스에서는 받은 돈과 전한 돈, 그 사이에 든 비용을 달마다 이 표에 적어 누구나 볼 수 있게 합니다. 돈을 받아 전하는 단체에도 운영비가 듭니다. 그 몫도 여기에 함께 적습니다.')]);
}

export function give(box, back = '') {                       // back: 기록실에서 연 때의 마지막 단추 글
  return new Promise(done => {
    const on = back || '다음으로';
    const end = r => { box.onesc = box.onkey = null; done(r); };
    const lead = (title, ...text) => h('div', {class: 'g-lead'}, h('h2', {class: 'rec-title'}, title), text);
    const frame = (kind, ...kids) => {
      box.onkey = null;
      box.set(h('div', {class: 'rec-give rec-roll ' + kind}, head(box, [h('b', {}, '함께하기'), demo()], null), h('div', {class: 'rec-give-body rec-roll'}, h('div', {class: 'g-in'}, kids)),
        h('div', {class: 'rec-give-foot'}, h('p', {}, h('b', {}, '받는 분 '), WHO), h('p', {}, ZERO, ' ', tap('text inline', '장부 보기', () => ledger(box))), h('p', {}, TEEN))));
      box.el.focus({preventScroll: true});
    };
    box.atEnd(() => end({choice: 'next'}));
    choose();

    function choose() {
      const three = [['후원 영상 보기', '15초 영상을 봅니다. 도중에 나가도 됩니다.', video], ['마음 보태기', '보낼 금액을 직접 고릅니다.', amount], [on, back ? '책꽂이로 돌아갑니다.' : '그대로 계속합니다.', () => end({choice: 'next'})]];
      box.onesc = () => end({choice: 'next'});
      frame('choose', lead('마음 가는 대로 골라 주세요', h('p', {class: 'rec-note'}, '하지 않아도 괜찮습니다. 무엇을 골라도 게임은 달라지지 않습니다.')),
        h('div', {class: 'g-three'}, three.map(([t, s, f]) => tap('choice', '', f, {'aria-label': `${t}. ${s}`, kids: [h('b', {}, t), h('span', {}, s)]}))));
      box.say('함께하기. 세 가지 가운데 고를 수 있습니다. 하지 않아도 괜찮습니다.');
    }
    // 후원 영상 자리: 언제든 나갈 수 있다. 끝까지 보면 정식 서비스에서 무슨 일이 일어나는지 말한다
    function video() {
      const T = 15000, t0 = performance.now(), cv = h('canvas', {'aria-hidden': 'true'}), sec = h('span', {class: 'sec'}, '15초'), bar = h('i', {class: 'bar'});
      let left = false;
      const quit = () => { if (!left) { left = true; choose(); } };
      box.onesc = quit;
      box.set(h('div', {class: 'rec-film', role: 'group', 'aria-label': '후원 영상 자리'}, cv, h('div', {class: 'f-top'}, demo(), sec, tap('quiet', '그만 보기', quit)), h('p', {class: 'f-cap'}, '후원사 영상이 들어갈 자리입니다'), bar));
      box.say('시연 영상이 나옵니다. 15초이며 언제든 그만 볼 수 있습니다.');
      (function loop() {
        if (left || !box.alive) return;
        const t = Math.min(1, (performance.now() - t0) / T);
        film(box, cv, box.calm ? .8 : t); sec.textContent = Math.ceil((1 - t) * T / 1000) + '초'; bar.style.transform = `scaleX(${t})`;
        if (t < 1) return requestAnimationFrame(loop);
        left = true; seen();
      })();
    }
    function seen() {
      const go = () => end({choice: 'video', watched: true});
      box.onesc = go;
      frame('done', lead('영상이 끝났습니다',
        h('p', {class: 'rec-deed'}, '정식 서비스에서는 영상 한 편을 끝까지 볼 때마다, 후원사가 미리 정한 금액을 등록된 비영리단체에 직접 보냅니다. 그 돈은 오레를 거치지 않습니다.'),
        h('p', {class: 'rec-note'}, '지금은 시연이라 실제로 보내지는 돈이 없습니다.')), h('div', {class: 'g-go'}, tap('main', on, go, {}, 'ui_confirm')));
    }
    // 금액: 아무것도 미리 골라 두지 않는다
    function amount() {
      let val = null, own = false, typed = '';
      const ok = tap('main', '계속', () => paid(val), {disabled: true}, 'ui_confirm'), show = h('output', {class: 'g-show'}), note = h('p', {class: 'g-msg', 'aria-live': 'polite'});
      const sums = [...SUMS.map(c => tap('sum', won(c) + '원', () => { own = false; val = c; paint(); })), tap('sum', '직접 입력', () => { own = true; typed = ''; paint(); })];
      const put = k => {
        if (k === '지움') typed = typed.slice(0, -1);
        else if (!(typed === '' && /^0+$/.test(k))) typed = (typed + k).slice(0, 6);
        paint();
      };
      const keys = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '00', '0', '지움'].map(k => tap('key', k, () => put(k), k === '지움' ? {'aria-label': '한 자리 지우기'} : {}));
      const pad = h('div', {class: 'g-pad'}, show, h('div', {class: 'g-keys'}, keys));
      function paint() {
        if (own) { const n = +typed || 0; show.textContent = won(n) + '원'; val = n >= MIN && n <= MAX ? n : null; }
        sums[SUMS.length].textContent = own && typed ? won(+typed) + '원' : '직접 입력';
        sums.forEach((s, i) => { const on = i < SUMS.length ? !own && val === SUMS[i] : own; s.setAttribute('aria-pressed', on); s.classList.toggle('on', on); });
        pad.hidden = !own; ok.disabled = !val;
        note.textContent = val ? `${won(val)}원을 골랐습니다.` : own ? `${won(MIN)}원부터 ${won(MAX)}원까지 적을 수 있습니다.` : '금액을 고르면 계속할 수 있습니다.';
      }
      frame('sums', lead('마음 보태기', h('p', {class: 'rec-note'}, '얼마든 괜찮습니다. 이 화면은 시연이라 결제하지 않습니다.')),
        h('div', {class: 'g-pick'}, h('div', {class: 'g-sum', role: 'group', 'aria-label': '보낼 금액'}, sums), pad), h('div', {class: 'g-go'}, note, h('div', {class: 'g-two'}, tap('line', '뒤로', choose), ok)));
      box.onesc = choose;
      box.onkey = e => { if (!own) return; if (/^\d$/.test(e.key)) put(e.key); else if (e.key === 'Backspace') put('지움'); };
      paint();
    }
    function paid(val) {
      const go = () => end({choice: 'amount', amount: val});
      frame('done', lead('시연이라 결제하지 않습니다', h('p', {class: 'rec-deed'}, `고른 금액은 ${won(val)}원입니다. 정식 서비스에서는 이 자리에서 어른인지 확인하고 결제합니다. 받은 돈과 전한 돈은 모두 장부에 적습니다.`)),
        h('div', {class: 'g-go'}, h('div', {class: 'g-two'}, tap('line', '장부 보기', () => ledger(box)), tap('main', on, go, {}, 'ui_confirm'))));
      box.onesc = go;
    }
  });
}

// ───────────── 후원 영상 자리: 산마을에 아침이 온다. t = 0~1
const mix = (a, b, k) => a.map((v, i) => Math.round(v + (b[i] - v) * k)), rgb = a => `rgb(${a})`;
const PAL = {
  ink: {night: [196, 186, 166], day: [243, 234, 214], low: [214, 200, 176], glow: [232, 196, 160], far: [176, 166, 150], near: [52, 46, 44], far2: [206, 192, 170], near2: [62, 54, 50], sun: '#c9563f', roof: '#3a3330', bird: 'rgba(40,34,32,.7)', mist: .26},
  sky: {night: [17, 24, 34], day: [206, 194, 176], low: [44, 52, 64], glow: [240, 204, 160], far: [58, 70, 84], near: [14, 19, 24], far2: [150, 132, 122], near2: [40, 42, 44], sun: '#fff3da', roof: '#0d1115', bird: 'rgba(20,24,30,.75)', mist: .10},
};
const ridge = (k, x) => Math.sin(x * 1.3 + k * 2.1) * .5 + Math.sin(x * 2.7 + k * 4.4) * .28 + Math.sin(x * 6.1 + k) * .13 + Math.sin(x * 13.7 + k * 3) * .05;

function film(box, cv, t) {
  const f = fit(cv, 1.5); if (!f) return;
  const {c, W, H} = f, u = box.u, e = t * t * (3 - 2 * t), ink = box.skin === 'scroll', P = PAL[ink ? 'ink' : 'sky'];
  const sky = c.createLinearGradient(0, 0, 0, H * .8);
  sky.addColorStop(0, rgb(mix(P.night, P.day, e * .8))); sky.addColorStop(1, rgb(mix(P.low, P.glow, e)));
  c.fillStyle = sky; c.fillRect(0, 0, W, H);
  if (!ink && t < .7) for (let i = 0; i < 46; i++) {                                    // 별
    c.globalAlpha = (1 - t / .7) * (.25 + .5 * (i * 7 % 5) / 5); c.fillStyle = '#fff';
    c.fillRect(i * .6180339 * W * 1.7 % W, i * i * .137 * H % (H * .46), 1.3 * u, 1.3 * u);
  }
  const sx = W * .62, sy = H * (.66 - .30 * e), glow = c.createRadialGradient(sx, sy, 0, sx, sy, Math.max(W, H) * .55);      // 해
  glow.addColorStop(0, `rgba(255,236,205,${.75 * e})`); glow.addColorStop(.25, `rgba(255,214,168,${.32 * e})`); glow.addColorStop(1, 'rgba(255,214,168,0)');
  c.globalAlpha = 1; c.fillStyle = glow; c.fillRect(0, 0, W, H);
  c.globalAlpha = e; c.fillStyle = P.sun; c.beginPath(); c.arc(sx, sy, Math.min(W, H) * .075, 0, 7); c.fill(); c.globalAlpha = 1;

  const span = Math.max(W, H * 1.35);                                                   // 세로로 긴 화면에서도 산이 뾰족해지지 않게
  for (let k = 0; k < 5; k++) {
    const d = k / 4, base = H * (.56 + d * .34), tall = Math.min(H * .13, W * .2) * (1 - .23 * d), move = t * 18 * (d + .2) * u, line = x => base - ridge(k, (x + move) / span * 6.28) * tall;
    c.fillStyle = rgb(mix(mix(P.far, P.near, d), mix(P.far2, P.near2, d), e * .85));
    c.beginPath(); c.moveTo(0, H); for (let x = 0; x <= W + 4; x += 4) c.lineTo(x, line(x)); c.lineTo(W + 4, H); c.fill();
    const mist = c.createLinearGradient(0, base - tall * .4, 0, base + H * .16);
    mist.addColorStop(0, 'rgba(255,240,220,0)'); mist.addColorStop(1, `rgba(255,240,220,${P.mist + .12 * e * (1 - d)})`);
    c.fillStyle = mist; c.fillRect(0, base - tall * .4, W, H * .2);
    if (k === 3) village(c, W, H, line, P, clamp(1.25 - t * 1.5, 0, 1));
  }
  c.strokeStyle = P.bird; c.lineWidth = 1.3 * u;                                        // 새 여섯 마리
  for (let i = 0; i < 6; i++) {
    const m = clamp((t - .28) * 1.5, 0, 1.1), x = W * (-.08 + m - i * .028), y = H * (.30 - .05 * m) + Math.abs(i - 2) * H * .02 + Math.sin(t * 9 + i) * H * .004, w = Math.min(H, W) * .018, beat = Math.sin(t * 46 + i * 1.7) * .5;
    c.beginPath(); c.moveTo(x - w, y - w * beat); c.quadraticCurveTo(x - w * .4, y - w * .35, x, y); c.quadraticCurveTo(x + w * .4, y - w * .35, x + w, y - w * beat); c.stroke();
  }
}
// 초가집 일곱 채. 날이 밝으면 창의 불이 꺼진다
function village(c, W, H, line, P, lamp) {
  const w = Math.min(H * .021, W * .02);
  for (let i = 0; i < 7; i++) {
    const x = W * .16 + (i * 2.55 + (i % 3) * .7) * w, y = line(x) + H * .035 + (i % 2) * w * .7;
    c.fillStyle = P.roof; c.beginPath(); c.moveTo(x - w * 1.5, y); c.quadraticCurveTo(x, y - w * 1.7, x + w * 1.5, y); c.fill(); c.fillRect(x - w * 1.05, y, w * 2.1, w);
    c.fillStyle = `rgba(255,206,130,${.95 * lamp + .05})`; c.fillRect(x - w * .3, y + w * .18, w * .6, w * .55);
  }
}
