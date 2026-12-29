// 무기 제원. v0 = 총구 속도(m/s), bc = G1 탄도 계수, mass = 탄 무게(kg). 값은 미 육군 교범과 공개 제원을 따랐다.
// scopeFov = 렌즈 원(화면 너비의 1.12배) 안에 보이는 실제 각도(도). 휴대폰에서 사람이 알맞은 크기로 보이도록 정했다.
export const AMMO={
  m2ball:{id:'m2ball',name:'.30-06 M2 보통탄',v0:853,bc:.402,mass:.00972,cal:7.62,tracer:false},
  m25tr:{id:'m25tr',name:'.30-06 예광탄',v0:838,bc:.38,mass:.0094,cal:7.62,tracer:true},
  m33:{id:'m33',name:'.50 M2 보통탄',v0:890,bc:.65,mass:.0459,cal:12.7,ap:true},
  m17tr:{id:'m17tr',name:'.50 예광탄',v0:880,bc:.6,mass:.0415,cal:12.7,tracer:true},
  m28rocket:{id:'m28rocket',name:'3.5인치 로켓탄',v0:104,bc:2.2,mass:4.1,cal:89,heat:280,he:.9,tracer:true},
  m310heat:{id:'m310heat',name:'75mm 대전차 고폭탄',v0:305,bc:1.6,mass:6.0,cal:75,heat:100,he:.8,tracer:true},
  t38he:{id:'t38he',name:'75mm 고폭탄',v0:302,bc:1.7,mass:6.5,cal:75,he:1.1,tracer:true},
  navalhe:{id:'navalhe',name:'3인치 함포 고폭탄',v0:823,bc:1.05,mass:5.9,cal:76.2,he:1.25,tracer:true},
};
// kind: bolt 볼트식, semi 반자동, auto 자동, tube 발사관, naval 함포, glass 쌍안경
export const WEAPON={
  m1903a4:{id:'m1903a4',name:'M1903A4 저격소총',ammo:'m2ball',kind:'bolt',mag:5,cycle:1.15,reload:2.5,scopeFov:4.6,mag_label:'2.5배',reticle:'duplex',zero:200,kick:1,moa:.9,view:'m1903a4',sfx:'sniper_bolt'},
  m1c:{id:'m1c',name:'M1C 저격소총',ammo:'m2ball',kind:'semi',mag:8,cycle:.34,reload:1.9,scopeFov:4.6,mag_label:'2.5배',reticle:'post',zero:200,kick:.82,moa:1.3,view:'m1c',sfx:'sniper',ping:true},
  unertl:{id:'unertl',name:'M1903A1 (8배 조준경)',ammo:'m2ball',kind:'bolt',mag:5,cycle:1.25,reload:2.7,scopeFov:2.4,mag_label:'8배',reticle:'cross',zero:300,kick:1.05,moa:.6,view:'unertl',sfx:'sniper_bolt'},
  iron:{id:'iron',name:'M1 소총',ammo:'m2ball',kind:'semi',mag:8,cycle:.3,reload:1.8,scopeFov:14,mag_label:'가늠자',reticle:'iron',zero:200,kick:.8,moa:1.8,view:'m1',sfx:'sniper',ping:true},
  m2sniper:{id:'m2sniper',name:'M2 중기관총 단발 저격',ammo:'m33',kind:'semi',mag:10,cycle:1.1,reload:3,scopeFov:3.4,mag_label:'8배',reticle:'cross',zero:400,kick:1.3,moa:1.1,view:'m2sniper',sfx:'mg50'},
  m1919:{id:'m1919',name:'M1919A4 기관총',ammo:'m2ball',tracerEvery:4,kind:'auto',mag:250,rpm:500,reload:4,zero:200,kick:.32,moa:6,view:'m1919',sfx:'mg',mounted:true,heat:.014,cool:.16,fovAim:30},
  m2hb:{id:'m2hb',name:'M2 중기관총',ammo:'m33',tracerEvery:3,kind:'auto',mag:105,rpm:520,reload:4.5,zero:300,kick:.5,moa:5,view:'m2hb',sfx:'mg50',mounted:true,heat:.02,cool:.15,fovAim:28},
  m16quad:{id:'m16quad',name:'M16 4연장 대공 기관총',ammo:'m33',tracerEvery:2,kind:'auto',mag:400,rpm:1500,reload:5,zero:300,kick:.42,moa:11,view:'m16quad',sfx:'mg50',mounted:true,heat:.0075,cool:.2,fovAim:34},
  navalgun:{id:'navalgun',name:'3인치 함포',ammo:'navalhe',kind:'naval',mag:1,cycle:2.2,reload:2.2,zero:0,kick:1.6,moa:1.5,view:'navalgun',sfx:'tank_gun',mounted:true,scopeFov:5,reticle:'naval',mag_label:'포 조준경'},
  bazooka:{id:'bazooka',name:'3.5인치 로켓포',ammo:'m28rocket',kind:'tube',mag:1,cycle:3.1,reload:3.1,zero:100,kick:.5,moa:5,view:'bazooka',sfx:'rocket',scopeFov:13,reticle:'at',mag_label:'가늠자'},
  rr75:{id:'rr75',name:'75mm 무반동총',ammo:'m310heat',kind:'tube',mag:1,cycle:3.4,reload:3.4,zero:200,kick:.7,moa:2.2,view:'rr75',sfx:'tank_gun',mounted:true,scopeFov:7,reticle:'at',mag_label:'3배'},
  binocular:{id:'binocular',name:'쌍안경',ammo:null,kind:'glass',mag:0,view:'binocular',scopeFov:7.2,reticle:'mil',mag_label:'6배'},
};
// 정비·훈련(0~5단계)이 손에 느껴지는 값으로 바뀌는 곳
export function tune(w,parts={}){ const p=k=>Math.max(0,Math.min(5,parts[k]||0)); const o={...w}; o.moa=w.moa*(1-.1*p('zero')); o.kick=w.kick*(1-.07*p('recoil')); o.settle=1+.12*p('recoil'); o.cycle=w.cycle*(1-.07*p('load')); o.reload=w.reload*(1-.08*p('load')); o.breath=3+.5*p('breath'); o.sway=1-.1*p('breath'); o.ballistics=p('ballistics'); return o }
