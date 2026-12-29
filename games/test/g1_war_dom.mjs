// 1안 45전투 이어 돌리기(브라우저 없이, 한 전투 10~80초): 카드 → 이야기 → 전투 → 이김 → 이야기 → 결과 → 기록 → 지도
//   node test/g1_war.mjs [시작 1] [끝 45] [전투 초 6]
// 이긴 판의 값이 0 이거나, 글에 null 이 새거나, 화면이 멎거나, 파일이 없거나, 오류가 나면 1 로 끝난다.
// 화면 없이 도는 틀은 art/g1ui/tools/dom.mjs, jsdom 은 art/g1ui/nm (둘 다 게임에는 싣지 않는다).
import '../art/g1ui/tools/runall.mjs';
