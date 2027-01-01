import {load,store} from './save.js';
const BASE=new URL('./', import.meta.url);
const vol=Object.assign({master:.9,music:.7,sfx:.9}, load('volume',{}));
const LATE=.4;
const VOICES=40;
const small=!!globalThis.matchMedia?.('(pointer: coarse)')?.matches, SONGS=small?2:3, ROOM=small?420:900;
let ctx=null, bus={}, man=null, manP=null, playing=0, held=false;
const bytes=new Map(), clips=new Map(), packs=new Map(), live=new Map(), last=new Map(), streams=new Map(), prev=new Map(), loops=new Set();
const cur={music:null,ambient:null}, want={music:null,ambient:null};
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const manifest=()=>manP ||= fetch(new URL('audio.json',BASE)).then(r=>r.ok?r.json():null).catch(()=>null).then(j=>{ if(!j) setTimeout(()=>manP=null,5000); return man=j||man||{sfx:{},music:{},ambient:{}} });
const get=file=>{ if(!bytes.has(file)) bytes.set(file, fetch(new URL(file,BASE)).then(r=>r.ok?r.arrayBuffer():null).catch(()=>null)); return bytes.get(file) };
async function decode(file){ const b=await get(file); bytes.delete(file); if(!b) return null; try{ return await ctx.decodeAudioData(b) }catch{ return null } }
const lead=(buf,d)=>d.len&&buf.duration-d.len>.0125?.0251:0;
function cut(buf,at,dur){
const sr=buf.sampleRate, n=Math.max(1,Math.min(Math.round(dur*sr),buf.length-Math.round(at*sr))), out=ctx.createBuffer(buf.numberOfChannels,n,sr);
for(let c=0;c<buf.numberOfChannels;c++) out.copyToChannel(buf.getChannelData(c).subarray(Math.round(at*sr),Math.round(at*sr)+n),c);
return out;
}
const used=new Set(load('sounds',[]));
function unpack(file){
if(!used.has(file)){ used.add(file); store('sounds',[...used].slice(-12)) }
if(!packs.has(file)) packs.set(file,(async()=>{
const buf=await decode(file); if(!buf){ setTimeout(()=>packs.delete(file),5000); return }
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
const when=new Map();
function tidy(keep){
const len=new Map(); let sum=0; for(const [n,L] of clips){ const f=man.sfx[n]?.files[0]; if(!f) continue; const s=L.reduce((a,b)=>a+b.duration*b.numberOfChannels,0); len.set(f,(len.get(f)||0)+s); sum+=s }
for(const f of [...len.keys()].sort((a,b)=>(when.get(a)||0)-(when.get(b)||0))){ if(sum<=ROOM||performance.now()-(when.get(f)||0)<9e4) return; if(f===keep) continue; for(const [n,d] of Object.entries(man.sfx)) if(d.files[0]===f) clips.delete(n); packs.delete(f); sum-=len.get(f) }
}
function pick(name,list){ let i=Math.floor(Math.random()*list.length); if(list.length>1&&i===prev.get(name)) i=(i+1)%list.length; prev.set(name,i); return list[i] }
function apply(){ if(!ctx) return; const t=ctx.currentTime; for(const k of ['master','music','sfx']) bus[k].gain.setTargetAtTime(vol[k],t,.03); bus.ui.gain.setTargetAtTime(vol.sfx,t,.03); bus.hit.gain.setTargetAtTime(vol.sfx*(vol.hit??1),t,.03) }
let hitAt=0, dipped=false, waiting=0;
function dip(){ hitAt=performance.now(); if(dipped) return; dipped=true; bus.dip.gain.setTargetAtTime(.71,ctx.currentTime,.02); const back=()=>{ const w=hitAt+450-performance.now(); if(w>0){ setTimeout(back,w+20); return } dipped=false; bus.dip.gain.setTargetAtTime(1,ctx.currentTime,.3) }; setTimeout(back,470) }
function hold(on,m=1,w=0){ held=on; if(!ctx) return; const t=ctx.currentTime; bus.world.gain.setTargetAtTime(on?w:1,t,.05); bus.hold.gain.setTargetAtTime(on?m:1,t,.12) }
function stream(kind,name){ const key=kind+'/'+name; if(!streams.has(key)){ streams.set(key,(async()=>{ await manifest(); const d=man[kind][name]; return d?{d,buf:await decode(d.file)}:null })().then(r=>{ if(!r?.buf) setTimeout(()=>streams.delete(key),5000); return r }));
for(const k of [...streams.keys()]) if(streams.size>SONGS&&k!==key&&!Object.entries(cur).some(([a,c])=>c&&a+'/'+c.real===k)) streams.delete(k) } return streams.get(key) }
const turns=new Map();
function realOf(name){ const a=man.music[name]?.alt; if(!a) return name; const L=[name,...a], q=turns.get(name), now=performance.now(); if(q&&now-q.t<150e3) return q.r; const i=(load('turn_'+name,-1)+1)%L.length; store('turn_'+name,i); turns.set(name,{r:L[i],t:now}); return L[i] }
const letGo=(s,...L)=>{ try{ s.stop() }catch{} try{ s.disconnect(); s.buffer=null }catch{} for(const n of L) try{ n?.disconnect() }catch{} };
function fadeOut(c,f){ if(!c) return; if(ctx.state!=='running'){ letGo(c.s,c.g); return } const t=ctx.currentTime, g=c.g.gain; g.cancelScheduledValues(t); g.setValueAtTime(g.value,t); g.linearRampToValueAtTime(0,t+f); try{ c.s.stop(t+f+.05) }catch{} }
async function play(kind,name,{fade=1.2,vol:v=1,exact=false}={}){
want[kind]=name?{name,fade,vol:v}:null; if(held&&cur[kind]?.name!==name) hold(false);
if(!ctx){ if(name) manifest().then(()=>{ const d=man[kind]?.[name]; if(d&&want[kind]?.name===name) get(d.file) }); return }
const c=cur[kind];
if(c&&c.name===name){ const t=ctx.currentTime, g=c.g.gain; g.cancelScheduledValues(t); g.setValueAtTime(g.value,t); g.linearRampToValueAtTime(v*c.base,t+fade); return }
if(!name){ cur[kind]=null; fadeOut(c,fade); return }
await manifest(); if(want[kind]?.name!==name) return; const real=kind==='music'&&!exact?realOf(name):name;
const r=await stream(kind,real); if(want[kind]?.name!==name||cur[kind]?.name===name) return;
const old=cur[kind]; cur[kind]=null; fadeOut(old,fade); if(!r||!r.buf) return;
if(r.d.warm) audio.preload([...r.d.warm,'whistle','cheer','sting_win']);
const {d,buf}=r, s=ctx.createBufferSource(), g=ctx.createGain(), t=ctx.currentTime, o=lead(buf,d), base=d.vol??1; s.buffer=buf;
if(d.loop!==false){ s.loop=true; if(d.loopEnd){ s.loopStart=d.loopStart+o; s.loopEnd=Math.min(buf.duration,d.loopEnd+o) } }
g.gain.setValueAtTime(0,t); g.gain.linearRampToValueAtTime(v*base,t+(old||kind==='ambient'?fade:Math.min(fade,.25)));
s.connect(g); g.connect(kind==='music'?bus.dip:bus.amb); s.start(t,o); cur[kind]={name,real,s,g,base};
s.onended=()=>{ if(cur[kind]?.s===s){ cur[kind]=null; if(d.then) play(kind,d.then,{fade:.8,vol:v}) } };
}
export const audio={
get on(){ return !!ctx }, volume:vol, get now(){ return cur.music?.name||null }, get track(){ return cur.music?.real||null }, get context(){ return ctx }, get bus(){ return bus },
init(){
if(ctx){ if(ctx.state!=='running') ctx.resume?.().catch?.(()=>{}); return }
const C=window.AudioContext||window.webkitAudioContext; if(!C) return; ctx=new C({latencyHint:'interactive'});
const lim=ctx.createDynamicsCompressor(), trim=ctx.createGain(); lim.threshold.value=-8; lim.knee.value=6; lim.ratio.value=6; lim.attack.value=.003; lim.release.value=.12; trim.gain.value=1/1.381;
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
has(name){ return man?!!man.sfx[name]:null },
async preload(names){ if(!ctx) return; await manifest(); for(const n of names){ await clipsOf(n); const f=man.sfx[n]?.far; if(f) await clipsOf(f) } },
async preloadMusic(names){ if(!ctx) return; await manifest(); for(const n of names) if(man.music[n]) await stream('music',realOf(n)) },
async sfx(name,{vol:v=1,rate=1,pan=0,dist=0,delay=0}={}){
if(!ctx||!vol.sfx||!vol.master) return; const t0=performance.now();
if(ctx.state!=='running'){ if(document.hidden||waiting>7) return; waiting++; await ctx.resume().catch(()=>{}); waiting-- }
if(!man) await manifest(); let d=man.sfx[name]; if(!d||d.hit&&!(vol.hit??1)) return;
if(d.far&&dist>.55&&man.sfx[d.far]){ name=d.far; d=man.sfx[name]; dist=(dist-.55)*1.1 }
const t=ctx.currentTime; if((live.get(name)||0)>=(d.max||8)||playing>=VOICES||t-(last.get(name)??-9)<(d.gap??.025)) return; last.set(name,t);
const list=clips.get(name)||await clipsOf(name); if(!list||!list.length||performance.now()-t0>LATE*1000+(name.startsWith('ui_')?300:0)) return;
when.set(d.files[0],t0);
const s=ctx.createBufferSource(), g=ctx.createGain(), far=clamp(dist,0,1); s.buffer=pick(name,list); s.playbackRate.value=rate*(1+(Math.random()-.5)*(d.jitter??.06)); g.gain.value=v*(d.vol??1)*(d.hit||1)*(1-.82*far); let node=s;
if(far>.08){ const f=ctx.createBiquadFilter(); f.type='lowpass'; f.frequency.value=9000*Math.pow(.07,far)+250; node.connect(f); node=f } node.connect(g); node=g;
if(pan&&ctx.createStereoPanner){ const p=ctx.createStereoPanner(); p.pan.value=clamp(pan,-1,1); node.connect(p); node=p } node.connect(d.ui?bus.ui:d.hit?bus.hit:bus.world); if(d.hit) dip();
live.set(name,(live.get(name)||0)+1); playing++; s.onended=()=>{ playing--; live.set(name,Math.max(0,(live.get(name)||1)-1)) };
if(d.duck) this.duck(d.duck[0],d.duck[1]); s.start(ctx.currentTime+delay+far*.35);
},
loop(name,{vol:v=0}={}){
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
