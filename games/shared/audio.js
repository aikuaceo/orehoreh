// 소리. 파일 목록은 shared/audio.json 에 있다(tools/audio/pack.py 가 만든다).
// 목록에 없거나 불러오지 못한 소리는 조용히 넘어간다(게임이 멈추지 않는다).
// 첫 터치에서 audio.init() 을 부른다. 그 전의 요청은 기억했다가 재생한다(음악·배경음만).
//   audio.sfx('rifle',{vol:.8, rate:1, pan:-.3, dist:0, delay:0})   dist: 0 가까움 ~ 1 아주 멂(작고 둔하고 늦게. 총과 폭발은 먼 소리로 바뀐다)
//   audio.music('battle_full',{fade:1.5}); audio.stopMusic(2); audio.ambient('rain',{vol:.5}); audio.ambient(null)
//   audio.duck(.35,1.2) : 음악을 잠깐 낮춤 / audio.set({master,music,sfx}) : 0~1 / audio.loop('tank_engine') -> {vol(v), rate(r), pan(p), stop(fade)}
//   목록에 hit 가 적힌 소리(주인공이 맞힌 소리)는 누르개를 거치지 않는 제 길로 나간다: 총성·폭발에 눌려 작아지지 않는다. hit 는 그 길에서 키우는 배수. 그런 소리가 나는 동안 음악이 3dB 물러선다. 크기는 audio.set({hit:1})
//   audio.muffle(.75,.5,1.2) : 귀가 먹먹해짐(가까운 폭발, 숨 참기). 세기 0~1, 이어지는 초(Infinity 면 muffle(0) 할 때까지), 돌아오는 초
//   audio.pause(true) / audio.pause(false) : 놀이를 멈출 때. 엔진·싸움 소리·배경음은 멎고 음악은 작아진다. 화면 소리(ui)는 그대로. 대화 때문이면 pause(true,{music:1})
//   audio.preload(['rifle','mg','explosion_big']) : 싸움 전에 미리 풀어 둔다(첫 발이 늦지 않게) / audio.preloadMusic(['boss'])
// 효과음 여러 개가 한 파일(묶음)에 들어 있다. 처음 쓸 때 풀어서 조각으로 나눠 둔다.
import {load,store} from './save.js';
const BASE=new URL('./', import.meta.url);
const vol=Object.assign({master:.9,music:.7,sfx:.9}, load('volume',{}));
const LATE=.4;                       // 불러오느라 이보다 늦어진 효과음은 내지 않는다(총성이 뒤늦게 나면 이상하다)
const VOICES=40;                     // 한꺼번에 내는 효과음 수
const small=!!globalThis.matchMedia?.('(pointer: coarse)')?.matches, SONGS=small?2:3, ROOM=small?420:900;   // 풀어 둔 채 두는 곡 수와 효과음 초(1초에 0.2MB). 휴대전화에서는 적게
let ctx=null, bus={}, man=null, manP=null, playing=0, held=false;
const bytes=new Map(), clips=new Map(), packs=new Map(), live=new Map(), last=new Map(), streams=new Map(), prev=new Map(), loops=new Set();
const cur={music:null,ambient:null}, want={music:null,ambient:null};
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));

const manifest=()=>manP ||= fetch(new URL('audio.json',BASE)).then(r=>r.ok?r.json():null).catch(()=>null).then(j=>{ if(!j) setTimeout(()=>manP=null,5000); return man=j||man||{sfx:{},music:{},ambient:{}} });      // 못 받았으면 5초 뒤에 다시 받는다
const get=file=>{ if(!bytes.has(file)) bytes.set(file, fetch(new URL(file,BASE)).then(r=>r.ok?r.arrayBuffer():null).catch(()=>null)); return bytes.get(file) };
async function decode(file){ const b=await get(file); bytes.delete(file); if(!b) return null; try{ return await ctx.decodeAudioData(b) }catch{ return null } }
// 브라우저에 따라 mp3 앞에 25ms 의 빈 자리가 남는다. 전체 길이를 견주어 알아낸다.
const lead=(buf,d)=>d.len&&buf.duration-d.len>.0125?.0251:0;

function cut(buf,at,dur){
  const sr=buf.sampleRate, n=Math.max(1,Math.min(Math.round(dur*sr),buf.length-Math.round(at*sr))), out=ctx.createBuffer(buf.numberOfChannels,n,sr);
  for(let c=0;c<buf.numberOfChannels;c++) out.copyToChannel(buf.getChannelData(c).subarray(Math.round(at*sr),Math.round(at*sr)+n),c);
  return out;
}
// 묶음 파일 하나를 풀어 그 안의 모든 이름을 조각으로 나눈다. 쓴 묶음을 적어 두었다가 다음에 켤 때 미리 푼다
const used=new Set(load('sounds',[]));
function unpack(file){
  if(!used.has(file)){ used.add(file); store('sounds',[...used].slice(-12)) }
  if(!packs.has(file)) packs.set(file,(async()=>{
    const buf=await decode(file); if(!buf){ setTimeout(()=>packs.delete(file),5000); return }          // 통신이 끊겨 못 받았으면 5초 뒤부터 다시 받아 본다
    for(const [name,d] of Object.entries(man.sfx)) if(d.files[0]===file){
      const o=lead(buf,d); clips.set(name, d.cuts?d.cuts.map(([a,l])=>cut(buf,a+o,l)):[buf]);
    }
    when.set(file,performance.now()); tidy(file);
  })());
  return packs.get(file);
}
async function clipsOf(name){
  const d=man.sfx[name]; if(!d) return null; if(clips.has(name)) return clips.get(name);
  if(d.cuts||d.files.length===1) await unpack(d.files[0]);
  else clips.set(name,(await Promise.all(d.files.map(decode))).filter(Boolean));
  return clips.get(name)||null;
}
// 풀어 둔 효과음이 ROOM 초를 넘으면 오래 안 쓴 묶음부터 버린다(다시 쓰면 다시 푼다). 90초 안에 쓴 것은 넘치더라도 두어, 싸움 가운데 풀고 버리기를 되풀이하지 않는다
const when=new Map();
function tidy(keep){
  const len=new Map(); let sum=0; for(const [n,L] of clips){ const f=man.sfx[n]?.files[0]; if(!f) continue; const s=L.reduce((a,b)=>a+b.duration*b.numberOfChannels,0); len.set(f,(len.get(f)||0)+s); sum+=s }
  for(const f of [...len.keys()].sort((a,b)=>(when.get(a)||0)-(when.get(b)||0))){ if(sum<=ROOM||performance.now()-(when.get(f)||0)<9e4) return; if(f===keep) continue; for(const [n,d] of Object.entries(man.sfx)) if(d.files[0]===f) clips.delete(n); packs.delete(f); sum-=len.get(f) }
}
function pick(name,list){ let i=Math.floor(Math.random()*list.length); if(list.length>1&&i===prev.get(name)) i=(i+1)%list.length; prev.set(name,i); return list[i] }  // 같은 조각을 잇달아 내지 않는다

function apply(){ if(!ctx) return; const t=ctx.currentTime; for(const k of ['master','music','sfx']) bus[k].gain.setTargetAtTime(vol[k],t,.03); bus.ui.gain.setTargetAtTime(vol.sfx,t,.03); bus.hit.gain.setTargetAtTime(vol.sfx*(vol.hit??1),t,.03) }
// 주인공이 맞히는 동안 음악을 3dB 물러서게 한다. 맞을 때마다 값을 새로 걸지 않고 물러설 때와 돌아올 때 한 번씩만 건다(기록이 쌓이지 않는다). 큰 소리의 duck 과는 다른 자리라 서로 지우지 않는다
let hitAt=0, dipped=false, waiting=0;
function dip(){ hitAt=performance.now(); if(dipped) return; dipped=true; bus.dip.gain.setTargetAtTime(.71,ctx.currentTime,.02); const back=()=>{ const w=hitAt+450-performance.now(); if(w>0){ setTimeout(back,w+20); return } dipped=false; bus.dip.gain.setTargetAtTime(1,ctx.currentTime,.3) }; setTimeout(back,470) }
function hold(on,m=1,w=0){ held=on; if(!ctx) return; const t=ctx.currentTime; bus.world.gain.setTargetAtTime(on?w:1,t,.05); bus.hold.gain.setTargetAtTime(on?m:1,t,.12) }

// 음악과 배경음: 한 번 풀어서 loopStart~loopEnd 를 빈틈없이 되풀이한다
function stream(kind,name){ const key=kind+'/'+name; if(!streams.has(key)){ streams.set(key,(async()=>{ await manifest(); const d=man[kind][name]; return d?{d,buf:await decode(d.file)}:null })().then(r=>{ if(!r?.buf) setTimeout(()=>streams.delete(key),5000); return r }));
    for(const k of [...streams.keys()]) if(streams.size>SONGS&&k!==key&&!Object.entries(cur).some(([a,c])=>c&&a+'/'+c.real===k)) streams.delete(k) } return streams.get(key) }   // 푼 곡은 하나에 30~40MB 라 지금 것과 다음 것만 둔다
// 한 이름에 곡이 둘이면(목록의 alt) 싸움마다 번갈아 낸다. 2분 30초 안에 다시 부르면 같은 곡(보스가 왔다 간 뒤에 곡이 바뀌지 않게)
const turns=new Map();
function realOf(name){ const a=man.music[name]?.alt; if(!a) return name; const L=[name,...a], q=turns.get(name), now=performance.now(); if(q&&now-q.t<150e3) return q.r; const i=(load('turn_'+name,-1)+1)%L.length; store('turn_'+name,i); turns.set(name,{r:L[i],t:now}); return L[i] }
// 소리 길이 막혀 있으면(ctx 가 running 이 아니면) 시간이 흐르지 않아 stop(나중)이 영영 오지 않고, 곡마다 푼 소리 30~40MB 를 붙들고 있다. 그때는 바로 끊고 놓아 준다
const letGo=(s,...L)=>{ try{ s.stop() }catch{} try{ s.disconnect(); s.buffer=null }catch{} for(const n of L) try{ n?.disconnect() }catch{} };
function fadeOut(c,f){ if(!c) return; if(ctx.state!=='running'){ letGo(c.s,c.g); return } const t=ctx.currentTime, g=c.g.gain; g.cancelScheduledValues(t); g.setValueAtTime(g.value,t); g.linearRampToValueAtTime(0,t+f); try{ c.s.stop(t+f+.05) }catch{} }
async function play(kind,name,{fade=1.2,vol:v=1,exact=false}={}){                                                                // exact: 번갈아 내지 않고 그 곡 그대로
  want[kind]=name?{name,fade,vol:v}:null; if(held&&cur[kind]?.name!==name) hold(false);                                               // 멈춘 채 다른 화면으로 가면(새 음악) 소리를 되살린다
  if(!ctx){ if(name) manifest().then(()=>{ const d=man[kind]?.[name]; if(d&&want[kind]?.name===name) get(d.file) }); return }   // 첫 터치 전: 파일만 미리 받아 둔다
  const c=cur[kind];
  if(c&&c.name===name){ const t=ctx.currentTime, g=c.g.gain; g.cancelScheduledValues(t); g.setValueAtTime(g.value,t); g.linearRampToValueAtTime(v*c.base,t+fade); return }
  if(!name){ cur[kind]=null; fadeOut(c,fade); return }
  await manifest(); if(want[kind]?.name!==name) return; const real=kind==='music'&&!exact?realOf(name):name;
  const r=await stream(kind,real); if(want[kind]?.name!==name||cur[kind]?.name===name) return;
  const old=cur[kind]; cur[kind]=null; fadeOut(old,fade); if(!r||!r.buf) return;
  if(r.d.warm) audio.preload([...r.d.warm,'whistle','cheer','sting_win']);                                                                                          // 싸움 곡이 나오면 총성·폭발을 미리 풀어 둔다(첫 발이 늦지 않게)
  const {d,buf}=r, s=ctx.createBufferSource(), g=ctx.createGain(), t=ctx.currentTime, o=lead(buf,d), base=d.vol??1; s.buffer=buf;
  if(d.loop!==false){ s.loop=true; if(d.loopEnd){ s.loopStart=d.loopStart+o; s.loopEnd=Math.min(buf.duration,d.loopEnd+o) } }
  g.gain.setValueAtTime(0,t); g.gain.linearRampToValueAtTime(v*base,t+(old||kind==='ambient'?fade:Math.min(fade,.25)));
  s.connect(g); g.connect(kind==='music'?bus.dip:bus.amb); s.start(t,o); cur[kind]={name,real,s,g,base};
  s.onended=()=>{ if(cur[kind]?.s===s){ cur[kind]=null; if(d.then) play(kind,d.then,{fade:.8,vol:v}) } };                       // 한 번만 나오는 곡(victory)은 끝나면 다음 곡으로
}

export const audio={
  get on(){ return !!ctx }, volume:vol, get now(){ return cur.music?.name||null }, get track(){ return cur.music?.real||null }, get context(){ return ctx }, get bus(){ return bus },
  init(){
    if(ctx){ if(ctx.state!=='running') ctx.resume?.().catch?.(()=>{}); return }
    const C=window.AudioContext||window.webkitAudioContext; if(!C) return; ctx=new C({latencyHint:'interactive'});
    // 효과음이 몰려도 찢어지지 않게 누르고(압축), 압축기가 스스로 올린 만큼(1.381배) 되돌린다
    const lim=ctx.createDynamicsCompressor(), trim=ctx.createGain(); lim.threshold.value=-8; lim.knee.value=6; lim.ratio.value=6; lim.attack.value=.003; lim.release.value=.12; trim.gain.value=1/1.381;
    // 음악과 효과음을 더한 값이 1 을 넘으면 둥글게 눌러 준다(0.8 까지는 그대로)
    const half=ctx.createGain(), soft=ctx.createWaveShaper(), curve=new Float32Array(2049); for(let i=0;i<2049;i++){ const x=(i/1024-1)*2, m=Math.abs(x); curve[i]=Math.sign(x)*(m<=.8?m:.8+.19*Math.tanh((m-.8)/.19)) } half.gain.value=.5; soft.curve=curve;
    for(const k of ['master','music','duck','dip','hold','sfx','world','hit','ui','amb']) bus[k]=ctx.createGain(); bus.ear=ctx.createBiquadFilter(); bus.ear.type='lowpass'; bus.ear.frequency.value=ctx.sampleRate/2;
    bus.master.gain.value=vol.master; bus.music.gain.value=vol.music; bus.sfx.gain.value=bus.ui.gain.value=vol.sfx; bus.hit.gain.value=vol.sfx*(vol.hit??1);
    bus.dip.connect(bus.duck); bus.duck.connect(bus.hold); bus.hold.connect(bus.music); bus.hit.connect(bus.ear); bus.music.connect(bus.ear); bus.amb.connect(bus.world); bus.world.connect(bus.sfx); bus.ui.connect(bus.master); bus.sfx.connect(lim); lim.connect(trim); trim.connect(bus.ear); bus.ear.connect(bus.master); bus.master.connect(half); half.connect(soft); soft.connect(ctx.destination); bus.out=soft; ctx.resume?.();
    manifest().then(async()=>{ await this.preload(['ui_tap']); for(const f of load('sounds',[])) if(Object.values(man.sfx).some(d=>d.files[0]===f)) await unpack(f) }); for(const k of ['music','ambient']) if(want[k]){ const w=want[k]; play(k,w.name,w) }
    document.addEventListener('visibilitychange',()=>{ if(document.hidden) ctx.suspend(); else ctx.resume() });
  },
  set(v){ Object.assign(vol,v); store('volume',vol); apply() },
  music(n,o){ return play('music',n||null,o) }, stopMusic(f=1.5){ play('music',null,{fade:f}) }, ambient(n,o){ return play('ambient',n||null,o) },
  duck(to=.35,t=1){ if(!ctx) return; const g=bus.duck.gain, n=ctx.currentTime; g.cancelScheduledValues(n); g.setValueAtTime(g.value,n); g.linearRampToValueAtTime(to,n+.08); g.setValueAtTime(to,n+.08+t*.35); g.linearRampToValueAtTime(1,n+.08+t) },
  muffle(k=.75,hold=.5,back=1.2){ if(!ctx) return; const f=bus.ear.frequency, t=ctx.currentTime, top=ctx.sampleRate/2; f.cancelScheduledValues(t); f.setValueAtTime(Math.min(f.value,top*.9),t); f.exponentialRampToValueAtTime(Math.max(200,20000*Math.pow(.02,clamp(k,0,1))),t+.06); if(hold===Infinity) return; f.setValueAtTime(Math.max(200,20000*Math.pow(.02,clamp(k,0,1))),t+.06+hold); f.exponentialRampToValueAtTime(top,t+.06+hold+back) },
  pause(on=true,{music:m=.5,world:w=0}={}){ hold(!!on,m,w); for(const h of loops) h.hush(on) },
  /** 그 이름의 효과음이 소리 목록에 있는가. 목록을 아직 읽지 못했으면 null */
  has(name){ return man?!!man.sfx[name]:null },
  async preload(names){ if(!ctx) return; await manifest(); for(const n of names){ await clipsOf(n); const f=man.sfx[n]?.far; if(f) await clipsOf(f) } },
  async preloadMusic(names){ if(!ctx) return; await manifest(); for(const n of names) if(man.music[n]) await stream('music',realOf(n)) },
  async sfx(name,{vol:v=1,rate=1,pan=0,dist=0,delay=0}={}){
    if(!ctx||!vol.sfx||!vol.master) return; const t0=performance.now();                                                          // 꺼 둔 소리는 만들지도 않는다: 들리지 않는 소리가 음악을 끌어내리지 않게
    if(ctx.state!=='running'){ if(document.hidden||waiting>7) return; waiting++; await ctx.resume().catch(()=>{}); waiting-- }   // 스스로 새로 연 뒤 아직 누르지 않아 소리 길이 막혀 있으면 기다리는 부름이 끝없이 쌓인다: 여덟까지만
    if(!man) await manifest(); let d=man.sfx[name]; if(!d||d.hit&&!(vol.hit??1)) return;
    if(d.far&&dist>.55&&man.sfx[d.far]){ name=d.far; d=man.sfx[name]; dist=(dist-.55)*1.1 }                                        // 먼 총성·포성은 따로 만든 소리로
    const t=ctx.currentTime; if((live.get(name)||0)>=(d.max||8)||playing>=VOICES||t-(last.get(name)??-9)<(d.gap??.025)) return; last.set(name,t);
    const list=clips.get(name)||await clipsOf(name); if(!list||!list.length||performance.now()-t0>LATE*1000+(name.startsWith('ui_')?300:0)) return;
    when.set(d.files[0],t0);
    const s=ctx.createBufferSource(), g=ctx.createGain(), far=clamp(dist,0,1); s.buffer=pick(name,list); s.playbackRate.value=rate*(1+(Math.random()-.5)*(d.jitter??.06)); g.gain.value=v*(d.vol??1)*(d.hit||1)*(1-.82*far); let node=s;
    if(far>.08){ const f=ctx.createBiquadFilter(); f.type='lowpass'; f.frequency.value=9000*Math.pow(.07,far)+250; node.connect(f); node=f } node.connect(g); node=g;
    if(pan&&ctx.createStereoPanner){ const p=ctx.createStereoPanner(); p.pan.value=clamp(pan,-1,1); node.connect(p); node=p } node.connect(d.ui?bus.ui:d.hit?bus.hit:bus.world); if(d.hit) dip();
    live.set(name,(live.get(name)||0)+1); playing++; s.onended=()=>{ playing--; live.set(name,Math.max(0,(live.get(name)||1)-1)) };
    if(d.duck) this.duck(d.duck[0],d.duck[1]); s.start(ctx.currentTime+delay+far*.35);
  },
  loop(name,{vol:v=0}={}){                                                                                                        // 엔진·기차처럼 이어지는 소리
    const h={g:null,s:null,stopped:false,_v:v,_r:1,base:1,
      vol(x){ this._v=x; if(this.g) this.g.gain.setTargetAtTime(x*this.base,ctx.currentTime,.08) },
      rate(x){ this._r=x; if(this.s) this.s.playbackRate.setTargetAtTime(x,ctx.currentTime,.1) },
      pan(x){ if(this.p) this.p.pan.setTargetAtTime(clamp(x,-1,1),ctx.currentTime,.1) },
      hush(on){ if(this.q) this.q.gain.setTargetAtTime(on?0:1,ctx.currentTime,.05) },
      stop(f=.4){ this.stopped=true; loops.delete(this); if(this.g&&ctx.state!=='running') letGo(this.s,this.g,this.q,this.p); else if(this.g){ this.g.gain.setTargetAtTime(0,ctx.currentTime,f/3); try{ this.s.stop(ctx.currentTime+f+.1) }catch{} } } };
    (async()=>{ if(!ctx) return; await manifest(); let d=man.sfx[name], buf; if(d) buf=(await clipsOf(name))?.[0]; else if(man.ambient[name]){ d=man.ambient[name]; buf=(await stream('ambient',name))?.buf } if(!buf||h.stopped) return;
      h.base=d.vol??1; h.s=ctx.createBufferSource(); h.s.buffer=buf; h.s.loop=true; const o=lead(buf,d); if(d.loopEnd){ h.s.loopStart=d.loopStart+o; h.s.loopEnd=Math.min(buf.duration,d.loopEnd+o) } h.s.playbackRate.value=h._r;
      h.g=ctx.createGain(); h.g.gain.value=0; h.g.gain.setTargetAtTime(h._v*h.base,ctx.currentTime,.05); h.q=ctx.createGain(); h.s.connect(h.g); h.g.connect(h.q); let node=h.q; if(ctx.createStereoPanner){ h.p=ctx.createStereoPanner(); node.connect(h.p); node=h.p } node.connect(bus.world); loops.add(h); h.s.start(0,(d.loopStart||0)+o+Math.random()*Math.max(0,(d.loopEnd||0)-(d.loopStart||0))*.9) })();
    return h;
  },
};
