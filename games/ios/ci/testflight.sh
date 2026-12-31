#!/bin/bash
# 게임 하나만 담은 앱을 실제 아이폰에 깔 수 있게 묶고, 서명하고, TestFlight 로 올린다. ios.yml 의 testflight 가 부른다.
# 서명하고 올리는 일은 아직 한 번도 돌려 보지 못했다(Apple 계정의 키가 없어서). 그 앞의 일(묶기, 이름표와 번호, 섞이면 안 되는 것 살피기)은 시험 실행이 OREH_DRY=1 로 늘 해 본다.
#   testflight.sh <all|g1|g2|g3>       all 은 방어선, 저격수, 무명을 하나씩 차례로. 하나가 잘못돼도 나머지는 마저 올리고, 잘못된 것이 있으면 1 로 끝난다
#   testflight.sh xcode                올릴 때 쓸 Xcode 의 자리만 찍는다. 시험 갈래(ios.yml 의 games)가 같은 것으로 묶어 켜 보는 데 쓴다
#
# 받는 값(환경):
#   ASC_KEY_ID, ASC_ISSUER_ID, ASC_KEY_P8, APPLE_TEAM_ID    저장소의 비밀(Secrets). 이 글은 값을 화면에 찍지 않는다. 열쇠 파일은 맥의 임시 폴더에만 두고, 어떻게 끝나든 지운다
#   OREH_ID_BASE   앱 이름표의 앞부분. 비었으면 com.orehoreh.keepers. App Store Connect 의 앱은 게임마다 하나씩이고 이름표는 <앞부분>.g1 / .g2 / .g3 이다
#   OREH_STORE     1 이면 정식 출시용(build.mjs --release). 아니면 시험용('발열 점검' 단추가 있고 이름 끝에 '시험'이 붙은 것)을 같은 이름표로 올린다: 시험하던 앱이 그대로 정식 앱으로 이어진다
#   OREH_VERSION   앱의 버전(1.0.0 처럼). 비었으면 project.yml 의 것
#   BUILD_NUMBER   빌드 번호. 앞에 올린 것보다 커야 한다
#   OREH_DRY       1 이면 연습이다: 열쇠 없이 묶어서 살피기만 하고, 서명하지도 올리지도 않는다
set -uo pipefail
export LC_ALL=en_US.UTF-8
HERE=$(cd "$(dirname "$0")" && pwd); IOS=$(dirname "$HERE"); TMP="${RUNNER_TEMP:-/tmp}"; KEY="$TMP/asc/AuthKey.p8"; base="${OREH_ID_BASE:-com.orehoreh.keepers}"; ver="${OREH_VERSION:-}"; dry="${OREH_DRY:-}"; team="${APPLE_TEAM_ID:-}"; how=""; bad=""
# Apple 은 요즘 Xcode 로 묶은 것만 받는다. 이 맥에 깔린 것 가운데 시험판이 아닌 가장 새것을 쓴다. 시험판은 'Xcode_27.3.app' 처럼 멀쩡한 이름으로도 이어져 있으므로 진짜 이름을 보고 거른다
x=$(for f in /Applications/Xcode_*.app; do readlink -f "$f"; done 2> /dev/null | grep -v -i -E 'beta|_rc|release_candidate|preview' | sort -u | sort -V | tail -n 1)
if [ "${1:-}" = xcode ]; then echo "${x:+$x/Contents/Developer}"; exit 0; fi
case "${1:-}" in all) list="g1 g2 g3" ;; g1 | g2 | g3) list="$1" ;; *) echo "::error::올릴 앱은 all, g1, g2, g3 가운데 하나입니다: ${1:-없음} (저장소 변수 IOS_TESTFLIGHT_APP)"; exit 1 ;; esac
if [ -n "$ver" ] && ! echo "$ver" | grep -qE '^[0-9]+(\.[0-9]+){1,2}$'; then echo "::error::앱의 버전은 1.0.0 처럼 숫자와 점으로만 적습니다: $ver (저장소 변수 IOS_VERSION)"; exit 1; fi
if [ "$dry" = 1 ]; then echo "연습입니다: 묶어서 살피기만 하고 올리지 않습니다"
else
  missing=""; for v in ASC_KEY_ID ASC_ISSUER_ID ASC_KEY_P8 APPLE_TEAM_ID; do if [ -z "${!v:-}" ]; then missing="$missing $v"; fi; done
  if [ -n "$missing" ]; then echo "::error::저장소의 비밀(Secrets)에 없는 것:$missing. games/ios/README.md 를 볼 것"; exit 1; fi
fi
if [ "${OREH_STORE:-}" = 1 ]; then how="--release"; echo "정식 출시용입니다"; else echo "시험용입니다('발열 점검' 단추가 있습니다)"; fi

if [ -n "$x" ]; then export DEVELOPER_DIR="$x/Contents/Developer"; fi
echo "$(xcodebuild -version | tr '\n' ' ')($(xcode-select -p)), iOS SDK $(xcrun --sdk iphoneos --show-sdk-version)"

trap 'rm -rf "$TMP/asc" "$TMP/export.plist"' EXIT
if [ "$dry" != 1 ]; then
umask 077; mkdir -p "$TMP/asc"; printf '%s\n' "$ASC_KEY_P8" > "$KEY"
cat > "$TMP/export.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>method</key><string>app-store-connect</string>
  <key>destination</key><string>upload</string>
  <key>signingStyle</key><string>automatic</string>
  <key>teamID</key><string>$team</string>
  <key>manageAppVersionAndBuildNumber</key><false/>
  <key>uploadSymbols</key><true/>
</dict>
</plist>
PLIST
fi

# 기록에서 경고와 오류, 마지막 몇 줄만 보인다: show <기록> <더 찾을 글>
show() { grep -E "(warning|error): |$2" "$1" | sort -u | head -n 50; tail -n 8 "$1"; }
told() { plutil -extract "ApplicationProperties.$1" raw "$2/Info.plist"; }      # 묶음(archive)에 적힌 값 하나
one() {
  local g="$1" id="$base.$1" arc="$TMP/$1.xcarchive"
  (cd "$IOS/.." && node ios/build.mjs --only "$g" $how | tail -n 5) || return 1
  if [ ! -d "$IOS/Keepers.xcodeproj" ]; then
    command -v xcodegen > /dev/null || HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_INSTALL_CLEANUP=1 HOMEBREW_NO_ENV_HINTS=1 brew install xcodegen
    (cd "$IOS" && xcodegen generate) || return 1
  fi
  # 먼저 서명 없이 묶고, 내보낼 때 Apple 이 맡아 주는 인증서로 서명한다: 이 맥에는 인증서도 프로비저닝 파일도 두지 않는다
  xcodebuild -project "$IOS/Keepers.xcodeproj" -scheme Keepers -configuration Release -destination 'generic/platform=iOS' -derivedDataPath "$TMP/dd-$g" -archivePath "$arc" \
    DEVELOPMENT_TEAM="$team" PRODUCT_BUNDLE_IDENTIFIER="$id" CURRENT_PROJECT_VERSION="$BUILD_NUMBER" ${ver:+"MARKETING_VERSION=$ver"} CODE_SIGNING_ALLOWED=NO archive > "$TMP/archive-$g.log" 2>&1 || { show "$TMP/archive-$g.log" 'ARCHIVE'; return 1; }
  show "$TMP/archive-$g.log" 'ARCHIVE'; rm -rf "$TMP/dd-$g"
  echo "묶인 앱: 이름표 $(told CFBundleIdentifier "$arc"), 버전 $(told CFBundleShortVersionString "$arc"), 빌드 $(told CFBundleVersion "$arc")"
  if [ "$(told CFBundleIdentifier "$arc")" != "$id" ]; then echo "묶인 앱의 이름표가 $id 가 아닙니다"; return 1; fi
  if [ "$(told CFBundleVersion "$arc")" != "$BUILD_NUMBER" ] || { [ -n "$ver" ] && [ "$(told CFBundleShortVersionString "$arc")" != "$ver" ]; }; then echo "묶인 앱의 버전이나 빌드 번호가 시킨 것(${ver:-project.yml 의 것}, $BUILD_NUMBER)과 다릅니다"; return 1; fi
  if [ -n "$how" ]; then bash "$HERE/build.sh" scan "$g" "$arc/Products/Applications/Keepers.app" || { echo "정식 출시용에 들어 있으면 안 되는 것이 있습니다"; return 1; }; fi
  if [ "$dry" = 1 ]; then echo "연습 끝: $id 를 올릴 수 있는 꼴로 묶음. 올리지 않음"; rm -rf "$arc"; return 0; fi
  xcodebuild -exportArchive -archivePath "$arc" -exportOptionsPlist "$TMP/export.plist" -exportPath "$TMP/export-$g" -allowProvisioningUpdates \
    -authenticationKeyPath "$KEY" -authenticationKeyID "$ASC_KEY_ID" -authenticationKeyIssuerID "$ASC_ISSUER_ID" > "$TMP/export-$g.log" 2>&1 || { show "$TMP/export-$g.log" 'error|EXPORT|[Uu]pload'; return 1; }
  show "$TMP/export-$g.log" 'EXPORT|[Uu]pload'
  echo "올림: $id 빌드 $BUILD_NUMBER. Apple 이 처리를 마치면(보통 한 시간 안) App Store Connect 의 TestFlight 에 나온다"
  rm -rf "$arc" "$TMP/export-$g"
}
for g in $list; do echo; echo "===== $g"; one "$g" || { echo "::error::$g 를 묶거나 올리지 못했습니다. 위의 기록을 볼 것"; bad="$bad $g"; }; done
if [ -n "$bad" ]; then echo "하지 못한 것:$bad"; exit 1; fi
