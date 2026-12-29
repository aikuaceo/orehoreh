# 시험 도구
- `test/heavy <명령>` : Blender·Chromium·ffmpeg 같은 무거운 명령 앞에 항상 붙인다. 온 순서대로 동시에 3개까지만 돈다. 기다릴 수 있으니 Bash 제한 시간을 420000ms로 준다(또는 백그라운드 실행).
- 화면 시험: `test/heavy node test/shot.mjs g1 --size 844x390 --out /…/a.png --time 45 [--dpr 2] [--touch] [--page battle.html] [--query a=1] [--wait 'JS식'] [--eval 'JS식'] [--do steps.mjs] [--verbose]`
  - 기본으로 `window.__game && window.__game.ready` 가 참이 될 때까지 기다린 뒤 찍는다. 콘솔 오류 수를 함께 알려 준다(오류가 있으면 종료 코드 1).
  - steps.mjs: `export default async ({page,shot,ev,sleep,log})=>{ await ev('window.__game.goto("...")'); await sleep(500); await shot('battle') }`
- 서버만: `node test/serve.mjs g1 8201`
- 포장: `node tools/pack.mjs in.glb out.json` → 게임에서 `loadGLB(loader,'./assets/x.json')` (shared/bin.js)
- `--page 이름.html` 은 index.html 대신 다른 화면(개발용 화면)을 연다. 게임 폴더 g1, g2, g3 말고도 `shared` 를 게임 이름 자리에 쓰면 `games/shared/` 안의 화면을 연다.
- 움직임을 볼 때는 steps.mjs 에서 80~150ms 간격으로 shot 을 6~10장 찍은 뒤 `montage` 로 한 장에 모아 본다. 컨테이너에는 그래픽 카드가 없어 3D 화면은 한 장에 0.1~0.6초가 걸리므로, 시간은 `window.__game.step(ms)` 로 직접 진행시킨다.
- Bash 도구는 `cd` 가 유지되지 않을 수 있으니 절대 경로를 쓴다.
