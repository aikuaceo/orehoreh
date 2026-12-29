// 적 병종 표. 병사는 병사로 그린다(괴물로 만들지 않는다). 쓰러지면 먹이 되어 흩어진다.
//  hp·dmg 는 레벨 1 기준(장 난이도가 곱해짐) · mass 1 이 보통 병사 · spd 달리기 m/s · role 행동 방식
//  role: melee 돌격해 찌름 · rifle 줄지어 겨누어 쏨 · smg 가까이 붙어 연사 · mg 자리 잡고 쓸어 쏨 · grenade 던짐 · officer 둘레를 강하게 · bugle 나팔로 총돌격 · shield 앞을 막음 · flag 깃발(버팀)
export const TYPES={
  nk_rifle:{name:'북한군 소총수',art:'nk_rifle',role:'melee',hp:100,dmg:9,mass:1,r:.42,spd:4.9,reach:2.1,wind:.52,rec:.75,cd:[1.2,2.6],score:1},
  nk_line:{name:'북한군 사격조',art:'nk_rifle',role:'rifle',hp:90,dmg:11,mass:1,r:.42,spd:4.3,range:[8.5,13],aim:1.15,cd:[2.4,4.2],clipAim:'aim',score:1.2},
  nk_smg:{name:'북한군 따발총수',art:'nk_smg',role:'smg',hp:110,dmg:5,mass:1,r:.42,spd:5,range:[4.5,7.5],aim:.7,burst:5,cd:[2,3.6],score:1.3},
  nk_mg:{name:'북한군 기관총 사수',art:'nk_mg',role:'mg',hp:190,dmg:5,mass:1.35,r:.46,spd:3.4,range:[10,15],aim:1.3,burst:14,cd:[3.2,4.6],score:3},
  nk_grenadier:{name:'북한군 수류탄병',art:'nk_grenadier',role:'grenade',hp:95,dmg:20,mass:1,r:.42,spd:4.5,range:[7,11],aim:.62,cd:[3,5],score:1.6},
  nk_officer:{name:'북한군 군관',art:'nk_officer',role:'officer',hp:520,dmg:14,mass:1.7,r:.46,spd:4.6,reach:2.3,wind:.55,rec:.7,cd:[1.6,2.6],aura:7,elite:true,scale:1.08,score:8},
  pva_rifle:{name:'중공군 보병',art:'pva_rifle',role:'melee',hp:92,dmg:9,mass:1.02,r:.44,spd:5.1,reach:2.2,wind:.5,rec:.7,cd:[1.1,2.4],score:1},
  pva_line:{name:'중공군 사격조',art:'pva_rifle',role:'rifle',hp:86,dmg:10,mass:1.02,r:.44,spd:4.3,range:[8,12],aim:1.2,cd:[2.6,4.4],score:1.2},
  pva_smg:{name:'중공군 기관단총수',art:'pva_smg',role:'smg',hp:105,dmg:5,mass:1.02,r:.44,spd:5.1,range:[4.5,7.5],aim:.7,burst:5,cd:[2,3.4],score:1.3},
  pva_grenadier:{name:'중공군 방망이 수류탄병',art:'pva_grenadier',role:'grenade',hp:92,dmg:19,mass:1.02,r:.44,spd:4.8,range:[6.5,10.5],aim:.6,cd:[2.6,4.4],score:1.6},
  pva_bugler:{name:'중공군 나팔수',art:'pva_bugler',role:'bugle',hp:150,dmg:7,mass:1.02,r:.44,spd:4.6,range:[12,17],cd:[9,13],score:5},
  pva_officer:{name:'중공군 지휘원',art:'pva_officer',role:'officer',hp:480,dmg:13,mass:1.6,r:.47,spd:4.8,reach:2.3,wind:.52,rec:.7,cd:[1.5,2.6],aura:7,elite:true,scale:1.08,score:8},
  pvas_rifle:{name:'중공군 보병(여름)',art:'pvas_rifle',role:'melee',hp:98,dmg:10,mass:1,r:.42,spd:5.1,reach:2.2,wind:.5,rec:.7,cd:[1.1,2.4],score:1},
  pvas_line:{name:'중공군 사격조(여름)',art:'pvas_rifle',role:'rifle',hp:90,dmg:11,mass:1,r:.42,spd:4.3,range:[8,12],aim:1.15,cd:[2.5,4.2],score:1.2},
  pvas_smg:{name:'중공군 기관단총수(여름)',art:'pvas_smg',alt:'pvas_rifle',role:'smg',hp:108,dmg:5,mass:1,r:.42,spd:5.1,range:[4.5,7.5],aim:.7,burst:5,cd:[2,3.4],score:1.3},
  pvas_mg:{name:'중공군 기관총 사수(여름)',art:'pvas_mg',alt:'pvas_rifle',role:'mg',hp:190,dmg:5,mass:1.35,r:.46,spd:3.4,range:[10,15],aim:1.3,burst:14,cd:[3.2,4.6],score:3},
  pvas_bugler:{name:'중공군 나팔수(여름)',art:'pvas_bugler',alt:'pvas_rifle',role:'bugle',hp:150,dmg:7,mass:1,r:.42,spd:4.6,range:[12,17],cd:[9,13],score:5},
  pvas_officer:{name:'중공군 지휘원(여름)',art:'pvas_officer',alt:'pvas_rifle',role:'officer',hp:480,dmg:13,mass:1.6,r:.46,spd:4.8,reach:2.3,wind:.52,rec:.7,cd:[1.5,2.6],aura:7,elite:true,scale:1.08,score:8},
  pva_mg:{name:'중공군 기관총 사수',art:'pva_mg',alt:'pva_rifle',role:'mg',hp:190,dmg:5,mass:1.35,r:.47,spd:3.4,range:[10,15],aim:1.3,burst:14,cd:[3.2,4.6],score:3},
  pvas_grenadier:{name:'중공군 수류탄병(여름)',art:'pvas_grenadier',alt:'pvas_rifle',role:'grenade',hp:92,dmg:20,mass:1,r:.42,spd:4.8,range:[6.5,10.5],aim:.6,cd:[2.6,4.4],score:1.6},
};
// 이름 뒤에 _white: 병종은 그대로, 옷만 흰 겨울 외투(중공군 겨울 병종에만). 장·물결·무리에 white:true 를 적으면 저절로 이 이름으로 선다
for(const k of Object.keys(TYPES)) if(/^pva_/.test(k)) TYPES[k+'_white']={...TYPES[k],art:TYPES[k].art+'_white',alt:TYPES[k].art};
export const whiteOf=id=>TYPES[id+'_white']?id+'_white':id;
export const typeOf=id=>TYPES[id]||TYPES.nk_rifle;
// 우두머리 표(행동은 core/boss.js). hpU = 체력(주인공의 그 장 기준 공격력 몇 배인가), parts[].k = 부위 체력(전체의 몇 분의 몇)
export const BOSSES={
  t34:{name:'T-34/85 전차',kind:'tank',hpU:430,parts:{trackL:{name:'왼쪽 궤도',k:.15},trackR:{name:'오른쪽 궤도',k:.15},turret:{name:'포탑',k:.26},engine:{name:'엔진',k:.22}},intro:'빗속을 뚫고 전차가 들어옵니다.'},
  su76:{name:'SU-76 자주포',kind:'spg',hpU:320,parts:{trackL:{name:'왼쪽 궤도',k:.17},trackR:{name:'오른쪽 궤도',k:.17},gun:{name:'주포',k:.3}},intro:'다리 건너편에서 자주포가 포신을 돌립니다.'},
  battery:{name:'포병 진지',kind:'battery',hpU:360,parts:{gun1:{name:'첫째 포',k:.31},gun2:{name:'둘째 포',k:.31},gun3:{name:'셋째 포',k:.31}},intro:'언덕 뒤에서 포성이 이어집니다.'},
  train:{name:'장갑열차',kind:'train',hpU:430,parts:{gunF:{name:'앞 포탑',k:.28},gunB:{name:'뒤 포탑',k:.28},boiler:{name:'기관부',k:.36}},intro:'선로 끝에서 증기가 솟습니다.'},
  captain:{name:'돌격대장',kind:'duel',hpU:260,parts:{core:{name:'돌격대장',k:1}},intro:'돌격대의 앞줄에서 한 사람이 걸어 나옵니다.'},
  nest:{name:'기관총 진지',kind:'nest',hpU:330,parts:{mg1:{name:'첫째 기관총',k:.31},mg2:{name:'둘째 기관총',k:.31},mg3:{name:'셋째 기관총',k:.31}},intro:'모래주머니 너머에서 기관총 셋이 불을 뿜습니다.'},
  bunker:{name:'고지 토치카',kind:'bunker',hpU:380,parts:{slitL:{name:'왼쪽 총안',k:.24},slitR:{name:'오른쪽 총안',k:.24},door:{name:'철문',k:.36}},intro:'고지 꼭대기의 토치카가 불을 뿜습니다.'},
};
