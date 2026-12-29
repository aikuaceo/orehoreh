// 저격수(게임 2) 임무 자료 검사: 브라우저 없이 1초. 모르는 칸 이름, 없는 id, 없는 병사·탈것, 말투, 금지어, 시간 배치를 찾는다.
//  node test/g2_lint.mjs                       missions.js 에 합쳐진 모든 임무
//  node test/g2_lint.mjs g2/js/data/missions_a.js [더 많은 파일]     아직 합치지 않은 묶음 파일(내보낸 배열을 모두 읽는다)
//  --only g2-05,chosan  그 임무만     --quiet  잘못(x)만 보여 주기
import path from 'path'; import {fileURLToPath, pathToFileURL} from 'url'; import fs from 'fs';
const G = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), A = process.argv.slice(2), files = A.filter((a, i) => !a.startsWith('--') && A[i - 1] !== '--only'), only = A.includes('--only') ? A[A.indexOf('--only') + 1].split(',') : null, quiet = A.includes('--quiet');
const load = async f => Object.values(await import(pathToFileURL(path.resolve(f)))).filter(Array.isArray).flat().filter(m => m && m.battle);
const list = files.length ? (await Promise.all(files.map(load))).flat() : (await import(pathToFileURL(path.join(G, 'g2/js/data/missions.js')))).MISSIONS;
let camp = {}; try { const c = await import(pathToFileURL(path.join(G, 'shared/campaign.js'))); for (const b of c.CAMPAIGN || c.BATTLES || c.default || []) camp[b.id] = b } catch { console.log('(shared/campaign.js 를 읽지 못해 전투 이름은 확인하지 않습니다)') }

const W = s => new Set(s.trim().split(/\s+/)), arr = x => x == null ? [] : [].concat(x);
const ENV = W('strait_sea soyang_river han_river road_pass daejeon_rail nakdong valley_night school_yard incheon_wall seoul_street taedong_river snow_pass hungnam_port frozen_han snow_village spring_hills mountain_ridge trench_hill rain_front quiet_front jangsa_beach');
const VEH = W('t34 su76 zis_truck fuel_truck gaz_jeep m72_sidecar zis3_gun m4a3e8 m24 m26 m46 jeep gmc_truck m16_quad how105 mika_loco box_car flat_car lst freighter landing_craft fishing_boat raft motor_boat pc701 enemy_steamer f51 f4u c47 c119 l5 h13');
const TYPE = W('nk_rifle nk_smg nk_mg nk_officer nk_mortar nk_crew nk_scout pva_rifle pva_smg pva_grenadier pva_mg pva_bugler pva_officer pvas_rifle pvas_smg rok_rifle rok_mg rok_medic rok_officer rok_radio rokw_rifle rok_marine student porter nurse us_rifle uk_rifle turk_rifle eth_rifle fr_rifle gr_rifle nl_rifle aus_rifle can_rifle nz_rifle phil_rifle th_rifle col_rifle bel_rifle us_mg us_officer us_radio us_medic pvas_mg pvas_officer pvas_grenadier civ_man civ_woman civ_elder civ_child');
const WEAPON = W('m1903a4 m1c unertl iron m2sniper m1919 m2hb m16quad navalgun bazooka rr75 binocular'), KIND = W('sniper escort mounted naval spotting antitank night chain defense watch');
const AI = {enemy: W('guard patrol column cross assault work talk gunner'), ally: W('withdraw advance march carry stretcher hold mg guard'), civ: W('walk')};
const F = {
  mission: W('id battle name kind seed env weapon weaponFree time timeWins temp alt wind zero ammo ambient music musicFull ground grade player nest see noFire noFail bulletcam enemyAcc allyAcc foeAcc allyKills enemyFocus smoke morale safePlayer grenades nestHits breachLeave diff stars autoEnd obs shipDmg auto paths cast cars ranges intro introTime groups vehicles allies civilians script objectives supports brief ending ride card result sway'),
  group: W('id type n path from gap cols colGap off jitter seg at spread yaw face spot spotFrom anchor ai gun weapon special delay when alarmed speed v lookAt workTo low clip label count skill untouchable marked stay wound side hp nation carry quiet look rise'),
  vehicle: W('id type path from s off speed stopAt at pos y yaw side crew troops crewType troopType cargo hp special label count countCrew when delay gun reload hot leave group untouchable follow gap people marked nation crewGroup mg wreck'),
  objective: W('id type text of main hidden group ids flag total max min failText kind'), support: W('id left cd level name say who'),
  when: W('t kills shots missed obj dead arrive n alarm flag left lost health near after any all not got blast look'),
};
const DO = {radio: 'who text mark portrait', spawn: 'groups group vehicles', explode: 'size kind by', flare: 'h life', barrage: 'n spread size delay gap by safe kind', smoke: 'n', grenade: 'group', surrender: 'group n', retreat: 'group n armed', weather: 'kind k fog', time: 'k', act: 'name k', lightning: 'k',
  order: 'group ai path v halt alarm set', vehicle: 'id speed stopAt set', alarm: 'r', flag: 'flag', sound: 'name vol dist pan', music: 'name', ambient: 'name vol', plane: 'type x y dir dur strafe bomb spread by', ammo: 'n', health: 'n', weapon: 'id', win: '', lose: 'text', call: 'fn'};
const OBJ = W('kill special vehicle survive watch reach look mark hits event destroy heads chain longest protect breach calm unhurt fast noSupport sureShot ammoLeft'), LIMIT = W('protect breach calm unhurt fast noSupport sureShot ammoLeft');
const WHO = {'노을 하사': 'ban', '새벽 상병': 'jon', '도담 중위': '', '아름 중위': 'jon'};
const BAN = [/전\s*\d+\s*전\s*\d+\s*승/, /처치|사살|몰살|죽여|죽었|죽이/, /오랑캐|괴뢰|빨갱이|중공 ?오랑/, /[\u{1F300}-\u{1FAFF}\u2600-\u27BF]/u, /\b(kill|enemy|mission|clear)\b/i];

let bad = 0, warn = 0;
for (const m of list) {
  if (only && !only.includes(m.id) && !only.includes(m.battle)) continue;
  const E = [], N = [], e = t => E.push(t), n = t => N.push(t);
  const keys = (o, k, where) => { for (const x of Object.keys(o || {})) if (!F[k].has(x)) e(where + ': 모르는 칸 "' + x + '"') };
  keys(m, 'mission', '임무');
  if (m.card) { console.log('· ' + m.id + ' ' + m.battle + ' 전황 카드'); continue }
  if (!/^g2-\d\d$/.test(m.id)) e('id 는 g2-01 ~ g2-45');
  if (Object.keys(camp).length && !camp[m.battle]) e('battle "' + m.battle + '" 이 campaign.js 에 없음');
  for (const k of ['name', 'kind', 'env', 'weapon', 'brief', 'objectives', 'ending']) if (!m[k]) e(k + ' 이 없음');
  if (m.kind && !KIND.has(m.kind)) n('kind "' + m.kind + '" 은 처음 보는 갈래 (' + [...KIND].join(' ') + ')');
  if (m.env && !ENV.has(m.env.id)) e('장소 "' + m.env.id + '" 이 없음');
  if (m.weapon && !WEAPON.has(m.weapon)) e('무기 "' + m.weapon + '" 이 없음');
  for (const k of ['place', 'date', 'goal']) if (!m.brief?.[k]) e('brief.' + k + ' 이 없음');
  if (!m.time && !m.objectives?.some(o => /survive|watch/.test(o.type))) n('time 이 없으면 아무것도 하지 않아도 끝나지 않을 수 있음');
  const ids = new Set(['*']), vids = new Set(), flags = new Set(['truckGone', 'stern']), sids = new Set(); let foes = 0, first = 1e9;
  const vehicle = (v, w) => { keys(v, 'vehicle', w); if (!VEH.has(v.type)) e(w + ': 탈것 "' + v.type + '" 이 없음'); if (!v.path && !v.pos && !v.follow) e(w + ': path, pos, follow 가운데 하나가 있어야 함'); if (v.id) { vids.add(v.id); ids.add(v.id) } if (v.group) ids.add(v.group); if (v.special && !v.label) n(w + ': special 이면 label 을 적으면 좋음'); if ((v.side || 'enemy') === 'enemy') foes += (v.crew ?? 1) + (v.troops || 0) };
  const group = (g, w, side) => {
    keys(g, 'group', w); if (g.id) ids.add(g.id); else e(w + ': id 가 없음');
    for (const t of arr(g.type)) if (!TYPE.has(t)) e(w + ': 병사 "' + t + '" 이 없음'); else if (/^pva_/.test(t) && /summer/.test(m.env?.variant?.season || '')) n(w + ': ' + t + ' 은 겨울 누비옷입니다. 여름에는 pvas_*');
    const S = g.side || side; if (!g.path && !g.at && !g.spot && !g.anchor) e(w + ': 설 자리(path, at, spot, anchor)가 없음');
    if (g.ai && !AI[S].has(g.ai)) e(w + ': ai "' + g.ai + '" 는 ' + S + ' 에게 없음 (' + [...AI[S]].join(' ') + ')');
    if (/patrol|column|cross|assault|withdraw|advance|march|carry|stretcher|walk/.test(g.ai || (S === 'civ' ? 'walk' : '')) && !g.path) e(w + ': ' + (g.ai || 'walk') + ' 은 path 가 있어야 함');
    if ((g.n || 1) > 14) n(w + ': 한꺼번에 ' + g.n + '명은 많음(동시에 28명까지)');
    if (S === 'enemy') { foes += g.n || 1; first = Math.min(first, g.when?.t ?? g.delay ?? 0) } if (S === 'civ' && arr(g.type).includes('civ_child') && g.at) n(w + ': 아이는 위험한 곳에 세워 두지 않습니다');
  };
  const say = (s, w) => {
    if (!s.text) return; const who = s.who || '노을 하사', t = s.text;
    if (t.length > 46) n(w + ': 무전이 깁니다(' + t.length + '자). 두 번에 나누기'); for (const k of arr(s.mark)) if (k && !t.includes(k)) e(w + ': mark "' + k + '" 가 글 안에 없음');
    const ends = t.replace(/["'”’)]/g, '').split(/[.!?…]+/).map(x => x.trim()).filter(Boolean), polite = ends.filter(x => /(습니다|세요|십시오|어요|아요|지요|까요|입니다|네요|군요)$/.test(x));
    if (WHO[who] === 'ban' && polite.length) e(w + ': ' + who + ' 는 참매에게 반말(…다, …자, …해): "' + polite[0] + '"'); if (WHO[who] === 'jon' && ends.length && !polite.length && !/(다|까)$/.test(ends.at(-1))) n(w + ': ' + who + ' 은 높임말: "' + t + '"');
    for (const r of BAN) if (r.test(t)) e(w + ': 쓰지 않는 말 "' + t.match(r)[0] + '"');
  };
  for (const g of m.groups || []) group(g, '무리 ' + g.id, 'enemy'); for (const g of m.allies || []) group(g, '아군 ' + g.id, 'ally'); for (const g of m.civilians || []) group(g, '민간인 ' + g.id, 'civ'); for (const v of m.vehicles || []) vehicle(v, '탈것 ' + v.id);
  for (const [i, s] of (m.script || []).entries()) { const w = '대본 ' + (s.id || i) + '(' + s.do + ')'; if (s.id) sids.add(s.id); if (!(s.do in DO)) { e(w + ': 모르는 일'); continue } const ok = W('id when do repeat max at anchor actor spreadAt ' + DO[s.do]); for (const k of Object.keys(s)) if (!ok.has(k)) e(w + ': 모르는 칸 "' + k + '"'); if (s.do === 'radio') say(s, w); if (s.do === 'spawn') { for (const g of [...arr(s.groups), ...arr(s.group)]) group(g, w + ' 무리 ' + g.id, 'enemy'); for (const v of arr(s.vehicles)) vehicle(v, w + ' 탈것 ' + v.id) } if (s.do === 'flag') flags.add(s.flag); if (s.do === 'weapon' && !WEAPON.has(s.id)) e(w + ': 무기 "' + s.id + '" 이 없음') }
  for (const o of m.objectives || []) { sids.add(o.id); if (o.id) ids.add('목표:' + o.id) }
  const when = (x, w) => { if (!x) return; if (Array.isArray(x)) return x.forEach(y => when(y, w)); keys(x, 'when', w); if (x.t != null && m.time && x.after == null && x.t >= m.time) e(w + ': t ' + x.t + ' 은 끝나는 시간(' + m.time + ') 뒤'); if (x.obj != null && !ids.has('목표:' + x.obj)) e(w + ': 목표 "' + x.obj + '" 이 없음'); if (x.got && !ids.has('목표:' + x.got.obj)) e(w + ': got.obj "' + x.got.obj + '" 이 없음'); for (const g of arr(x.look)) if (!ids.has(g)) e(w + ': look "' + g + '" 무리가 없음'); if (x.blast && !x.blast.at && !x.blast.anchor) e(w + ': blast 는 at 이나 anchor 가 있어야 함'); if (x.after != null && !(m.script || []).some((s, i) => (s.id || 's' + i) === x.after)) e(w + ': after "' + x.after + '" 대본이 없음'); for (const d of arr(x.dead)) if (!ids.has(d) && !ids.has(d.replace(/\.\d+$/, ''))) e(w + ': dead "' + d + '" 가 없음'); for (const k of ['arrive', 'lost']) if (x[k] != null && !ids.has(x[k])) e(w + ': ' + k + ' "' + x[k] + '" 가 없음'); if (x.left && x.left.group && !ids.has(x.left.group)) e(w + ': left.group "' + x.left.group + '" 이 없음'); if (x.flag != null && !flags.has(x.flag)) n(w + ': flag "' + x.flag + '" 를 세우는 대본이 없음'); for (const k of ['any', 'all']) arr(x[k]).forEach(y => when(y, w)); when(x.not, w) };
  for (const [k, L] of [['무리', m.groups], ['아군', m.allies], ['민간인', m.civilians], ['탈것', m.vehicles]]) for (const g of L || []) when(g.when, k + ' ' + g.id); for (const [i, s] of (m.script || []).entries()) when(s.when, '대본 ' + (s.id || i));
  let main = 0, count = 0;
  for (const o of m.objectives || []) { const w = '목표 ' + o.id; keys(o, 'objective', w); if (!OBJ.has(o.type)) e(w + ': 모르는 갈래 "' + o.type + '"'); if (o.main !== false) { main++; if (!LIMIT.has(o.type)) count++ } for (const g of arr(o.group)) if (!ids.has(g)) e(w + ': group "' + g + '" 이 없음'); for (const i of arr(o.ids)) if (!ids.has(i) && !ids.has(i.replace(/\.\d+$/, ''))) n(w + ': ids "' + i + '" 를 자료에서 찾지 못함'); if (/\{n\}|\{of\}/.test(o.text || '') === false && (o.of || 1) > 1 && !LIMIT.has(o.type)) n(w + ': 글에 {n}/{of} 가 없음'); if (o.type === 'protect' && !o.total) e(w + ': protect 는 total 이 있어야 함'); if (o.type === 'kill' && (o.of || 1) > foes) e(w + ': ' + o.of + '명을 막아야 하는데 나오는 적은 ' + foes + '명') }
  if (!main) e('main 목표가 없음'); else if (!count && !m.timeWins) e('이루는 목표(세는 목표)가 없으면 timeWins:true 가 있어야 함'); if (main > 3) n('주 목표가 ' + main + '개. 화면에는 셋까지가 좋음');
  if (first > 12 && first < 1e8 && !m.noFire) n('첫 적이 ' + first + '초에 나옴. 조용한 시간이 깁니다');
  for (const s of m.supports || []) { const o = typeof s === 'string' ? {id: s} : s; keys(o, 'support', '지원'); if (!/^(mortar|artillery|flare|smoke|air)$/.test(o.id)) e('지원 "' + o.id + '" 이 없음') }
  for (const [i, k] of (m.intro || []).entries()) if (k.text) say(k, '첫 장면 ' + i); if (!m.intro?.some(k => k.pos)) n('intro 에 카메라 자리(pos, look)가 없음');
  for (const k of ['win', 'lose']) for (const r of BAN) if (r.test(m.ending?.[k] || '')) e('ending.' + k + ': 쓰지 않는 말'); if (m.ending?.win && !/(습니다|입니다)\.?$/.test(m.ending.win.trim())) n('ending.win 은 …습니다 로 맺기');
  if (m.kind === 'spotting' && !m.obs) e('포병 관측(spotting)은 obs 가 있어야 함'); if (m.ride && !vids.has(m.ride.vehicle)) e('ride.vehicle "' + m.ride?.vehicle + '" 이 없음');
  bad += E.length; warn += N.length;
  if (E.length || (N.length && !quiet)) { console.log('■ ' + m.id + ' ' + m.battle + ' 「' + m.name + '」'); for (const t of E) console.log('   x ' + t); if (!quiet) for (const t of N) console.log('   · ' + t) }
}
const seen = {}; for (const m of list) { if (seen[m.id]) { console.log('   x 같은 id 가 둘: ' + m.id); bad++ } seen[m.id] = m }
const order = [...list].sort((a, b) => a.id < b.id ? -1 : 1); if (!only) for (let i = 1; i < order.length; i++) if (+order[i].id.slice(3) - order[i - 1].id.slice(3) === 1 && order[i].kind === order[i - 1].kind && !order[i].card && !order[i - 1].card) { console.log('   · 같은 갈래가 이어짐: ' + order[i - 1].id + ' ' + order[i].id + ' (' + order[i].kind + ')'); warn++ }
console.log('임무 ' + list.length + '개, 고칠 것 ' + bad + ', 살필 것 ' + warn); process.exit(bad ? 1 : 0);
