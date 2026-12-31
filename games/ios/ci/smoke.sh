#!/bin/bash
# 「지켜낸 사람들」 아이폰 앱을 GitHub 의 맥에 있는 시험기(시뮬레이터)에 깔고 켜 보는 시험. 한 번에 한 가지 일만 하고, 일마다 정해 둔 시간 안에 끝난다.
#
#   smoke.sh boot                  시험기를 켜고 앱을 깐다. 파수꾼(guard.sh)도 이때 세운다
#   smoke.sh hub                   대문이 뜨는지, 바깥 주소가 막히는지, 대문에서 게임을 고르면 앞의 웹 화면이 버려지는지
#   smoke.sh background            뒤로 보내면 멈추고 앞으로 오면 이어지는지       (hub 다음에)
#   smoke.sh webdeath              게임을 그리던 과정이 죽으면 한 번은 가볍게 다시 열고, 곧 또 죽으면 대문으로 가는지      (background 다음에)
#   smoke.sh bridge                다리(진동, 게임 고르기, 결과 보내기)와 바깥 링크
#   smoke.sh restore               뒤에 있는 동안 닫힌 앱을 다시 켜면 하던 게임으로 가는지, 놀던 기록이 남는지
#   smoke.sh game <g1|g2|g3>       그 게임의 첫 화면까지, 그리고 게임에 들어 있는 '점검'(스스로 싸우기, shared/check.js)으로 싸움까지
#   smoke.sh finish                결과를 모아 찍는다. 안 된 것이 하나라도 있으면 1 로 끝난다
#
# 받는 값(환경): OREH_OUT 결과 폴더, OREH_APP 묶은 Keepers.app, OREH_DEV 시험기의 번호(UDID)
# 화면은 shots/, 앱이 남긴 줄은 logs/, 된 것과 안 된 것은 result.txt 에 한 줄씩 남는다.
# 손으로 누르는 일은 여기서 할 수 없다. 대신 시험용으로 묶은 앱이 받는 것을 쓴다(App/GameViewController.swift 의 끝):
#   OREH_OPEN 처음 열 곳   OREH_PROBE=1 5초마다 화면의 사정 적기   OREH_BOX=1 화면에 시킬 일을 파일로 받기(아래의 ask)   OREH_NETTEST=1 바깥 주소가 막히는지
#   OREH_FPS 1초에 그 장수까지만 그리기. 셈틀 3개짜리 맥에서 3D 게임이 마음껏 그리면 다른 일(찍기, GitHub 와 말하기)이 모두 멈춘다. 그래서 여기서 잰 장수는 게임의 빠르기가 아니다
set -u
export LC_ALL=en_US.UTF-8
HERE=$(cd "$(dirname "$0")" && pwd)
OUT="$OREH_OUT"; DEV="$OREH_DEV"; APP="${OREH_APP:-}"; BID="${OREH_BUNDLE_ID:-com.orehoreh.keepers}"
SHOTS="$OUT/shots"; LOGS="$OUT/logs"; STATE="$OUT/state"; RESULT="$OUT/result.txt"; ROOT="oreh://app"
mkdir -p "$SHOTS" "$LOGS" "$STATE"; touch "$RESULT"
LOG=$(cat "$STATE/log" 2> /dev/null); LOG="${LOG:-$LOGS/none.err}"; MARK=0; END=$((SECONDS + 600)); FPS="${OREH_TEST_FPS:-15}"
if [ "$(uname)" = Darwin ]; then sudo renice -n -20 -p $$ > /dev/null 2>&1; fi      # 이 시험과 여기서 부르는 명령이 게임에 밀려나지 않게

say() { echo "[smoke $(date +%H:%M:%S)] $*"; }
note() { echo "$2 $1 - $3" | tee -a "$RESULT"; }                              # note <이름> <PASS|FAIL> <설명>
# 맥에는 timeout 이 없다. 정한 시간이 지나면 명령을 끝낸다: lim <초> <명령…>
lim() { perl -e 'alarm shift @ARGV; exec @ARGV; exit 127' "$@"; }
sim() { local t="$1"; shift; lim "$t" xcrun simctl "$@"; }                     # sim <초> <simctl 의 일…>  : 시험기에 시키는 일은 모두 이것을 거친다(맥이 바쁘면 simctl 이 영영 답하지 않을 때가 있다)
within() { END=$((SECONDS + $1)); }                                            # 이 일을 통틀어 쓸 수 있는 시간
starved() { [ -s "$STATE/starved" ]; }

# ── 앱이 남긴 줄 읽기.  here 로 자리를 적어 두면 그 뒤에 나온 줄만 본다
here() { MARK=$(grep -c '' "$LOG" 2> /dev/null); MARK=${MARK:-0}; }
fresh() { tail -n +"$((MARK + 1))" "$LOG" 2> /dev/null; }
# seen <글> <초>: 그 글이 나올 때까지 기다린다. 일에 정한 시간이 다 됐거나 파수꾼이 게임을 껐으면 그만둔다
seen() { local t=$((SECONDS + $2)); while :; do if fresh | grep -qF -- "$1"; then return 0; fi; if [ "$SECONDS" -ge "$t" ] || [ "$SECONDS" -ge "$END" ] || starved; then return 1; fi; sleep 1; done; }
tell() { fresh | grep -F "$@" | cut -c1-240 | tail -6 | tr '\n' ' '; }           # 그 글이 든 줄 몇 개를 한 줄로
probe() { fresh | grep -F '살핌 {' | tail -1 | cut -c1-"${1:-700}"; }
webpid() { python3 "$HERE/read.py" last pid "$LOG" | cut -d/ -f1; }              # 지금 웹 화면을 그리는 과정의 번호
gpupid() { python3 "$HERE/read.py" last pid "$LOG" | cut -d/ -f2; }
ask() {                                                                         # 지금 화면에 시킨다: ask <자바스크립트> <초>.  답이 올 때까지 기다린다. 그 뒤로는 시킨 다음에 나온 줄만 본다
  local box; box=$(grep -F '[oreh] 상자 ' "$LOG" 2> /dev/null | tail -1 | cut -d' ' -f3-); here
  if [ -z "$box" ]; then say "시킬 일을 놓을 자리를 모름"; return 1; fi
  printf '%s' "$1" > "$box.new" && mv "$box.new" "$box"; seen '시킨 일의 답: ' "$2"
}
lives() { [ "${1:-0}" -gt 1 ] 2> /dev/null && kill -0 "$1" 2> /dev/null; }
cpu() { ps -o time= -p "$1" 2> /dev/null | awk -F: '{s = 0; for (i = 1; i <= NF; i++) s = s * 60 + $i; printf "%.2f", s}'; }      # 그 과정이 지금까지 쓴 셈 시간(초)
apppid() { pgrep -f "$DEV/data/Containers/Bundle/Application/.*/Keepers\.app/Keepers" 2> /dev/null | head -1; }
mem() { local m; m=$(python3 "$HERE/read.py" last mem "$LOG"); echo "앱/웹 화면/그림 ${m:-?}MB"; }      # 세 과정이 지금 쥔 메모리

# 맥이 숨을 돌릴 때까지 기다린다: calm <가장 길게, 초>.  셈틀 3개면 모두 300%. 맨 뒤로 물린 일꾼(차례 10 아래)은 우리를 막지 않으므로 세지 않는다
calm() { local t0=$SECONDS k; while :; do k=$(ps -Axo pri,pcpu 2> /dev/null | awk '$1 > 10 {s += $2} END {printf "%d", s}'); if [ "${k:-999}" -le 170 ] || [ $((SECONDS - t0)) -ge "$1" ]; then break; fi; sleep 5; done; say "맥이 쓰는 셈틀 ${k:-?}% ($((SECONDS - t0))초 기다림)"; }

# 화면을 찍고, 텅 비었는지도 본다: shot <이름> [몇 번까지].  찍지 못했거나 비었으면 5초 뒤에 다시 찍고, 끝내 안 되면 1
shot() {
  local f="$SHOTS/$1.png" s k=0 rc=1
  while [ "$k" -lt "${2:-3}" ]; do
    k=$((k + 1)); if [ "$k" -gt 1 ]; then if [ "$SECONDS" -ge "$END" ]; then break; fi; sleep 5; fi
    if sim 45 io "$DEV" screenshot --type=png "$f" > "$LOGS/screenshot.txt" 2>&1 && [ -s "$f" ]; then
      s=$(lim 30 python3 "$HERE/read.py" look "$f" 2>&1); rc=$?; say "찍음 $1 ($(echo "$s" | tail -1))"; if [ "$rc" = 0 ]; then return 0; fi
    else
      rc=1; say "찍지 못함 $1 (${k}번째): $(tail -1 "$LOGS/screenshot.txt" | cut -c1-200)"
    fi
  done
  return "$rc"
}
# 앱을 (돌고 있으면 끄고) 새로 켠다: launch <이름> <처음 열 곳, 비우면 앱이 정한다>
launch() {
  local k; LOG="$LOGS/$1.err"; MARK=0; echo "$LOG" > "$STATE/log"
  sim 30 terminate "$DEV" "$BID" > /dev/null 2>&1; sleep 1
  for k in 1 2; do
    : > "$LOG"
    if lim 90 env SIMCTL_CHILD_OREH_OPEN="$2" SIMCTL_CHILD_OREH_PROBE=1 SIMCTL_CHILD_OREH_BOX=1 SIMCTL_CHILD_OREH_FPS="$FPS" SIMCTL_CHILD_OREH_NETTEST="${NETTEST:-0}" \
         xcrun simctl launch --stdout="$LOGS/$1.out" --stderr="$LOG" "$DEV" "$BID" > "$LOGS/$1.launch" 2>&1; then
      say "켬 $1 ($(tr '\n' ' ' < "$LOGS/$1.launch")) ${2:+→ $2}"; return 0
    fi
    say "켜지 못함 $1 (${k}번째): $(tail -3 "$LOGS/$1.launch" | tr '\n' ' ')"; sleep 5
  done
  return 1
}
# 앱이 줄을 하나도 남기지 않았을 때만: 시험기의 기록에서 마지막 2분을 45초 안에 찾아 본다(오래 뒤지면 맥이 느려진다)
why() { if [ -s "$LOG" ]; then return; fi; say "앱이 남긴 줄이 없음. 시험기의 기록:"; sim 45 spawn "$DEV" log show --last 2m --style compact --predicate 'process == "Keepers" OR (process == "SpringBoard" AND eventMessage CONTAINS "com.orehoreh.keepers")' 2>&1 | cut -c1-260 | tail -40 | tee "$LOGS/system-$(date +%H%M%S).txt"; }
away() { sim 60 launch "$DEV" com.apple.Preferences > /dev/null 2>&1 || say "설정 앱을 열지 못함"; }         # 뒤로 보내기: 설정 앱을 앞에 연다
back() { sim 60 launch "$DEV" "$BID" > /dev/null 2>&1 || say "앱을 앞으로 부르지 못함"; }
# 웹 화면을 그리는 과정만 골라 죽인다: 메모리가 모자라 아이폰이 죽였을 때와 같은 일이 앱에 일어난다
killweb() { local p; p=$(webpid); if lives "$p"; then kill -9 "$p" && say "웹 화면 과정 $p 를 죽임"; else say "죽일 웹 화면 과정을 찾지 못함(${p:-없음})"; fi; }

# 시험과 상관없는 시험기 속 일꾼(위젯, 시리, 건강, 뉴스 …)을 내보낸다: hush <가장 길게, 초>.  이름은 sim.py 가 골라, 맥을 많이 쓰는 것부터 적어 두었다.
# 갓 만든 시험기는 처음 켜질 때 이들이 한꺼번에 돌아 맥의 셈틀과 메모리를 다 써 버린다(위젯 하나에 250MB, 수십 개). 두 번 부르면 앞에서 못 내보낸 것만 다시 해 본다
hush() {
  local k n=0 p="" t0=$SECONDS f="$LOGS/hush.txt" had; had=$(grep -s '^나감' "$f" | cut -d' ' -f2); : > "$f.new"
  for k in $(cat "$LOGS/quiet.txt" 2> /dev/null); do
    if echo "$had" | grep -qxF -- "$k"; then echo "나감 $k" >> "$f.new"; continue; fi
    if [ $((SECONDS - t0)) -ge "$1" ]; then echo "못 함 $k: 시간이 다 됨" >> "$f.new"; continue; fi
    ( if m=$(sim 25 spawn "$DEV" launchctl bootout "system/$k" 2>&1) || m=$(sim 25 spawn "$DEV" launchctl remove "$k" 2>&1); then echo "나감 $k"; else echo "못 함 $k: $(echo "$m" | tail -1 | cut -c1-140)"; fi >> "$f.new" ) &
    p="$p $!"; n=$((n + 1)); if [ $((n % 4)) = 0 ]; then wait $p; p=""; fi
  done
  if [ -n "$p" ]; then wait $p; fi; mv "$f.new" "$f"
  say "시험기에서 내보낸 일꾼 $(grep -c '^나감' "$f")개, 못 한 것 $(grep -c '^못 함' "$f")개 ($((SECONDS - t0))초). $(grep -m1 '^못 함' "$f")"
}

# ── 하는 일
part_boot() {
  local k t0; within 840
  # GitHub 와 말을 주고받는 과정이 밀려나지 않게 앞세우고, 묶기를 마치고 남아 있는 것들을 내보낸다
  sudo renice -n -20 -p $(pgrep -f 'Runner\.(Listener|Worker)') > /dev/null 2>&1; pkill -f 'SWBBuildService|XCBBuildService|SourceKitService' 2> /dev/null
  rm -f "$STATE/stop" "$STATE/starved"; nohup sudo nice -n -20 bash "$HERE/guard.sh" "$OUT" < /dev/null > /dev/null 2>&1 &
  for k in 1 2; do
    t0=$SECONDS; say "시험기 켜기 $DEV (${k}번째)"
    if ! sim 150 boot "$DEV" > "$LOGS/boot.txt" 2>&1; then say "켜라는 말에 $(tail -2 "$LOGS/boot.txt" | tr '\n' ' ' | cut -c1-240)"; fi
    if [ "$k" = 1 ]; then hush 90; fi                                           # 일꾼을 내보낸 탓에 켜지지 않는 것이라면 두 번째에는 그냥 켠다
    if sim 300 bootstatus "$DEV" -b >> "$LOGS/boot.txt" 2>&1; then if [ "$k" = 1 ]; then hush 60; fi; break; fi
    say "켜지지 않음: $(tail -3 "$LOGS/boot.txt" | tr '\n' ' ')"
    if [ "$k" = 2 ]; then note boot FAIL "시험기가 켜지지 않음: $(tail -2 "$LOGS/boot.txt" | tr '\n' ' ')"; return; fi
    sim 60 shutdown "$DEV" > /dev/null 2>&1
  done
  note boot PASS "시험기가 $((SECONDS - t0))초 만에 켜짐"
  calm 120                                                                      # 처음 켜진 시험기는 한동안 뒤에서 제 일을 한다
  t0=$SECONDS
  if sim 240 install "$DEV" "$APP" > "$LOGS/install.txt" 2>&1; then note install PASS "앱을 $((SECONDS - t0))초 만에 깔았음"; touch "$STATE/ready"; else note install FAIL "$(tail -3 "$LOGS/install.txt" | tr '\n' ' ')"; fi
}

part_hub() {
  local p q k; calm 90; within 420
  if NETTEST=1 launch 01-hub 'hub/index.html'; then note launch PASS "앱이 켜짐"; else note launch FAIL "$(tail -2 "$LOGS/01-hub.launch" | tr '\n' ' ')"; return; fi
  if seen "다 열림 $ROOT/hub/index.html" 150 && seen '"href":"oreh://app/hub/index.html"' 20; then
    sleep 3; if shot 01-hub; then note hub PASS "대문이 뜸. $(probe 420)"; else note hub FAIL "대문은 열렸다는데 화면이 비었거나 찍지 못함. $(probe 420)"; fi
  else
    shot 01-hub 1; why; note hub FAIL "대문이 열리지 않음: $(fresh | tail -4 | cut -c1-240 | tr '\n' ' ')"; return
  fi
  if seen '바깥 주소 시험: blocked' 15 && fresh | grep -qF '바깥 주소 막기 켜짐'; then note no-internet PASS "$(tell '바깥 주소')"; else note no-internet FAIL "$(tell '바깥 주소')"; fi
  if ask 'document.getElementById("games").scrollIntoView();"scrolled"' 30; then sleep 2; shot 02-hub-games; fi
  p=$(webpid)
  if ask 'document.querySelector("a.game.g1").click();"clicked"' 30 && seen "열기 $ROOT/g1/index.html" 30; then note hub-to-game PASS "대문의 1안 그림을 누르니 새 웹 화면으로 1안이 열림"; else note hub-to-game FAIL "$(tell '시킨 일')"; return; fi
  if seen '"href":"oreh://app/g1/index.html","ready":true,"screen":"title"' 150; then sleep 3; shot 03-g1-from-hub; fi
  q=$(webpid); seen '살아 있는 웹 화면 ' 15; k=0; while lives "$p" && [ "$k" -lt 20 ]; do k=$((k + 1)); sleep 1; done
  if fresh | grep -F '살아 있는 웹 화면' | tail -1 | grep -qF '웹 화면 1개' && ! lives "$p" && [ "$p" != "$q" ]; then note old-game-dropped PASS "대문의 과정 $p 는 사라지고 1안의 과정 $q 만 남음. 메모리: $(mem)"; else note old-game-dropped FAIL "앞의 과정 $p $(lives "$p" && echo '살아 있음' || echo '사라짐'), 지금 $q, $(tell '살아 있는 웹 화면')"; fi
}

part_background() {
  local p a b n f0 f1; within 150; p=$(webpid); f0=$(python3 "$HERE/read.py" last n "$LOG"); here; away
  if ! seen '앞에서 물러남' 30; then note background FAIL "뒤로 갔다는 줄이 없음"; return; fi
  sleep 7; a=$(cpu "$p"); shot 04-background 1; sleep 8; b=$(cpu "$p"); n=$(fresh | grep -cF '살핌 {'); here; back
  if seen '앞에 있음' 30 && seen '"vis":"visible"' 30; then
    sleep 6; f1=$(python3 "$HERE/read.py" last n "$LOG"); shot 05-foreground
    if awk "BEGIN {exit !(${b:-9} - ${a:-0} < 1)}"; then note background PASS "뒤에 있던 동안 웹 화면 과정이 쓴 셈 시간 ${a}초→${b}초(멈춰 있음), 앞으로 오니 이어서 그림: $f0 → $f1"; else note background FAIL "뒤에 있는데도 웹 화면 과정이 일을 함: ${a}초→${b}초, 살핌 ${n}줄"; fi
  else
    note background FAIL "다시 앞으로 오지 않음: $(fresh | tail -3 | cut -c1-240 | tr '\n' ' ')"
  fi
}

part_webdeath() {
  local a k; within 200; a=$(apppid); here; killweb
  if seen '화면 과정이 닫힘 (1번째' 30 && seen "열기 $ROOT/g1/index.html?q=low" 10; then
    sleep 1; shot 06-reopened-toast; note reopen-lighter PASS "$(tell -e '닫힘' -e '열기')"
  else
    note reopen-lighter FAIL "$(fresh | tail -4 | cut -c1-240 | tr '\n' ' ')"; return
  fi
  seen '"href":"oreh://app/g1/index.html?q=low","ready":true' 40; shot 07-g1-lighter; here; killweb
  if seen '화면 과정이 닫힘' 25 && ! fresh | grep -qF '1분 안에 또'; then say "다시 여는 데 1분이 넘어 앱이 처음으로 셈. 바로 한 번 더"; here; seen '살핌 {"href":"oreh://app/g1/' 40; here; killweb; fi
  if seen '1분 안에 또' 25 && seen "다 열림 $ROOT/hub/index.html" 40; then sleep 3; shot 08-hub-after-two; note twice-to-hub PASS "$(tell -e '닫힘' -e '열기')"; else shot 08-hub-after-two; note twice-to-hub FAIL "$(fresh | tail -4 | cut -c1-240 | tr '\n' ' ')"; fi
  k=$(apppid); if [ -n "$a" ] && [ "$a" = "$k" ]; then note app-survives PASS "그동안 앱(과정 $a)은 한 번도 꺼지지 않음"; else note app-survives FAIL "앱 과정이 ${a:-없음} 에서 ${k:-없음} 으로 바뀜"; fi
}

part_bridge() {
  local n; within 380
  if ! { launch 11-bridge 'g2/index.html' && seen '"ready":true,"screen":"title"' 150; }; then note bridge-calls FAIL "2안이 열리지 않음: $(fresh | tail -3 | cut -c1-240 | tr '\n' ' ')"; return; fi
  if ask 'var P=window.OrehPhone;[navigator.vibrate(30),navigator.vibrate([20,40,20]),navigator.vibrate(0),P.buzz(JSON.stringify([[60,128],[40,0],[120,255]])),P.awake(true),typeof P.status,typeof P.share,typeof P.checking,Object.keys(JSON.parse(P.status())).join("+")].join(" ")' 30 \
     && fresh | grep -qF '시킨 일의 답: true true true' && [ -n "$(apppid)" ]; then note bridge-calls PASS "$(tell '시킨 일의 답: true') (시험기에는 진동 장치가 없어 울림은 확인 못 함)"; else note bridge-calls FAIL "$(tell '시킨 일')"; fi
  if ask 'window.OrehPhone.home();"home"' 30 && seen "다 열림 $ROOT/hub/index.html" 90; then
    seen '살아 있는 웹 화면' 15; sleep 2; shot 11-home-hub; n=$(fresh | grep -F '살아 있는 웹 화면' | tail -1)
    case "$n" in *"웹 화면 1개"*) note bridge-home PASS "2안에서 home() 을 부르니 대문으로 옴. $n" ;; *) note bridge-home FAIL "대문으로는 왔으나 ${n:-웹 화면 수를 적은 줄이 없음}" ;; esac
  else shot 11-home-hub 1; note bridge-home FAIL "$(fresh | tail -4 | cut -c1-240 | tr '\n' ' ')"; return; fi
  if ask 'window.OrehPhone.share("「지켜낸 사람들」 점검 결과 (시험으로 띄운 글입니다)");"shared"' 30; then
    sleep 8; if shot 12-share-sheet; then note share-sheet PASS "share() 를 부른 뒤의 화면을 찍음(12-share-sheet 를 눈으로 볼 것)"; else note share-sheet FAIL "보내기 창을 찍지 못함"; fi
  else note share-sheet FAIL "$(tell '시킨 일')"; fi
  if ask 'location.href="https://example.com/";"link"' 30 && seen '바깥 링크를 사파리로 넘김 example.com' 30 && seen '앞에서 물러남' 40; then
    sleep 8; shot 13-safari; note link-to-safari PASS "$(tell -e '사파리' -e '물러남') (13-safari 를 눈으로 볼 것)"
  else shot 13-safari 1; note link-to-safari FAIL "$(fresh | tail -3 | cut -c1-240 | tr '\n' ' ')"; fi
}

part_restore() {
  within 300
  if ! { launch 14-restore-a 'g2/index.html' && seen '"ready":true,"screen":"title"' 150 && ask 'localStorage.setItem("oreh.smoke","kept");"saved"' 30; }; then note restore FAIL "2안이 열리지 않음: $(fresh | tail -2 | cut -c1-240 | tr '\n' ' ')"; return; fi
  sleep 3; away; seen '앞에서 물러남' 30; sleep 8; sim 30 terminate "$DEV" "$BID" > /dev/null 2>&1; sleep 2
  if launch 14-restore-b '' && seen '"ready":true,"screen":"title"' 150; then
    if grep -F '열기 ' "$LOG" | head -1 | grep -qF "$ROOT/g2/index.html"; then note restore PASS "뒤에서 닫힌 뒤 다시 켜니 하던 2안으로 열림"; else note restore FAIL "처음 연 곳: $(grep -F '열기 ' "$LOG" | head -1)"; fi
    sleep 2; shot 14-restored
    if ask '"smoke="+localStorage.getItem("oreh.smoke")' 30 && fresh | grep -qF '시킨 일의 답: smoke=kept'; then note saves-kept PASS "앱을 껐다 켜도 저장이 남음(localStorage)"; else note saves-kept FAIL "$(tell '시킨 일의 답')"; fi
  else note restore FAIL "다시 켜지지 않음: $(fresh | tail -3 | cut -c1-240 | tr '\n' ' ')"; fi
}

part_game() {
  local g="$1" s i=0 n t0 r a pics=""; case "$g" in g1) s=battle ;; g2) s=mission ;; *) s=field ;; esac
  # ① 첫 화면
  sim 30 terminate "$DEV" "$BID" > /dev/null 2>&1; calm 90; within 240
  if ! launch "20-$g-title" "$g/index.html"; then note "$g-title" FAIL "앱이 켜지지 않음"; return; fi; t0=$SECONDS
  if seen '"ready":true,"screen":"title"' 150; then
    t0=$((SECONDS - t0)); sleep 6; if shot "20-$g-title"; then note "$g-title" PASS "${t0}초 만에 첫 화면. 메모리: $(mem). $(probe 520)"; else note "$g-title" FAIL "첫 화면이라는데 화면이 비었거나 찍지 못함. $(probe 520)"; fi
  else shot "20-$g-title" 1; why; note "$g-title" FAIL "첫 화면이 되지 않음. 마지막 살핌: $(probe)"; fi
  # ② 싸움: 2분 동안 스스로 싸우게 하고 10초쯤마다 찍는다. 찍기 앞과 뒤에 모두 싸움의 시계가 흐르고 있었던 그림만 '싸우는 그림'으로 친다
  within 390
  if ! launch "30-$g-battle" "$g/index.html?check=2&first=1"; then note "$g-battle" FAIL "앱이 켜지지 않음"; return; fi
  if seen "\"ready\":true,\"screen\":\"$s\"" 180; then
    while [ "$i" -lt 12 ] && ! fresh | grep -qF '점검 결과' && [ "$SECONDS" -lt "$END" ] && ! starved; do
      i=$((i + 1)); n="31-$g-battle-$(printf %02d "$i")"
      if a=$(python3 "$HERE/read.py" fighting "$g" "$LOG") && shot "$n" 1; then
        sleep 6; if r=$(python3 "$HERE/read.py" fighting "$g" "$LOG"); then pics="$pics $n"; say "싸우는 그림 $n: 찍기 앞 $a, 찍은 뒤 $r"; fi
        if [ "$pics" = " $n" ]; then say "싸우는 동안의 메모리: $(mem)"; fi
      else sleep 5; fi
    done
  fi
  r=$(python3 "$HERE/read.py" battle "$g" "$LOG"); if [ $? = 0 ] && [ -n "$pics" ]; then note "$g-battle" PASS "$r. 싸우는 그림:$pics"; else shot "31-$g-battle-last" 1; note "$g-battle" FAIL "$r. 싸우는 그림:${pics:- 없음}"; fi
  seen '점검 결과' 75; sleep 3; shot "32-$g-result"
  if fresh | grep -qF '점검 결과'; then note "$g-check-finished" PASS "점검이 끝까지 돌아 결과표가 뜸"; else note "$g-check-finished" FAIL "점검이 끝나지 않음. 마지막 살핌: $(probe)"; fi
}

part_finish() {
  local n; within 150; touch "$STATE/stop"
  echo "===== 화면마다: 그린 장수, 오류, 경고"; python3 "$HERE/read.py" pages $(ls "$LOGS"/*.err 2> /dev/null)
  echo "===== 맥의 사정"; python3 "$HERE/read.py" load "$LOGS/load.txt"
  echo "===== 무엇이 맥을 썼나(1분에 한 번. * 는 시험기 속의 것)"; head -90 "$LOGS/procs.txt" 2> /dev/null
  echo "===== 시험기에서 내보낸 일꾼"; grep -c '^나감' "$LOGS/hush.txt" 2> /dev/null; grep '^못 함' "$LOGS/hush.txt" 2> /dev/null | head -8
  echo "===== 스스로 죽은 기록(DiagnosticReports)"; n=$HOME/Library/Logs/DiagnosticReports; cp "$n"/*[Kk]eepers*.ips "$n"/*WebKit*.ips "$LOGS/" 2> /dev/null; python3 "$HERE/read.py" crash "$LOGS" "$n" /Library/Logs/DiagnosticReports
  if ls "$LOGS"/*[Kk]eepers*.ips "$LOGS"/*WebKit*.ips > /dev/null 2>&1; then note no-crash FAIL "앱이나 웹 화면이 스스로 죽은 기록이 있음"; else note no-crash PASS "앱도 웹 화면도 스스로 죽은 기록이 없음"; fi
  for n in "$STATE"/going-*; do if [ -e "$n" ]; then n=$(basename "$n"); note "${n#going-}" FAIL "정한 시간이 지나 도중에 잘림"; fi; done
  if ls "$STATE"/starved* > /dev/null 2>&1; then note mac-held-up FAIL "$(cat "$STATE"/starved* | tr '\n' ' ')"; fi
  if grep -qs '화면 오류: ' "$LOGS"/*.err; then note no-page-errors FAIL "화면 안에서 난 오류 $(cat "$LOGS"/*.err | grep -c '화면 오류: ')줄(위의 '화면마다'를 볼 것)"; else note no-page-errors PASS "화면 안에서 난 오류(console.error, 잡지 못한 오류)가 한 줄도 없음"; fi
  sim 60 shutdown "$DEV" > /dev/null 2>&1                                        # 시험기를 꺼서 뒤에 남은 일(실제 아이폰용으로 만들어 보기)에 맥을 비워 준다
  echo; echo "===== 결과 ====="; cat "$RESULT"; echo "================"
  if grep -q '^FAIL ' "$RESULT"; then echo "안 된 것이 $(grep -c '^FAIL ' "$RESULT")가지 있습니다."; exit 1; fi
  if ! grep -q '^PASS ' "$RESULT"; then echo "해 본 것이 하나도 없습니다."; exit 1; fi
}

job="$1"; shift
if [ "$job" = finish ]; then part_finish; exit 0; fi
was=$(grep -c '^FAIL ' "$RESULT"); going="$STATE/going-$job${1:+-$1}"; touch "$going"
if [ "$job" = boot ]; then part_boot
elif [ ! -e "$STATE/ready" ]; then note "$job${1:+-$1}" FAIL "시험기가 준비되지 않아 하지 못함"
else
  if starved; then mv "$STATE/starved" "$STATE/starved-$(date +%H%M%S)"; fi      # 앞의 일에서 파수꾼이 게임을 껐더라도 다음 일은 해 본다(앞의 일은 이미 '안 됨'으로 적혔다)
  "part_$job" "$@"
fi
rm -f "$going"
[ "$(grep -c '^FAIL ' "$RESULT")" = "$was" ]                                   # 이 일에서 안 된 것이 있으면 1: 도는 중에도 어느 일이 잘못됐는지 밖에서 보인다. 다음 일은 그래도 이어서 한다(ios.yml)
