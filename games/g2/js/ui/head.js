// 위쪽 웨빙 띠: 뒤로, 화면 이름, 보급품
import {h, press, comma} from './dom.js';
import {icon} from './icons.js';
import {profile, onProfile} from '../data/profile.js';
export function head(ctx, title, {purse=true, right=null, back=()=>ctx.back()}={}){
  const n=h('b.num',comma(profile.supplies)); let v=profile.supplies; const off=!purse?()=>{}:onProfile(p=>{ if(!n.isConnected&&v!==p.supplies){ n.textContent=comma(p.supplies); v=p.supplies; return } if(p.supplies!==v){ const a=v, b=p.supplies, t0=performance.now(); v=b; (function f(t){ const k=Math.min(1,(t-t0)/500); n.textContent=comma(a+(b-a)*k); if(k<1&&n.isConnected) requestAnimationFrame(f) })(t0) } });
  const el=h('header.top',press(h('button.iconbtn',{type:'button','aria-label':'뒤로',html:icon('back')}),()=>back(),{sfx:null}),h('h2',title),right,purse&&h('div.purse',{'aria-label':'보급품',html:icon('supply')},n)); el._off=off; return el;
}
