# 3안 무대 만드는 법 (g3env)

무대 하나 = `g3/js/world/<이름>.js` 파일 하나입니다. 모델링 프로그램도 브라우저도 없이 만들고 볼 수 있습니다.

## 1. 새 무대를 차례대로
1. `tools/g3/env/sample_stage.js` 를 `g3/js/world/<이름>.js` 로 복사하고, 위쪽 두 import 의 길을 `./` 로 바꿉니다. 실제로 도는 본보기이고 줄마다 설명이 있습니다.
2. **색** `palette({season, ground, grass, hills, over, dayLook})` → `palOf(때, 날씨)`. 땅과 먼 산의 바탕색만 정하면 하늘·빛·안개·그늘은 때에 맞게 만들어집니다. 여름·봄 풀밭은 `ground:{…, ...MEADOW.ground}, grass:MEADOW.grass` 로 하세요(벤치마크와 재어 맞춘 풀빛. 기본 여름 풀은 채도가 높아 형광빛이 돕니다). 때 하나만 고치려면 `over:{night:{…}}`.
3. **높이** `s.height((x,z)=>y)`. 싸움터 안은 0.6 m 안쪽, 바깥은 벽처럼. `s.outDist(x,z)` = 싸움터 밖으로 나간 거리.
4. **땅 물감** `s.dab(물감,x,z,rx,rz,{k,rot,soft,rough,sub})` · `s.path(물감,점들,너비,{…})` · `s.scatter(물감,개수,{r,k,box})`. 물감 여덟: `grass light dark ao snow wet burn road`. 위에 찍는 자국은 `s.decal(이름,x,z,크기,{rot,a,tint})` 과 `s.track('wheels'|'tracks',길,너비)`.
5. **물건** `s.place(부품,x,z,{yaw,s,y,sink,tilt,roll,top,block,line,leaf})`. 숲 `s.woods(n,{kind,where})`, 전봇대와 전선 `s.poles([[x,z],…])`, 물 `s.water({y,area,…})`, 깃발 `s.flag`, 불·연기·안개·빛줄기 `s.fire s.smoke s.mist s.shaft`, 부서지는 것 `s.breakable(종류,x,z,{yaw})`, 막힘만 `s.block s.blockBox s.blockLine(x0,z0,x1,z1,두께,높이)`.
6. **문** `s.gate(이름,x,z,방향,너비)` 일곱과 `s.spawn`.
7. `const env=s.finish()` → `D.contract(…)`(길·자리·가리킬 곳·장면 단추) → `D.turns2(s,env,palOf,time,weather)`(싸움 중 때 바꾸기) → `return env`.
8. `g3/js/world/env.js` 의 `STAGES` 에 한 줄: `이름: () => import('./이름.js'),` (경로는 끝까지 글자 그대로).

## 2. 모든 무대가 지키는 약속
- 앞 = −Z(화면 안쪽). `bounds` x −24..24, z −30..32, 시작 (0,18).
- **|x| ≤ 13, −19 ≤ z ≤ 27 에는 막힘이 없습니다.** 높낮이 0.6 m 안쪽.
- 문: `n`(1.5,−28) `nw`(−19,−26) `ne`(19,−26) `w`(−22.5,−4) `e`(22.5,−6) `sw`(−21,27) `se`(21,27). 3 m 까지만 옮깁니다.
- 화면에 크게 보이는 곳은 주인공 앞 4~18 m, 옆 ±9 m. 뒤로는 3.4 m 만 보입니다. 볼거리는 z −30…−14 와 양옆 |x| 15…30 에 둡니다.
- 물건의 앞은 +Z 입니다. 천막은 마룻대가 X 방향이고 +X 쪽이 열려 있어, 앞을 보게 하려면 `yaw:-Math.PI/2`.
- 뒤에서 빛나는 부품 이름을 모르면 `Object.keys(kit.pieces)` 로 봅니다. 없는 이름을 쓰면 `없는 조각` 경고만 나고 넘어갑니다.
- 무게: 그리기 60번, 삼각형 15만 안쪽. 많으면 `s.lineR=6`(테두리를 그리는 바깥 거리, 기본 12), `line:false`, 풀 개수를 줄입니다.
- 우리 편 물건에 붉은 민무늬 깃발을 달지 않습니다. 의무 표시는 흰 천에 '의'.

## 3. 살펴보는 도구
| 도구 | 쓰임 |
|---|---|
| `node tools/g3/env/dry.mjs <id> '{"time":"night"}' [--parts] [--map out.svg] [--q low]` | 그림 없이 지어 보고 오류·무게·문·막힘을 봅니다. 5초쯤. `--map` 은 위에서 본 지도 |
| `node tools/g3/env/dry.mjs --file 경로.js '{…}'` | 아직 `env.js` 에 올리지 않은 파일 |
| `node tools/g3/env/peek/pv.mjs 이름 목록.json 844 390 1 1` | **브라우저 없이 그림**. 셈 3초, 메모리 400 MB 안쪽. 결과 `art/g3env/pv/이름_00.png` |
| `node tools/g3/env/peek/pvv.mjs 이름 목록.json 844 390 1` | 마을 그림 |
| `g3/env.html?id=…&time=…&weather=…&season=…&site=…&cam=game\|free&n=60&ui=1` | 진짜 브라우저(시험 서버) |
| `g3/village.html?lv=3&season=…&time=…&focus=mill` | 마을을 진짜 브라우저에서 |

`pv` 목록 한 줄: `{"id":"dry_valley","v":{"time":"night"},"h":[0,10],"t":2}` · `h` 주인공 자리, `cam:"eng"` 엔진 카메라, `"eye":[눈 x,y,z, 보는 곳 x,y,z]`, `n` 적의 수, `js:"env.act('ring')"`, `"file"` 로 본보기 파일. 여러 장을 한 번에 돌리면 메모리를 많이 쓰니 한 장씩 나눕니다. 셰이더를 흉내 낸 그림이라 후처리(번짐, 색 보정)는 엔진과 조금 다릅니다. 밑그림 도구는 g3env_d 님이 만드셨습니다.

## 4. 새 부품 만들기
- **코드로**: `s.piece(mesher)` 또는 `D.P(m=>{ m.set({lay:1,col:'#8a6a4a'}); m.at(x,y,z,yaw).box(가로,높이,세로,{bev:.03}); m.rod(a,b,r0,r1,면수,색) })`. 겹 번호(재질): 0 민무늬 1 나무 2 껍질 3 천 4 짚 5 기와 6·7 바위 8 진흙 9 회벽 10 돌 11 마대 12 쇠 13 녹 14 벽돌 15 콘크리트 16 눈 17 창살 18 잎 19 흙 20~31 간판 글씨 32 창 33 함석 34 대문 35 단청.
- **굽기**(부드러운 그늘까지): `k_*.py` 에 함수를 더하고 `test/calc /opt/art/bin/python -I tools/g3/env/build.py war` 처럼 꾸러미 하나를 굽습니다. 꾸러미: core tree house war town school village. 붐빌 때는 10분 넘게 걸립니다.
- 무늬는 `tex_*.py`(붓질을 셈으로 그림, `brush.c`), 그늘은 `trace.c` 가 셉니다.
- 도구함의 함수 이름과 뜻은 바꾸지 않고 늘리기만 합니다. 다른 무대가 함께 씁니다.

## 5. 자주 걸리는 것
- 셰이더 변수 이름을 `gl_` 로 시작하면 브라우저에서만 죽습니다.
- `#include <…>` 는 줄 맨 앞에서만 듣습니다.
- 묶음 그리기(부서지는 것, 마을 사람)의 색은 1 이 본디 색이고, 낱개 묶음(InstancedMesh)은 0.5 가 본디 색입니다.
- 부드러운 판(연기·안개)은 세계 좌표만 씁니다. 묶음에 `scale` 을 주어도 따라오지 않습니다.
- `s.smoke(x,z,{y})` 의 y 는 땅이 아니라 바다를 0 으로 본 높이입니다.
