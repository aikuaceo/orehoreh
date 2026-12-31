#!/bin/bash
# 「지켜낸 사람들」 아이폰 앱을 GitHub 의 맥에 있는 시험기(시뮬레이터)에 깔고 켜 보는 시험.
#
#   smoke.sh <Keepers.app> <결과 폴더> <아이폰 시험기 UDID> [아이패드 시험기 UDID]
#
# 화면을 찍어 <결과 폴더>/shots 에, 앱이 남긴 기록을 <결과 폴더>/logs 에 두고, 무엇이 됐는지를 <결과 폴더>/result.txt 에 한 줄씩 적는다.
#   must    하나라도 안 되면 1로 끝난다: 깔기, 켜기, 대문이 열림, 바깥 주소가 막힘, 앱이 죽지 않음
#   should  안 돼도 끝까지 간다(결과에는 FAIL 로 남는다). 시험기의 사정으로 안 되는 것과 앱의 잘못을 사람이 보고 가려야 한다
# 손으로 누르는 일은 여기서 할 수 없다. 대신 시험용으로 묶은 앱이 받는 세 가지를 쓴다(App/GameViewController.swift 의 끝):
#   OREH_OPEN   처음 열 곳          OREH_PROBE=1   5초마다 화면의 사정을 한 줄로 적기          OREH_JS   화면에 시킬 일("초:자바스크립트" 를 @@ 로 잇기)
# 게임 안의 싸움은 게임에 들어 있는 '점검'(스스로 싸우기, shared/check.js)으로 연다.
set -u
export LC_ALL=en_US.UTF-8
APP="$1"; OUT="$2"; PHONE="$3"; PAD="${4:-}"
BID="${OREH_BUNDLE_ID:-com.orehoreh.keepers}"
SHOTS="$OUT/shots"; LOGS="$OUT/logs"; RESULT="$OUT/result.txt"
mkdir -p "$SHOTS" "$LOGS"; : > "$RESULT"
DEV="$PHONE"; LOG="$LOGS/none.err"; MARK=0; FATAL=0
ROOT="oreh://app"

say() { echo "[smoke $(date +%H:%M:%S)] $*"; }
# note <must|should> <이름> <PASS|FAIL> <설명>
note() { echo "$3 [$1] $2 - $4" | tee -a "$RESULT"; if [ "$3" = FAIL ] && [ "$1" = must ]; then FATAL=1; fi; }
# 앱이 남긴 기록에 그 글이 나올 때까지 기다린다: seen <글> <초>
seen() { local i=0; while [ "$i" -lt "$2" ]; do if [ -f "$LOG" ] && grep -qF -- "$1" "$LOG"; then return 0; fi; sleep 1; i=$((i + 1)); done; return 1; }
# 여기부터 새로 나온 줄만 보기: here 로 자리를 적고, fresh 로 그 뒤의 줄을 보고, seen_new 로 기다린다
here() { MARK=$(grep -c '' "$LOG" 2>/dev/null); MARK=${MARK:-0}; }
fresh() { tail -n +"$((MARK + 1))" "$LOG" 2>/dev/null; }
seen_new() { local i=0; while [ "$i" -lt "$2" ]; do if fresh | grep -qF -- "$1"; then return 0; fi; sleep 1; i=$((i + 1)); done; return 1; }
probe() { grep -F '살핌 {' "$LOG" 2>/dev/null | tail -1 | cut -c1-900; }
shot() { if xcrun simctl io "$DEV" screenshot --type=png "$SHOTS/$1.png" > /dev/null 2>&1; then say "찍음 $1"; else say "찍지 못함 $1"; fi; }
alive() { pgrep -f "$DEV/data/Containers/Bundle/Application/.*/Keepers.app/Keepers" > /dev/null 2>&1; }
# 앱을 (돌고 있으면 끄고) 새로 켠다: launch <이름> [처음 열 곳]   환경값 JS, NETTEST 를 함께 넘긴다
launch() {
  local name="$1" open="${2:-}"
  LOG="$LOGS/$name.err"; MARK=0
  xcrun simctl terminate "$DEV" "$BID" > /dev/null 2>&1; sleep 1
  if SIMCTL_CHILD_OREH_OPEN="$open" SIMCTL_CHILD_OREH_PROBE=1 SIMCTL_CHILD_OREH_NETTEST="${NETTEST:-0}" SIMCTL_CHILD_OREH_JS="${JS:-}" \
       xcrun simctl launch --stdout="$LOGS/$name.out" --stderr="$LOG" "$DEV" "$BID" > "$LOGS/$name.launch" 2>&1; then
    say "켬 $name ($(tr '\n' ' ' < "$LOGS/$name.launch")) ${open:+→ $open}"; return 0
  fi
  say "켜지 못함 $name: $(tr '\n' ' ' < "$LOGS/$name.launch")"; return 1
}
# 뒤로 보내기(설정 앱을 앞에 연다)와 다시 앞으로
away() { xcrun simctl launch "$DEV" com.apple.Preferences > /dev/null 2>&1 || say "설정 앱을 열지 못함"; }
back() { xcrun simctl launch "$DEV" "$BID" > /dev/null 2>&1 || say "앱을 앞으로 부르지 못함"; }
# 화면을 그리는 과정(WebContent)을 죽인다: 메모리가 모자라 아이폰이 죽였을 때와 같은 일이 앱에 일어난다
kill_web() {
  local p; p=$(pgrep -f 'CoreSimulator.*com\.apple\.WebKit\.WebContent' | tr '\n' ' ')
  if [ -z "$p" ]; then p=$(pgrep -f 'com\.apple\.WebKit\.WebContent' | tr '\n' ' '); fi
  say "화면 과정: ${p:-없음}"; if [ -n "$p" ]; then kill -9 $p 2> /dev/null; fi
}
# 시험기를 켠다(이미 켜져 있으면 다 켜질 때까지만 기다린다). 10분이 넘으면 그만둔다: boot <UDID> <기록 파일>
boot() {
  xcrun simctl bootstatus "$1" -b > "$2" 2>&1 &
  local pid=$! i=0
  while kill -0 "$pid" 2> /dev/null; do sleep 2; i=$((i + 2)); if [ "$i" -ge 600 ]; then kill "$pid" 2> /dev/null; say "시험기가 10분 안에 켜지지 않음"; return 1; fi; done
  wait "$pid"
}
# 게임의 첫 화면까지: title <파일 이름> <게임>
title() {
  if seen '"ready":true,"screen":"title"' 150; then sleep 4; shot "$1"; note should "$2-title" PASS "$(probe | cut -c1-330)"; return 0; fi
  shot "$1"; note should "$2-title" FAIL "150초 안에 첫 화면이 안 됨. 마지막 살핌: $(probe)"; return 1
}
finish() {
  say "기록 모으기"
  xcrun simctl spawn "$PHONE" log show --last 40m --style compact --predicate 'subsystem == "com.orehoreh.keepers"' > "$LOGS/oslog-phone.txt" 2>&1 || true
  ls -1 "$HOME/Library/Logs/DiagnosticReports" 2> /dev/null | grep -i -E 'keepers|webkit' > "$LOGS/crash-reports.txt" || true
  if grep -qi keepers "$LOGS/crash-reports.txt"; then
    note must no-crash FAIL "앱이 죽은 기록이 있음: $(grep -i keepers "$LOGS/crash-reports.txt" | tr '\n' ' ')"
    for f in "$HOME/Library/Logs/DiagnosticReports"/*[Kk]eepers*; do cp "$f" "$LOGS/" 2> /dev/null; done
  else
    note must no-crash PASS "앱이 죽은 기록(DiagnosticReports) 없음"
  fi
  echo; echo "===== 결과 ====="; cat "$RESULT"; echo "================"
  if [ "$FATAL" != 0 ]; then echo "꼭 돼야 하는 것 가운데 안 된 것이 있습니다."; exit 1; fi
  exit 0
}

# ── 0. 시험기를 켜고 앱을 깐다
say "아이폰 시험기 켜기 $PHONE"
if boot "$PHONE" "$LOGS/boot-phone.txt"; then tail -1 "$LOGS/boot-phone.txt"; else note must boot FAIL "$(tail -2 "$LOGS/boot-phone.txt" | tr '\n' ' ')"; finish; fi
if xcrun simctl install "$PHONE" "$APP" > "$LOGS/install-phone.txt" 2>&1; then note must install PASS "시험기에 앱을 깔았음"; else note must install FAIL "$(tail -3 "$LOGS/install-phone.txt" | tr '\n' ' ')"; finish; fi

# ── 1. 대문 → 대문의 게임 고르기 → 1안의 첫 화면 (한 번 켜서 이어 간다)
if NETTEST=1 JS='14:document.getElementById("games").scrollIntoView();"scrolled"@@22:document.querySelector("a.game.g1").click();"clicked"' launch 01-hub; then note must launch PASS "앱이 켜짐"; else note must launch FAIL "simctl launch 가 실패"; finish; fi
if seen "다 열림 $ROOT/hub/index.html" 60; then
  sleep 9; shot 01-hub
  if seen '"href":"oreh://app/hub/index.html"' 10; then note must hub-loaded PASS "$(probe | cut -c1-420)"; else note must hub-loaded FAIL "대문은 열렸다는데 살핌 줄이 없음"; fi
else
  shot 01-hub; note must hub-loaded FAIL "60초 안에 대문이 열리지 않음: $(tail -3 "$LOG" | tr '\n' ' ')"
fi
if seen '바깥 주소 시험: blocked' 20 && grep -qF '바깥 주소 막기 켜짐' "$LOG"; then note must net-blocked PASS "$(grep -F '바깥 주소 시험' "$LOG" | tail -1)"; else note must net-blocked FAIL "$(grep -F '바깥 주소' "$LOG" | tr '\n' ' ')"; fi
sleep 5; shot 02-hub-games
if seen "열기 $ROOT/g1/index.html" 25; then note should hub-to-game PASS "대문의 1안 링크를 누르니 새 웹 화면으로 1안이 열림"; else note should hub-to-game FAIL "$(grep -F '시킨 일' "$LOG" | tr '\n' ' ')"; fi
title 03-g1-title g1
if alive; then :; else note must alive-1 FAIL "앱 과정이 없음"; finish; fi
n=$(grep -F '살아 있는 웹 화면' "$LOG" | tail -1)
case "$n" in *"웹 화면 1개"*) note should old-webview-dropped PASS "대문에서 1안으로 옮긴 뒤: $n" ;; *) note should old-webview-dropped FAIL "대문에서 1안으로 옮긴 뒤: ${n:-줄 없음}" ;; esac

# ── 2. 뒤로 보냈다가 다시 앞으로
here; away
if seen_new '앞에서 물러남' 15; then
  sleep 14; shot 04-background
  n=$(fresh | grep -cF '살핌 {'); v=$(fresh | grep -o '"vis":"[a-z]*"' | sort | uniq -c | tr '\n' ' ')
  here; back
  if seen_new '앞에 있음' 15 && seen_new '"vis":"visible"' 20; then note should background PASS "뒤에 있던 14초 동안 살핌 ${n}줄(${v:-없음}), 앞으로 오니 다시 visible"; else note should background FAIL "다시 앞으로 오지 않음: $(fresh | tail -2 | tr '\n' ' ')"; fi
  sleep 2; shot 05-foreground
else
  note should background FAIL "뒤로 갔다는 줄이 없음"
fi

# ── 3. 화면 과정이 죽었을 때: 한 번은 같은 게임을 가볍게 다시 열고, 1분 안에 또 죽으면 대문으로
here; kill_web
if seen_new '화면 과정이 닫힘 (1번째' 20; then
  sleep 1; shot 06-reopened-toast
  if seen_new "열기 $ROOT/g1/index.html?q=low" 5; then
    note should reopen-lighter PASS "$(fresh | grep -F -e '닫힘' -e '열기' | tr '\n' ' ')"
    seen_new "다 열림 $ROOT/g1/index.html?q=low" 40; sleep 5; shot 07-g1-low
    here; kill_web
    if seen_new '1분 안에 또' 20 && seen_new "열기 $ROOT/hub/index.html" 5; then sleep 2; shot 08-hub-after-two; note should twice-to-hub PASS "$(fresh | grep -F -e '닫힘' -e '열기' | tr '\n' ' ')"; else shot 08-hub-after-two; note should twice-to-hub FAIL "$(fresh | tail -4 | tr '\n' ' ')"; fi
  else
    note should reopen-lighter FAIL "$(fresh | tail -4 | tr '\n' ' ')"
  fi
else
  note should reopen-lighter FAIL "화면 과정을 죽였는데 앱이 알아채지 못함: $(fresh | tail -3 | tr '\n' ' ')"
fi
if alive; then note should app-survives-web-death PASS "화면 과정이 두 번 죽어도 앱 과정은 살아 있음"; else note must alive-3 FAIL "앱 과정이 없음"; fi

# ── 4. 2안(세로)과 진동 길, 3안
if JS='4:navigator.vibrate(30);navigator.vibrate([20,40,20]);window.OrehPhone.buzz(JSON.stringify([[60,128],[40,0],[120,255]]));"buzzed "+typeof navigator.vibrate' launch 09-g2 'g2/index.html'; then
  title 09-g2-title g2
  if grep -qF '시킨 일의 답: buzzed function' "$LOG" && alive; then note should vibrate-path PASS "navigator.vibrate 와 OrehPhone.buzz 를 불러도 탈이 없음(시험기에는 진동 장치가 없어 울림은 확인 못 함)"; else note should vibrate-path FAIL "$(grep -F '시킨 일' "$LOG" | tr '\n' ' ')"; fi
fi
if launch 10-g3 'g3/index.html'; then title 10-g3-title g3; fi

# ── 5. 게임에서 '게임 고르기'(OrehPhone.home)로 대문에 돌아오기
if JS='6:window.OrehPhone.home();"home"' launch 11-home 'g3/index.html'; then
  if seen "열기 $ROOT/hub/index.html" 40 && seen "다 열림 $ROOT/hub/index.html" 30; then
    sleep 6; shot 11-home-hub; n=$(grep -F '살아 있는 웹 화면' "$LOG" | tail -1)
    case "$n" in *"웹 화면 1개"*) note should bridge-home PASS "3안에서 home() 을 부르니 대문으로 옴. $n" ;; *) note should bridge-home FAIL "대문으로는 왔으나 ${n:-웹 화면 수를 적은 줄이 없음}" ;; esac
  else
    shot 11-home-hub; note should bridge-home FAIL "$(tail -3 "$LOG" | tr '\n' ' ')"
  fi
fi

# ── 6. 결과 보내기 창, 그리고 바깥 링크는 사파리로
if JS='5:window.OrehPhone.share("「지켜낸 사람들」 점검 결과 (시험으로 띄운 글입니다)");"shared"@@15:location.href="https://example.com/";"link"' launch 12-share; then
  if seen "다 열림 $ROOT/hub/index.html" 60; then
    sleep 10; shot 12-share-sheet
    if grep -qF '시킨 일의 답: shared' "$LOG"; then note should share-sheet PASS "share() 를 부른 뒤의 화면을 찍음(12-share-sheet 를 눈으로 볼 것)"; else note should share-sheet FAIL "$(grep -F '시킨 일' "$LOG" | tr '\n' ' ')"; fi
    if seen '바깥 링크를 사파리로 넘김 example.com' 20; then sleep 6; shot 13-safari; note should link-to-safari PASS "$(grep -F -e '사파리' -e '물러남' "$LOG" | tr '\n' ' ')"; else shot 13-safari; note should link-to-safari FAIL "$(tail -3 "$LOG" | tr '\n' ' ')"; fi
  else
    note should share-sheet FAIL "대문이 열리지 않음"
  fi
fi

# ── 7. 뒤에 있는 동안 아이폰이 앱을 닫았다가 다시 열 때: 하던 게임의 첫 화면으로
if launch 14-restore-a 'g2/index.html' && seen "다 열림 $ROOT/g2/index.html" 60; then
  away; sleep 8; xcrun simctl terminate "$DEV" "$BID" > /dev/null 2>&1; sleep 2
  if launch 14-restore-b; then
    if seen "열기 $ROOT/g2/index.html" 30; then sleep 8; shot 14-restored; note should restore PASS "뒤에서 닫힌 뒤 다시 켜니 2안으로 열림. 쓰는 중에 꺼졌다는 줄: $(grep -cF '쓰는 중에 꺼졌음' "$LOG")"; else sleep 4; shot 14-restored; note should restore FAIL "처음 연 곳: $(grep -F '열기 ' "$LOG" | head -1)"; fi
  fi
fi

# ── 8. 점검(스스로 싸우기) 1분씩 세 게임: 싸움 화면까지 가는지, 게임을 옮길 때 앞 게임이 버려지는지
if launch 15-check 'g1/index.html?check=1&first=1&next=g2,g3'; then
  i=0; while [ "$i" -lt 44 ]; do
    sleep 11; i=$((i + 1)); shot "check-$(printf %02d "$i")"
    if grep -qF '점검 결과' "$LOG"; then break; fi
    if alive; then :; else say "앱 과정이 없음"; break; fi
  done
  sleep 3; shot check-result
  for pair in g1:battle g2:mission g3:field; do
    g=${pair%%:*}; s=${pair##*:}
    l=$(grep -E "\"href\":\"oreh://app/$g/[^\"]*\",\"ready\":true,\"screen\":\"$s\"" "$LOG" | tail -1)
    if [ -n "$l" ]; then note should "$g-battle" PASS "$(echo "$l" | sed 's/^.*살핌 //' | cut -c1-330)"; else note should "$g-battle" FAIL "싸움 화면($s)을 본 살핌 줄이 없음"; fi
  done
  if grep -qF '점검 결과' "$LOG"; then note should check-finished PASS "$(probe | cut -c1-420)"; else note should check-finished FAIL "$(( i * 11 ))초 안에 끝나지 않음. 마지막 살핌: $(probe)"; fi
  n=$(grep -F '살아 있는 웹 화면' "$LOG" | sed 's/^.*살아 있는/살아 있는/' | tr '\n' ' ')
  case "$n" in *"2개"* | *"3개"* | *"4개"* | "") note should check-webviews FAIL "게임을 옮긴 뒤: ${n:-줄 없음}" ;; *) note should check-webviews PASS "게임을 옮길 때마다: $n" ;; esac
  echo "--- 점검하는 동안 본 화면(몇 번 보았나)"; grep -o '"href":"[^"]*","ready":[a-z]*,"screen":"[^"]*"' "$LOG" | sed 's/?[^"]*"/"/' | sort | uniq -c
  echo "--- 싸움 화면에서 1초에 그린 장수(시험기의 값이라 실제 전화기와는 다르다)"
  for g in g1 g2 g3; do echo "$g: $(grep -E "\"href\":\"oreh://app/$g/[^\"]*\",\"ready\":true,\"screen\":\"(battle|mission|field)\"" "$LOG" | grep -o '"fps":[0-9]*' | sed 's/"fps"://' | tr '\n' ' ')"; done
fi
xcrun simctl terminate "$DEV" "$BID" > /dev/null 2>&1

# ── 9. 아이패드
if [ -n "$PAD" ]; then
  DEV="$PAD"; say "아이패드 시험기 켜기 $PAD"
  boot "$PAD" "$LOGS/boot-pad.txt"; tail -1 "$LOGS/boot-pad.txt"
  if xcrun simctl install "$PAD" "$APP" > "$LOGS/install-pad.txt" 2>&1; then
    if launch pad-01-hub && seen "다 열림 $ROOT/hub/index.html" 60; then sleep 10; shot pad-01-hub; note should pad-hub PASS "$(probe | cut -c1-330)"; else shot pad-01-hub; note should pad-hub FAIL "$(tail -2 "$LOG" | tr '\n' ' ')"; fi
    if launch pad-02-g3 'g3/index.html'; then title pad-02-g3-title pad-g3; fi
    xcrun simctl terminate "$PAD" "$BID" > /dev/null 2>&1
    xcrun simctl spawn "$PAD" log show --last 15m --style compact --predicate 'subsystem == "com.orehoreh.keepers"' > "$LOGS/oslog-pad.txt" 2>&1 || true
  else
    note should pad-install FAIL "$(tail -3 "$LOGS/install-pad.txt" | tr '\n' ' ')"
  fi
fi
finish
