#!/bin/bash
# 게임을 묶고(build.mjs) Xcode 로 앱을 만든다. GitHub 의 맥에서 쓴다(.github/workflows/ios.yml).
#   build.sh sim <all|g1|g2|g3 …>      시험기용(Debug). 나온 앱은 $OREH_APPS/<이름>/Keepers.app 에 놓는다. g1-store 처럼 적으면 정식 출시용(--release, Release)을 시험기에 깔 수 있게 만든다
#   build.sh phone <all|g1|g2|g3 …>    실제 아이폰용(Release, 서명하지 않음)으로 만들어 보고, 들어 있으면 안 되는 것이 섞이지 않았는지 살핀다. 게임 하나만 담은 것은 정식 출시용(--release)으로 묶는다
#   build.sh scan <all|g1|g2|g3> <Keepers.app>    이미 만든 실제 아이폰용 앱 하나를 그렇게 살피기만 한다. testflight.sh 가 올리기 앞서 쓴다
# all 은 대문과 세 게임을 모두 담은 앱, g1 g2 g3 은 그 게임 하나만 담은 앱이다. 하나가 잘못돼도 나머지는 마저 해 보고, 잘못된 것이 있으면 1 로 끝난다.
# 받는 값(환경): OREH_OUT 결과 폴더(없으면 임시 폴더), OREH_DEV 시험기의 번호와 OREH_APPS 앱을 놓을 폴더(sim 만)
set -uo pipefail
export LC_ALL=en_US.UTF-8
HERE=$(cd "$(dirname "$0")" && pwd); IOS=$(dirname "$HERE"); TMP="${RUNNER_TEMP:-/tmp}"; LOGS="${OREH_OUT:-$TMP/oreh}/logs"; kind="$1"; shift; bad=""; mkdir -p "$LOGS"

pack() { (cd "$IOS/.." && node ios/build.mjs $1 | tail -n 6); }
project() {      # 프로젝트는 한 번만 만든다. 어느 앱인지는 묶을 때마다 새로 적히는 build/app.xcconfig 가 정한다
  if [ -d "$IOS/Keepers.xcodeproj" ]; then return; fi
  command -v xcodegen > /dev/null || HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_INSTALL_CLEANUP=1 HOMEBREW_NO_ENV_HINTS=1 brew install xcodegen
  echo "xcodegen $(xcodegen --version)"; (cd "$IOS" && xcodegen generate)
}
make() {         # make <이름> <xcodebuild 에 더 줄 것…>
  local n="$1" log="$LOGS/xcodebuild-$kind-$1.log" rc t=$SECONDS; shift
  xcodebuild -project "$IOS/Keepers.xcodeproj" -scheme Keepers -derivedDataPath "$TMP/dd-$kind-$n" "$@" build > "$log" 2>&1; rc=$?
  echo "--- 경고와 오류"; grep -E "(warning|error): " "$log" | sed "s|${GITHUB_WORKSPACE:-/nowhere}/||g" | sort -u | head -n 100
  echo "--- $(tail -n 3 "$log" | tr '\n' ' ') ($((SECONDS - t))초)"
  if [ "$rc" -ne 0 ]; then tail -n 150 "$log"; fi
  return "$rc"
}
none() {         # none <설명> <찾는 글> <파일>: 하나라도 나오면 잘못이다
  local hit; hit=$(grep -E "$2" "$3" | sort -u | head -n 20)
  if [ -n "$hit" ]; then echo "있으면 안 되는 것 ($1):"; echo "$hit"; return 1; fi; echo "없음 ($1)"
}
scan() {         # scan <이름> <Keepers.app>
  local app="$2" ok=0 store=""; if [ "$1" != all ]; then store=store; fi
  python3 "$HERE/read.py" app "$app" "$1" $store || ok=1
  echo "아키텍처 $(lipo -archs "$app/Keepers"), 묶은 SDK $(plutil -extract DTSDKName raw "$app/Info.plist"), 가장 낮은 iOS $(plutil -extract MinimumOSVersion raw "$app/Info.plist")"
  nm -u "$app/Keepers" > "$TMP/nm.txt"; strings - "$app/Keepers" > "$TMP/strings.txt"
  if [ ! -s "$TMP/nm.txt" ] || [ ! -s "$TMP/strings.txt" ]; then echo "앱 속의 이름을 읽지 못해 살피지 못함"; ok=1; fi      # 읽지 못한 것을 '없음'으로 여기지 않게
  none '쓰는 까닭을 적어 내야 하는 API' 'NSUserDefaults|NSFileCreationDate|NSFileModificationDate|NSURLContentModificationDateKey|NSURLCreationDateKey|_stat$|_fstat$|_lstat$|_fstatat$|_getattrlist|_statfs|_statvfs|_mach_absolute_time|NSFileSystemFreeSize|NSFileSystemSize|NSURLVolume' "$TMP/nm.txt" || ok=1
  none '쓰는 까닭을 적어 내야 하는 API, 이름으로 부르는 것' 'systemUptime|activeInputModes|standardUserDefaults|UserDefaults' "$TMP/strings.txt" || ok=1
  none '시험용 고리와 Apple 이 공개하지 않은 이름' 'OREH_(OPEN|PROBE|BOX|FPS|NETTEST)|oreh-do|proc_pid_rusage|ProcessIdentifier|__orehN|__orehGL' "$TMP/strings.txt" || ok=1
  if [ -n "$store" ]; then
    grep -rl 'trial\.js' "$app/web" > "$TMP/trial.txt"; none "시험 앱에만 넣는 것(trial.js: 첫 화면의 '발열 점검' 단추)" . "$TMP/trial.txt" || ok=1      # '발열 점검'이라는 말로 찾지는 않는다: 같은 이름의 점검이 게임의 설정에도 있고, 그것은 정식 출시용에도 남는다
    (cd "$app/web" && find . -type d -name hub) > "$TMP/hub.txt"; none '대문' . "$TMP/hub.txt" || ok=1
  fi
  return "$ok"
}

if [ "$kind" = scan ]; then scan "$1" "$2"; exit; fi
for a in "$@"; do
  echo; echo "===== $a ($kind)"
  g="${a%-store}"; how=""; conf=Debug; store=""; if [ "$g" != all ]; then how="--only $g"; fi
  if [ "$kind" = phone ] || [ "$a" != "$g" ]; then conf=Release; if [ "$g" != all ]; then how="$how --release"; store=store; fi; fi
  pack "$how" || { bad="$bad $a"; continue; }
  if [ "$g" != all ] && ! grep -qF "OREH_ICON = AppIcon-$g" "$IOS/build/app.xcconfig"; then echo "다른 앱의 쪽지가 남아 있음"; bad="$bad $a"; continue; fi
  project || { bad="$bad $a"; continue; }
  if [ "$kind" = sim ]; then
    if make "$a" -configuration "$conf" -destination "platform=iOS Simulator,id=$OREH_DEV" ONLY_ACTIVE_ARCH=YES; then
      mkdir -p "$OREH_APPS/$a"; mv "$TMP/dd-$kind-$a/Build/Products/$conf-iphonesimulator/Keepers.app" "$OREH_APPS/$a/" && python3 "$HERE/read.py" app "$OREH_APPS/$a/Keepers.app" "$g" $store || bad="$bad $a"
    else bad="$bad $a"; fi
  else
    if make "$a" -configuration "$conf" -destination 'generic/platform=iOS' CODE_SIGNING_ALLOWED=NO; then scan "$a" "$TMP/dd-$kind-$a/Build/Products/Release-iphoneos/Keepers.app" || bad="$bad $a"; else bad="$bad $a"; fi
  fi
  rm -rf "$TMP/dd-$kind-$a"
done
if [ -n "$bad" ]; then echo "잘못된 것:$bad"; exit 1; fi
