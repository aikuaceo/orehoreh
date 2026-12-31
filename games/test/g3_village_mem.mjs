// 3안 마을: 여러 번 여닫아도 메모리와 그림 자원이 쌓이지 않는지 잰다(가벼운 화질에서도 3D 마을을 쓰게 된 뒤로 꼭 재야 한다).
//   N=10 node test/pub.mjs <묶은 폴더> --size 801x791 --dpr 1 --touch --query "q=low&nofield=1&seed=1" --time 100 --do test/g3_village_mem.mjs --out x.png
// 재는 것: 살아 있는 WebGL 화면(닫으면 0이어야 한다), 살아 있는 그림 자원(텍스처·버퍼·프로그램·프레임버퍼), 글 힙(쓰레기를 치운 뒤), 화면 요소와 듣는 이의 수.
// 보는 법: 닫을 때마다 WebGL 화면이 통째로 없어져야 한다(r.forceContextLoss). 화면이 없어지면 그 안의 텍스처·프로그램은 함께 풀리므로,
//   하나하나 지우지 않고 화면째 버린 것(닫을 때마다 텍스처 4·프로그램 2·프레임버퍼 3)은 알림으로만 적는다. 정점 버퍼는 하나하나 지워져 0 이어야 한다.
//   글 힙은 가운데 번째와 마지막 번째를 견준다(처음 몇 번은 풀어 둔 모형 묶음과 번역된 코드가 자리를 잡느라 는다).
// FIELD=1: 전장이 떠 있는 채로 잰다(주소에서 nofield 를 뺀다. 실제로는 늘 전장이 있는 채로 마을을 연다). 전장의 WebGL 화면 하나와 그 버퍼는 남아 있어야 하고, 늘지 않아야 한다.
// BASE=gear: 마을 대신 다른 화면을 여닫아 본다(전장이 떠 있을 때 힙이 느는 것이 마을 때문인지 견주는 바탕값).
export default async ({page, ev, sleep, log}) => {
  const N = +(process.env.N || 10), FIELD = !!process.env.FIELD, BASE = process.env.BASE || ''; let bad = 0; const no = (w, ...a) => { bad++; log('  [안 됨]', w, ...a) }, ok = (w, ...a) => log('  [됨]', w, ...a);
  const cdp = await page.context().newCDPSession(page); await cdp.send('HeapProfiler.enable');
  await sleep(400); await ev(() => window.__game.rich(.6));
  await ev(() => { const G = window.__gl = {ctx: [], live: {Texture: 0, Buffer: 0, Program: 0, Framebuffer: 0, Renderbuffer: 0, VertexArray: 0, Shader: 0}};
    const g = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (k, ...a) { const c = g.call(this, k, ...a); if (c && /webgl/.test(k) && !G.ctx.some(r => r.deref() === c)) G.ctx.push(new WeakRef(c)); return c };
    for (const P of [globalThis.WebGL2RenderingContext?.prototype, globalThis.WebGLRenderingContext?.prototype]) if (P) for (const k of Object.keys(G.live)) { const c = P['create' + k], d = P['delete' + k]; if (c) P['create' + k] = function (...a) { G.live[k]++; return c.apply(this, a) }; if (d) P['delete' + k] = function (o) { if (o) G.live[k]--; return d.call(this, o) } }
    G.read = () => ({ctx: G.ctx.map(r => r.deref()).filter(c => c && !c.isContextLost()).length, made: G.ctx.length, ...G.live}) });
  const until = async (fn, ms) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { if (await fn()) return Date.now() - t0; await sleep(60) } return -1 };
  const measure = async () => { for (let i = 0; i < 3; i++) { await cdp.send('HeapProfiler.collectGarbage'); await sleep(120) } const h = await cdp.send('Runtime.getHeapUsage'), d = await cdp.send('Memory.getDOMCounters'), g = await ev(() => window.__gl.read()); return {heap: +(h.usedSize / 1048576).toFixed(2), nodes: d.nodes, listeners: d.jsEventListeners, ...g} };
  const q = await ev(() => window.__game.app.quality?.()); log('  화질 ' + q + ', ' + N + '번 여닫음' + (FIELD ? ', 전장이 떠 있는 채로' : '') + (BASE ? ', 마을 대신 ' + BASE : ''));
  const rows = [], times = [];
  for (let i = 1; i <= N; i++) {
    if (BASE) { await ev(s => window.__game.goto(s), BASE); await sleep(1500); times.push(0); await ev(() => window.__game.goto('growth:train')); await sleep(300); if (i === 1 || i === 2 || i === Math.ceil(N / 2) || i === N) { const m = await measure(); rows.push([i, m]); log(`  ${i}번째 닫은 뒤: 힙 ${m.heap}MB, 요소 ${m.nodes}, 듣는 이 ${m.listeners}, 살아 있는 WebGL 화면 ${m.ctx}, 버퍼 ${m.Buffer}`) } continue }
    await ev(() => window.__game.goto('village')); const t = await until(() => ev(() => { const el = document.querySelector('#menu .s-village'); return el && el.classList.contains('v3') && !el.classList.contains('wait') }), 15000); if (t < 0) { no(i + '번째에 3D 마을이 뜨지 않음'); break } times.push(t);
    if (i === 1 || i === N) { const open = await ev(() => window.__gl.read()); log(`  ${i}번째 열린 동안: 화면 ${open.ctx}, 텍스처 ${open.Texture}, 버퍼 ${open.Buffer}, 프로그램 ${open.Program}`) }
    await sleep(350); await ev(() => window.__game.goto('growth:train')); await sleep(300);
    if (i === 1 || i === 2 || i === Math.ceil(N / 2) || i === N) { const m = await measure(); rows.push([i, m]); log(`  ${i}번째 닫은 뒤: 힙 ${m.heap}MB, 요소 ${m.nodes}, 듣는 이 ${m.listeners}, 살아 있는 WebGL 화면 ${m.ctx}(만든 것 ${m.made}), 텍스처 ${m.Texture}, 버퍼 ${m.Buffer}, 프로그램 ${m.Program}, 프레임버퍼 ${m.Framebuffer}, 셰이더 ${m.Shader}`) } }
  log('  뜨는 데 걸린 시간(ms): ' + times.join(' '));
  const a = rows.find(r => r[0] === 2)?.[1], b = rows[rows.length - 1]?.[1]; if (!a || !b || rows[rows.length - 1][0] !== N) { no('끝까지 재지 못함'); throw new Error('안 된 것 ' + bad + '개') }
  if (FIELD) { if (b.ctx === 1) ok('닫은 뒤에는 전장의 WebGL 화면 하나만 남음', '만든 것 ' + b.made); else no('닫은 뒤에 살아 있는 WebGL 화면이 하나가 아님', b.ctx) } else if (b.ctx === 0) ok('닫은 뒤에 살아 있는 WebGL 화면이 없음', '만든 것 ' + b.made); else no('닫은 뒤에도 WebGL 화면이 살아 있음', b.ctx);
  const mid = rows.find(r => r[0] === Math.ceil(N / 2))?.[1] || a, gl = k => b[k] - a[k];
  log('  [알림] 화면째 버린 그림 자원(2번째 → ' + N + '번째): ' + ['Texture', 'Program', 'Framebuffer', 'Renderbuffer', 'VertexArray'].map(k => k + ' ' + (gl(k) >= 0 ? '+' : '') + gl(k)).join(', '));
  if (FIELD) { if (b.Buffer === a.Buffer) ok('정점 버퍼가 늘지 않음(전장 몫만 남음)', b.Buffer); else no('정점 버퍼가 늚', a.Buffer + ' → ' + b.Buffer) } else if (b.Buffer === 0) ok('정점 버퍼는 닫을 때 모두 지워짐'); else no('지워지지 않은 정점 버퍼가 있음', b.Buffer);
  const dh = +(b.heap - mid.heap).toFixed(2), per = +(dh / (N - Math.ceil(N / 2))).toFixed(3); if (dh < 1.2 && per < .12) ok('글 힙이 쌓이지 않음', `${Math.ceil(N / 2)}번째 ${mid.heap} → ${N}번째 ${b.heap}MB (${dh >= 0 ? '+' : ''}${dh}MB, 한 번에 ${per}MB)`); else no('글 힙이 쌓임', `${Math.ceil(N / 2)}번째 ${mid.heap} → ${N}번째 ${b.heap}MB, 한 번에 ${per}MB`);
  const dn = b.nodes - a.nodes, dl = b.listeners - a.listeners; if (dn < 150 && dl < 60) ok('화면 요소와 듣는 이가 쌓이지 않음', `요소 ${dn >= 0 ? '+' : ''}${dn}, 듣는 이 ${dl >= 0 ? '+' : ''}${dl}`); else no('화면 요소나 듣는 이가 쌓임', `요소 +${dn}, 듣는 이 +${dl}`);
  if (bad) throw new Error('안 된 것 ' + bad + '개'); log('  모두 됨');
};
