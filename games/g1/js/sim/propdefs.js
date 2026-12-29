// 소품의 물리값. id 가 정확히 같은 것 → 앞부분이 같은 것 순서로 찾는다.
// r(원) 또는 hw,hh(상자 반너비·반깊이) · h 높이 px · hp 견디는 힘(0 이면 부서지지 않음)
// solid 1 이면 몸이 지나가지 못함 · slow 지나갈 때 속도 배수 · cover 탄을 막아 줄 확률 · crush 차량이 깔아뭉갤 수 있음(속도 손실 0~1)
// mat 재질(파편·소리) · expl 폭발 {r,dmg,imp} · fall 넘어짐(나무·전봇대) · burn 불탐 · soft 물리에 없음(장식)
const D = {
  pine:      {r:6,  h:64, hp:95,  solid:1, cover:.34, crush:.35, mat:'wood', fall:1},
  broad:     {r:6.5,h:62, hp:105, solid:1, cover:.36, crush:.35, mat:'wood', fall:1},
  tree:      {r:6.5,h:62, hp:105, solid:1, cover:.36, crush:.35, mat:'wood', fall:1},
  deadtree:  {r:5,  h:56, hp:60,  solid:1, cover:.28, crush:.25, mat:'wood', fall:1},
  poplar:    {r:6, h:120,hp:90, solid:1, cover:.35, crush:.5, mat:'wood'},
  zelkova:   {r:13, h:96, hp:420, solid:1, cover:.5,  crush:0,   mat:'wood'},
  stump:     {r:8,  h:9,  hp:120, cover:.3, slow:.6, crush:.1, mat:'wood'},
  log:       {hw:20,hh:5, h:10, hp:140, cover:.45, slow:.5, crush:.15, mat:'wood'},
  rock:      {r:11, h:16, hp:0, solid:1, cover:.6, mat:'stone'},
  rock_big:  {r:20, h:28, hp:0, solid:1, cover:.72, mat:'stone'},
  boulder:   {r:20, h:28, hp:0, solid:1, cover:.72, mat:'stone'},
  bush:      {r:11, h:12, hp:25, cover:.14, slow:.8, crush:.02, mat:'leaf', conceal:.25},
  reed:      {r:12, h:18, hp:18, cover:.06, slow:.85, crush:.02, mat:'leaf', conceal:.3},
  straw:     {r:10, h:20, hp:45, solid:1, cover:.4, crush:.05, mat:'leaf', burn:1},
  choga:     {hw:50, hh:28, h:64, hp:900,  solid:1, cover:.95, crush:0, mat:'wood', burn:1, house:1},
  giwa:      {hw:56, hh:32, h:72, hp:1300, solid:1, cover:.97, crush:0, mat:'wood', house:1},
  shop:      {hw:50, hh:30, h:92, hp:1500, solid:1, cover:.97, crush:0, mat:'wood', house:1},
  office:    {hw:66, hh:36, h:104,hp:2600, solid:1, cover:1, crush:0, mat:'stone', house:1},
  church:    {hw:46, hh:44, h:120,hp:2200, solid:1, cover:1, crush:0, mat:'stone', house:1},
  school:    {hw:112,hh:36, h:80, hp:2600, solid:1, cover:1, crush:0, mat:'wood', house:1},
  hut:       {hw:30, hh:22, h:46, hp:500,  solid:1, cover:.9, crush:.1, mat:'wood', burn:1, house:1},
  ruin:      {hw:44, hh:24, h:26, hp:700,  solid:1, cover:.7, crush:0, mat:'stone'},
  wall_stone:{hw:17, hh:6, h:22, hp:260, solid:1, cover:.72, crush:.35, mat:'stone'},
  wall_brick:{hw:17, hh:6, h:26, hp:300, solid:1, cover:.76, crush:.4,  mat:'stone'},
  fence:     {hw:17, hh:4, h:20, hp:46,  cover:.12, slow:.28, crush:.03, mat:'wood'},
  fence_brush:{hw:17,hh:4, h:20, hp:46,  cover:.12, slow:.28, crush:.03, mat:'wood'},
  jars:      {r:14, h:16, hp:46, solid:1, cover:.3, crush:.05, mat:'jar'},
  well:      {r:14, h:16, hp:400,solid:1, cover:.5, crush:.3, mat:'stone'},
  pole:      {r:3.5,h:96, hp:60, solid:1, cover:.12, crush:.06, mat:'wood', fall:1},
  flag:      {r:3,  h:80, hp:80, solid:1, cover:.05, crush:.03, mat:'wood', fall:1},
  sign:      {r:4,  h:18, hp:20, cover:0, crush:.01, mat:'wood'},
  minesign:  {r:4,  h:18, hp:20, cover:0, crush:.01, mat:'wood'},
  sandbag:   {hw:15, hh:6, h:15, hp:330, cover:.64, slow:.42, crush:.12, mat:'sand', vault:1},
  wire:      {hw:16, hh:7, h:11, hp:110, cover:0,   slow:.20, crush:.03, mat:'wire', hurt:3},
  trench:    {soft:1},
  bunker:    {hw:36, hh:26, h:30, hp:1500, solid:1, cover:.9, crush:0, mat:'stone'},
  tent:      {hw:30, hh:22, h:38, hp:130, solid:1, cover:.08, crush:.05, mat:'cloth', burn:1},
  tent_med:  {hw:32, hh:22, h:40, hp:260, solid:1, cover:.08, crush:.05, mat:'cloth'},
  drum:      {r:8,  h:20, hp:26, solid:1, cover:.3, crush:.03, mat:'metal', expl:{r:72,  dmg:95,  imp:520}},
  fuel:      {r:14, h:20, hp:40, solid:1, cover:.3, crush:.03, mat:'metal', expl:{r:96,  dmg:130, imp:640}},
  ammo:      {r:12, h:14, hp:40, solid:1, cover:.4, crush:.04, mat:'wood',  expl:{r:92,  dmg:120, imp:620, cook:1}},
  dump:      {r:20, h:20, hp:70, solid:1, cover:.5, crush:.05, mat:'wood',  expl:{r:128, dmg:170, imp:760, cook:1}},
  crate:     {r:11, h:15, hp:60, solid:1, cover:.42, crush:.04, mat:'wood'},
  barricade: {hw:24, hh:9, h:22, hp:420, solid:1, cover:.7, crush:.35, mat:'wood'},
  hedgehog:  {r:12, h:18, hp:300, solid:1, cover:.25, crush:0, mat:'metal'},
  snowpile:  {r:15, h:12, hp:60, cover:.38, slow:.55, crush:.02, mat:'snow'},
  crane:     {hw:26, hh:22, h:130,hp:0, solid:1, cover:.5, crush:0, mat:'metal'},
  boat:      {hw:26, hh:11, h:12, hp:90, solid:1, cover:.35, crush:.05, mat:'wood'},
  railcar:   {hw:62, hh:20, h:46, hp:1200, solid:1, cover:.9, crush:0, mat:'metal'},
  loco:      {hw:70, hh:20, h:50, hp:2600, solid:1, cover:.95,crush:0, mat:'metal'},
  wreck:     {hw:44, hh:22, h:26, hp:700, solid:1, cover:.72, crush:0, mat:'metal'},
  parked:    {hw:36, hh:14, h:18, hp:900, solid:1, cover:.55, crush:0, mat:'metal'},
  grave:     {r:12, h:12, hp:0, cover:.4, slow:.6, mat:'leaf'},
  tuft:      {soft:1}, flower: {soft:1}, decal: {soft:1},
  // 배 갑판, 부두, 굴
  ship_house:{hw:52,hh:27, h:62, hp:2400, solid:1, cover:1,  crush:0, mat:'metal'},
  ship_gun:  {r:20, h:34, hp:900,  solid:1, cover:.75,crush:0, mat:'metal'},
  ship_mg:   {r:9,  h:30, hp:300,  solid:1, cover:.5, crush:0, mat:'metal'},
  ship_mast: {r:7,  h:104,hp:900,  solid:1, cover:.3, crush:0, mat:'metal'},
  ship_funnel:{r:17,h:46, hp:1200, solid:1, cover:.9, crush:0, mat:'metal'},
  searchlight:{r:11,h:38, hp:160,  solid:1, cover:.4, crush:0, mat:'metal'},
  lifeboat:  {hw:30,hh:11, h:28, hp:200, solid:1, cover:.6, crush:0, mat:'wood'},
  hatch:     {hw:42,hh:25, h:12, hp:700, cover:.45, slow:.85, crush:0, mat:'wood'},
  vent:      {r:11, h:26, hp:220,  solid:1, cover:.5, crush:0, mat:'metal'},
  capstan:   {r:9,  h:18, hp:500,  solid:1, cover:.45,crush:0, mat:'metal'},
  depth_rack:{hw:20,hh:8,  h:18, hp:120, solid:1, cover:.5, crush:0, mat:'metal'},
  rope_coil: {soft:1},
  cargo:     {hw:30,hh:20, h:28, hp:260, solid:1, cover:.8, crush:.1, mat:'wood'},
  cave:      {hw:42,hh:15, h:40, hp:1600,solid:1, cover:1, crush:0, mat:'stone'},
  tunnel:    {hw:42,hh:15, h:44, hp:0, solid:1, cover:1, crush:0, mat:'stone'},
  gate_a:    {hw:76,hh:32, h:110,hp:0,   solid:1, cover:1, crush:0, mat:'stone', house:1}, capitol: {hw:128,hh:44, h:150,hp:0, solid:1, cover:1, crush:0, mat:'stone', house:1}, flag_capitol: {soft:1}, chute_down: {soft:1},
};
// 옛 이름·다른 이름 → 표의 이름
const ALIAS = {hanok:'giwa', japan2f:'shop', shophouse:'shop', brick:'office', cityhall:'office', townhall:'office', jangdok:'jars', haystack:'straw', strawstack:'straw', barrel:'drum', oildrum:'drum', ammobox:'ammo', ammo_box:'ammo', ammocrate:'ammo', stonewall:'wall_stone', stone_wall:'wall_stone', brickwall:'wall_brick', brushwood:'fence_brush', ssari:'fence_brush', telegraph:'pole', utility_pole:'pole', telepole:'pole', flagpole:'flag', medtent:'tent_med', tent_medic:'tent_med', snowdrift:'snowpile', snow_pile:'snowpile', pagoda_tree:'zelkova', bigtree:'zelkova', mine_sign:'minesign', wirefence:'wire', barbed:'wire'};
const cache = new Map(), KEYS = Object.keys(D).sort((a, b) => b.length - a.length);
export function propDef(id, extra) {
  let d = cache.get(id); if (d) return d;
  if (D[id]) d = D[id]; else { for (const a in ALIAS) if (id.startsWith(a)) { d = D[ALIAS[a]]; break; } if (!d) for (const k of KEYS) if (id.startsWith(k)) { d = D[k]; break; } }
  if (!d) { const f = extra?.foot; d = f ? {...(f.r ? {r: f.r} : {hw: f.w / 2, hh: f.h / 2}), h: extra.height || 20, hp: extra.hp || 200, solid: 1, cover: .4, crush: .2, mat: 'wood'} : {r: 10, h: 16, hp: 120, solid: 1, cover: .35, crush: .1, mat: 'wood'}; }
  d = {...d, id}; cache.set(id, d); return d;
}
export const PROP_KINDS = Object.keys(D);

// 서 있거나 길을 따라 움직이는 탈것의 크기(px). boat 물 위, train 철길
export const HULL = {
  lst: {len: 230, wid: 52, h: 60, boat: 1}, freighter: {len: 262, wid: 56, h: 66, boat: 1}, landing_craft: {len: 76, wid: 28, h: 24, boat: 1}, rubber_boat: {len: 52, wid: 23, h: 16, boat: 1}, ferry: {len: 74, wid: 27, h: 26, boat: 1},
  mika_loco: {len: 132, wid: 38, h: 50, train: 1}, rail_tender: {len: 82, wid: 36, h: 40, train: 1}, rail_box: {len: 122, wid: 38, h: 46, train: 1}, rail_refugee: {len: 122, wid: 38, h: 62, train: 1}, rail_flat: {len: 122, wid: 38, h: 34, train: 1}, rail_coach: {len: 138, wid: 38, h: 48, train: 1},
  t34: {len: 92, wid: 46, h: 34}, su76: {len: 78, wid: 42, h: 30}, m4a3e8: {len: 92, wid: 48, h: 42}, m24: {len: 80, wid: 44, h: 34}, m46: {len: 100, wid: 54, h: 42}, m16: {len: 84, wid: 40, h: 36}, jeep: {len: 52, wid: 28, h: 26}, us_truck: {len: 92, wid: 38, h: 40}, nk_truck: {len: 88, wid: 38, h: 40}, ox_cart: {len: 74, wid: 32, h: 30},
  gun57: {len: 58, wid: 36, h: 22}, gun105: {len: 78, wid: 44, h: 28}, gun76_nk: {len: 70, wid: 40, h: 24}, f51: {len: 94, wid: 40, h: 28}, f51_rok: {len: 94, wid: 40, h: 28}, f4u: {len: 94, wid: 40, h: 30}, c47: {len: 136, wid: 44, h: 42},
};
