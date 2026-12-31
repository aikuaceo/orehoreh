// 3안의 싸움 소리를 갈래마다 따로 받아 적는다: 음악 · 효과음(누르개 앞뒤) · 주인공의 타격 소리 · 스피커로 나가는 모두. 재는 일은 tools/audio/mixrec.py 가 한다.
//   받아 적는 작은 프로그램(__rec.js)을 폴더에 하나 써 넣으므로, 공개할 폴더가 아니라 베낀 폴더(cp -al)로 돌린다
//   DIR=<베낀 폴더> OUT=<앞이름> HERO=mumyeong|muin SEC=30 node test/pub.mjs <베낀 폴더> --size 640x360 --dpr 1 --touch --query "q=low&seed=1&hero=mumyeong" --time 110 --do test/g3_mix.mjs --out x.png
//   ULT=1 이면 필살기(사신무·무명검)를 쓰면서 받아 적는다. BATTLE=<전투 id>
//   그림은 그리지 않고 싸움만 실제 빠르기로 돌린다. 소리는 브라우저가 실제로 섞은 것 그대로다(누르개, 둥근 누름까지).
import fs from 'fs';
const REC = `registerProcessor('rec', class extends AudioWorkletProcessor { constructor(o) { super(); this.n = o.processorOptions.n; this.k = 0; this.L = 4096; this.b = new Int16Array(this.n * this.L) }
  process(I) { const x = I[0]; for (let c = 0; c < this.n; c++) { const s = x[c]; if (s) for (let i = 0; i < 128; i++) this.b[(this.k + i) * this.n + c] = Math.max(-32768, Math.min(32767, Math.round(s[i] * 16384))) } this.k += 128; if (this.k >= this.L) { this.port.postMessage({t: currentTime, b: this.b.slice(0)}); this.b.fill(0); this.k = 0 } return true } })`;
export default async ({page, ev, sleep, log}) => {
  const SEC = +(process.env.SEC || 30), HERO = process.env.HERO || 'mumyeong', OUT = process.env.OUT, DIR = process.env.DIR, BAT = process.env.BATTLE || 'haman';
  fs.writeFileSync(DIR + '/__rec.js', REC); await sleep(400);
  await ev(() => {                                                             // 소리 틀이 처음 만들어질 때 이어진 줄을 모두 적어 두었다가, 갈래를 찾는다
    const E = window.__edge = [], o = AudioNode.prototype.connect; let done = false; window.__hits = []; window.__nm = null;
    AudioNode.prototype.connect = function (d, ...a) { if (!done) { E.push([this, d]); if (d === this.context.destination) done = true } else if (window.__world && d === window.__world && window.__nm) o.call(this, window.__tapHit); return o.call(this, d, ...a) }; window.__conn = o });
  await ev(() => window.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true}))); await sleep(300);
  const g0 = await ev(async () => { const E = window.__edge, C = E[0][0].context, conn = window.__conn, into = d => E.filter(e => e[1] === d).map(e => e[0]), from = s => E.filter(e => e[0] === s).map(e => e[1]);
    const lim = E.map(e => e[0]).find(n => n instanceof DynamicsCompressorNode && into(n).some(p => into(p).length)), sfx = into(lim)[0], world = into(sfx).find(n => into(n).length) || into(sfx)[0], trim = from(lim)[0], ear = from(trim)[0], music = into(ear).find(n => n !== trim && into(n).length && !(into(n)[0] instanceof DynamicsCompressorNode)), hit = into(ear).find(n => n !== trim && n !== music), master = from(ear)[0], soft = E.find(e => e[1] === C.destination)[0];
    window.__world = hit ? null : world; const tap = window.__tapHit = C.createGain();
    await C.audioWorklet.addModule('./__rec.js'); const M = C.createChannelMerger(8), w = new AudioWorkletNode(C, 'rec', {numberOfInputs: 1, numberOfOutputs: 1, outputChannelCount: [1], channelCount: 8, channelCountMode: 'explicit', channelInterpretation: 'discrete', processorOptions: {n: 8}});
    const mono = n => { const g = C.createGain(); g.channelCount = 1; g.channelCountMode = 'explicit'; conn.call(n, g); return g }, sp = C.createChannelSplitter(2); conn.call(master, sp);
    [[mono(music), 0], [mono(trim), 1], [mono(sfx), 2], [mono(hit || tap), 3], [mono(soft), 4]].forEach(([n, c]) => conn.call(n, M, 0, c)); conn.call(sp, M, 0, 5); conn.call(sp, M, 1, 6); conn.call(M, w); const z = C.createGain(); z.gain.value = 0; conn.call(w, z); conn.call(z, C.destination);
    window.__rec = []; window.__on = false; w.port.onmessage = m => { if (window.__on) window.__rec.push(m.data) };
    return {sr: C.sampleRate, state: C.state, hitBus: !!hit, sfx: +sfx.gain.value.toFixed(3), music: +music.gain.value.toFixed(3), master: +master.gain.value.toFixed(3), hit: hit ? +hit.gain.value.toFixed(3) : null} }); log('  소리 틀', JSON.stringify(g0));
  await ev(() => window.__game.rich(.3)); await ev(b => window.__game.goto('field:' + b), BAT); await sleep(1500);
  await ev(() => { const g = window.__game, F = g.app.field.F, o = F.sfx; F.sfx = (n, q = {}) => { const h = /^(hit_cut|hit_kick)/.test(n); window.__nm = h ? n : null; if (h) window.__hits.push([+F.audioT?.() || +window.__edge[0][0].context.currentTime.toFixed(3), n, +(q.vol ?? 1).toFixed(2), +(q.delay || 0)]); else (window.__other ||= {})[n] = (window.__other[n] || 0) + 1; try { return o(n, q) } finally { window.__nm = null } }; g.app.setAuto(true) });
  // 여는 장면은 빨리 넘기고, 적과 맞붙은 뒤부터 실제 빠르기로 돌리며 받아 적는다
  for (let i = 0; i < 40; i++) { const n = await ev(() => { for (let k = 0; k < 6; k++) window.__game.step(80, false); return window.__hits.length }); if (n > 3) break; await sleep(30) }
  if (process.env.ULT) await ev(() => { const f = window.__game.app.field, H = f.F.hero; H.ult.v = H.ult.max; H.ult.ready = true; f.ult() });      // ULT=1: 필살기를 쓰는 동안을 받아 적는다
  const r = await ev(async SEC => { const g = window.__game, C = window.__edge[0][0].context; window.__hits.length = 0; window.__other = {}; window.__on = true; const t0 = performance.now(), a0 = C.currentTime; let last = t0, slow = 0, n = 0;
    await new Promise(res => { const f = () => { const t = performance.now(), d = Math.min(80, t - last); if (t - last > 80) slow++; last = t; n++; g.step(d, false); if (!g.app.field.state.auto) g.app.setAuto(true); if (/clear|outro|dead/.test(g.app.field.state.phase) || t - t0 > SEC * 1000) return res(); setTimeout(f, Math.max(4, 30 - (performance.now() - t))) }; f() });
    window.__on = false; return {ms: Math.round(performance.now() - t0), a0, a1: C.currentTime, n, slow, sim: +g.app.field.state.t.toFixed(1), phase: g.app.field.state.phase, hits: window.__hits, other: window.__other, rec: window.__rec.length, t: window.__rec[0]?.t} }, SEC);
  log(`  ${HERO} ${BAT}: ${(r.ms / 1000).toFixed(1)}초 받음(걸음 ${r.n}번, 늦은 걸음 ${r.slow}번, 싸움 시계 ${r.sim}초, ${r.phase}), 타격 소리 ${r.hits.length}번`, JSON.stringify(Object.entries(r.hits.reduce((a, h) => (a[h[1]] = (a[h[1]] || 0) + 1, a), {}))));
  log('  다른 소리', JSON.stringify(Object.entries(r.other).sort((a, b) => b[1] - a[1]).slice(0, 14)));
  const fd = fs.openSync(OUT + '.i16', 'w'); for (let i = 0; i < r.rec; i += 40) { const s = await ev(([i]) => { const L = window.__rec.slice(i, i + 40), N = L.reduce((a, b) => a + b.b.length, 0), o = new Int16Array(N); let k = 0; for (const q of L) { o.set(q.b, k); k += q.b.length } const u = new Uint8Array(o.buffer); let t = ''; for (let j = 0; j < u.length; j += 32768) t += String.fromCharCode.apply(null, u.subarray(j, j + 32768)); return btoa(t) }, [i]); fs.writeSync(fd, Buffer.from(s, 'base64')) } fs.closeSync(fd);
  const gaps = await ev(() => { let n = 0; const R = window.__rec; for (let i = 1; i < R.length; i++) if (Math.abs(R[i].t - R[i - 1].t - 4096 / R[0].constructor.name.length) < 0) n++; return n });
  fs.writeFileSync(OUT + '.json', JSON.stringify({sr: g0.sr, ch: 8, scale: 16384, names: ['music', 'fx', 'fxpre', 'hit', 'out', 'mL', 'mR'], bus: g0, t0: r.t, hits: r.hits, other: r.other, sim: r.sim, hero: HERO, battle: BAT})); log('  적음', OUT, (fs.statSync(OUT + '.i16').size / 1048576).toFixed(1) + 'MB'); void gaps;
};
