// 새 주인공의 몸을 배우 목록에 올린다. chars.js 의 loadChars() 끝에서 한 번 부른다.
//   ① chars/actors_muin.js 의 정의 그대로 ② 동작 묶음(clips_muin.json)이 아직 없으면 옛 동작으로 ③ 몸이 아직 없으면 옛 검객이 칼 없이 대신 선다
export async function kitActor({ KIT, ACTORS, need, hero = {} }) {
  const id = KIT.actor, tries = [], base = ACTORS[KIT.stand] || ACTORS.mumyeong; let def = null;
  /* 주소를 글자 그대로 적는다: 이름을 이어 붙여 부르면 스크립트를 한데 묶는 도구(tools/bundle_js.mjs)가 알아보지 못해, 묶은 판에서는 몸 대신 대역이 선다 */
  const FILES = { muin: () => import('../../chars/actors_muin.js') };
  if (FILES[id]) try { const m = await FILES[id](), d = m.default || m.ACTORS || m; def = d[id] || (d.id ? d : null) || m.MUIN || null; if (d[id]) Object.assign(ACTORS, d); } catch (e) { if (!/fetch|not found|import|find module/i.test(String(e?.message))) console.warn('새 주인공 정의를 읽지 못했습니다', e?.message); }
  if (def) tries.push(def, { ...def, clips: 'hero' });
  tries.push({ ...base, id, name: KIT.name, weapons: [], clips: 'muin', standin: true }, { ...base, id, name: KIT.name, weapons: [], standin: true });
  for (const d of tries) { ACTORS[id] = d; try { if (await need(id, hero)) { if (d.standin) console.info('새 주인공의 몸이 아직 없어 대역이 섭니다'); return d; } } catch (e) { /* 다음 방법으로 */ } }
  return null;
}
export default kitActor;
