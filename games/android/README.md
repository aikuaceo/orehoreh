# 「지켜낸 사람들」 안드로이드 시험 앱

대문과 세 게임을 모두 담은 앱입니다. 설치할 때 한 번에 받고, 켠 뒤에는 더 받지 않습니다.
지금 것은 **우리끼리 시험하는 앱**입니다. 앱 장터에 내기 전에 등급분류와 사업자 등록이 먼저입니다.

## 앱이 맡는 일

| 일 | 어디 |
| --- | --- |
| 앱 안의 파일을 꺼내 준다. 인터넷에서 받는 것은 없다 | `Shelf.java` |
| 게임을 옮길 때 앞 게임의 화면을 통째로 버린다 | `MainActivity.go()` |
| 화면을 그리는 과정이 죽어도 앱은 꺼지지 않고, 같은 게임을 가볍게 다시 연다 | `MainActivity.onRenderProcessGone()` |
| 뒤로 가면 그림, 셈, 소리를 모두 멈춘다 | `onPause()`, `onStop()` |
| 화면을 1초 60번으로 부탁한다. 10분 동안 손대지 않으면 화면이 꺼지게 둔다 | `onCreate()`, `rest` |
| 접고 펴고 돌려도 창을 새로 만들지 않는다. 싸움이 이어진다 | `AndroidManifest.xml`의 `configChanges` |
| 온도, 배터리, 남은 메모리를 게임에 알려 준다. 밖으로 보내는 것은 없다 | `Phone.java` → `window.OrehPhone` |

게임 쪽에서 이 다리를 쓰는 곳은 `shared/pace.js`(뜨거우면 덜 그린다), `shared/check.js`(점검표), `shared/app.js`('게임 고르기' 단추), `hub/hub.js`(점검 구역)입니다.

## 만들기

안드로이드 스튜디오 없이, 공개된 부품만으로 묶습니다. `--parts` 폴더에 `dl/r8-*.jar`, `dl/apksig-*.jar`, `dl/android-all-*.jar`, `bin/aapt2` 가 있어야 합니다.

```
node android/build.mjs <나올.apk> --hub <묶은 대문> --g1 <묶은 1안> --g2 <묶은 2안> --g3 <묶은 3안> \
  --parts <부품 폴더> --key <시험 열쇠.p12> --code 4 --name "시험 4"
```

- 대문은 `tools/pack_hub.mjs` 에 `../g1/index.html ../g2/index.html ../g3/index.html` 을 주어 묶은 것을 넣습니다.
- 여러 게임에 똑같이 든 파일은 한 벌만 담습니다(`assets/same.txt`).
- 서명 열쇠는 저장소에 넣지 않습니다. 열쇠가 바뀌면 전에 깐 시험 앱을 지우고 새로 깔아야 합니다.
- `--code` 는 새로 만들 때마다 하나씩 올립니다. 같은 열쇠이고 숫자가 크면 덮어 설치되고 놀던 기록이 남습니다.

## 시험하기

| 시험 | 무엇을 보나 |
| --- | --- |
| `python3 -I android/tools/check_apk.py <앱.apk>` | 다 만든 파일을 다시 뜯어, 빠진 것과 섞이면 안 되는 것 |
| `bash android/test/run.sh <일하는 폴더> <앱.apk> <부품 폴더>` | 앱의 겉을 전화기 없이 켜 본다. 켜기, 게임 오가기, 접고 펴기, 뒤로 갔다 오기, 화면 과정이 죽었을 때 (Robolectric) |
| `node android/tools/try.mjs <앱.apk> --key <열쇠> --size 411x960` | 앱 속에 담긴 게임을 크롬으로 열어 본다 |

실제 온도와 메모리는 전화기에서만 잴 수 있습니다. 대문의 **내 전화기로 점검하기 › 세 게임 이어서**를 누르고 충전기를 뺀 채 30분 두면 표가 나옵니다.
