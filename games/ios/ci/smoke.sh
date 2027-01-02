#!/bin/bash
# 「지켜낸 사람들」 아이폰 앱을 GitHub 의 맥에 있는 시험기(시뮬레이터)에 깔고 켜 보는 시험. 한 번에 한 가지 일만 하고, 일마다 정해 둔 시간 안에 끝난다.
#
#   smoke.sh boot                  시험기를 켜고 앱을 깐다. 파수꾼(guard.sh)도 이때 세운다
#   smoke.sh hub                   대문이 뜨는지, 바깥 주소가 막히는지, 대문에서 게임을 고르면 앞의 웹 화면이 버려지는지
#   smoke.sh background            뒤로 보내면 멈추고 앞으로 오면 이어지는지       (hub 다음에)
#   smoke.sh webdeath              게임을 그리던 과정이 죽으면 한 번은 가볍게 다시 열어 그리고, 곧 또 죽으면 대문으로 가는지      (background 다음에)
#   smoke.sh bridge                다리(진동과 화면 켜 두기가 앱까지 오는지, 게임 고르기, 결과 보내기)와 바깥 링크
#   smoke.sh restore               뒤에 있는 동안 닫힌 앱을 다시 켜면 하던 게임으로 가는지, 놀던 기록이 남는지
#   smoke.sh store <g1 g2 g3 …>    정식 출시용으로 묶은 앱을 켜서: 첫 화면이 뜨는지, 시험용 값을 주어도 듣지 않는지. 한 갈래에서 하나씩만, 맨 끝에 한다
#   smoke.sh gpudeath <g1|g2|g3>   그림을 맡는 과정만 죽여(싸우는 도중에, 그리고 뒤에 있는 동안에), 앱이 알아차리고 같은 게임을 다시 여는지
#   smoke.sh game <g1|g2|g3>       그 게임의 첫 화면까지, 그리고 게임에 들어 있는 '점검'(스스로 싸우기, shared/check.js)으로 싸움까지
#   smoke.sh apps                  게임 하나만 담은 앱 셋이 나란히 깔렸는지: 이름표, 홈 화면의 이름, 아이콘, 방향, 대문이 들어 있지 않은지
#   smoke.sh solo <g1|g2|g3>       그 게임만 담은 앱에서: 켜자마자 그 게임인지, '게임 고르기'가 없는지, '발열 점검'이 여닫히는지, 다른 쪽으로 가는 링크에 끌려가지 않는지. 그다음은 game 과 같고,
#                                  끝으로 두 전투를 번갈아 네 번 열어 메모리가 쌓이지 않는지, 게임이 스스로를 다시 열 때 앞의 과정이 사라지고 하던 자리에서 이어지는지(again)
#   smoke.sh long <g1|g2|g3>       그 게임만 담은 앱에서: 서로 다른 전투 넷을 세 바퀴(열두 판) 쉬지 않고 이어 해도 메모리가 쌓이지 않는지. 여덟 판마다 스스로를 새로 여는 일은 막아 둔 채로 잰다
#   smoke.sh titles <g1 g2 g3 …>   게임 하나만 담은 앱들을 차례로 켜서 첫 화면이 그려지는지, 눕지 않고 바로 서 있는지만
#   smoke.sh wide <g1 g2 g3 …>     눕혀 든 아이패드에서도 그런지
#   smoke.sh window <g1|g2|g3>     창만 닫혔다가 다시 열리면(아이폰이 뒤에 있던 창을 거두어 갔을 때) 앞의 게임이 통째로 버려지고 새것 하나만 남는지
#   smoke.sh deaths <g1|g2|g3>     그 게임만 담은 앱에서: 화면 과정이 세 번 잇따라 죽으면 저절로 다시 열지 않고 안내 글을 띄우는지, 누르면 다시 열리는지
#   smoke.sh cut <g1|g2|g3>        그 게임만 담은 앱에서: '발열 점검'의 '30분 점검 시작'을 누르면 점검이 시작되는지, 점검하던 도중에 앱이 통째로 꺼지면 다시 켰을 때 그때까지 적은 것과 '쓰는 중에 꺼짐'이 점검표에 나오는지
#   smoke.sh cover <g1|g2|g3>      그 게임만 담은 앱에서: 알림 센터나 제어 센터가 위를 덮은 동안 싸움이 서 있고 돌아와도 멈춤 창에서 기다리는지, 저장을 적은 바로 그 순간에 앱이 죽어도 기록이 남는지
#   smoke.sh finish                결과를 모아 찍는다. 안 된 것이 하나라도 있으면 1 로 끝난다
#
# 받는 값(환경): OREH_OUT 결과 폴더, OREH_APPS 묶은 앱들의 폴더(<이름>/Keepers.app, build.sh 가 놓은 것. 모두 깐다), OREH_DEV 시험기의 번호(UDID)
# 화면은 shots/, 앱이 남긴 줄은 logs/, 된 것과 안 된 것은 result.txt 에 한 줄씩 남는다. state/killed 에는 시험이 일부러 죽인 때와 그때의 기록을 적는다(read.py 의 lost 가 저절로 죽은 것을 가려낼 때 쓴다).
# 손으로 누르는 일은 여기서 할 수 없다. 대신 시험용으로 묶은 앱이 받는 것을 쓴다(App/GameViewController.swift 의 끝):
#   OREH_OPEN 처음 열 곳   OREH_PROBE=1 5초마다 화면의 사정 적기   OREH_BOX=1 화면에 시킬 일을 파일로 받기(아래의 ask)   OREH_NETTEST=1 바깥 주소가 막히는지
#   OREH_FPS 1초에 그 장수까지만 그리기. 셈틀 3개짜리 맥에서 3D 게임이 마음껏 그리면 다른 일(찍기, GitHub 와 말하기)이 모두 멈춘다. 그래서 여기서 잰 장수는 게임의 빠르기가 아니다
set -u      # 맥의 bash 는 옛 것(3.2)이라 변수 이름 바로 뒤에 한글이 오면 이름의 일부로 읽는다. 그런 자리에는 꼭 중괄호를 쓴다
export LC_ALL=en_US.UTF-8
HERE=$(cd "$(dirname "$0")" && pwd)
OUT="$OREH_OUT"; DEV="$OREH_DEV"; APPS="${OREH_APPS:-}"; ID=com.orehoreh.keepers; BID="$ID"      # BID 는 지금 보고 있는 앱의 이름표. 게임 하나만 담은 앱을 볼 때는 solo 가 바꾼다
SHOTS="$OUT/shots"; LOGS="$OUT/logs"; STATE="$OUT/state"; RESULT="$OUT/result.txt"; ROOT="oreh://app"
mkdir -p "$SHOTS" "$LOGS" "$STATE"; touch "$RESULT" "$STATE/killed"
LOG=$(cat "$STATE/log" 2> /dev/null); LOG="${LOG:-$LOGS/none.err}"; MARK=0; END=$((SECONDS + 600)); FPS="${OREH_TEST_FPS:-15}"
if [ "$(uname)" = Darwin ]; then sudo renice -n -20 -p $$ > /dev/null 2>&1; fi      # 이 시험과 여기서 부르는 명령이 게임에 밀려나지 않게

say() { echo "[smoke $(date +%H:%M:%S)] $*"; }
note() { echo "$2 $1 - $3" | tee -a "$RESULT"; }                              # note <이름> <PASS|FAIL|LOOK> <설명>.  LOOK 은 사람이 볼 것: 맥이 느려 보지 못했거나 잣대를 조금 넘은 것. 빨간색으로 끝나게 하지는 않는다
# 맥에는 timeout 이 없다. 정한 시간이 지나면 명령을 끝낸다: lim <초> <명령…>
lim() { perl -e 'alarm shift @ARGV; exec @ARGV; exit 127' "$@"; }
sim() { local t="$1"; shift; lim "$t" xcrun simctl "$@"; }                     # sim <초> <simctl 의 일…>  : 시험기에 시키는 일은 모두 이것을 거친다(맥이 바쁘면 simctl 이 영영 답하지 않을 때가 있다)
within() { END=$((SECONDS + $1)); }                                            # 이 일을 통틀어 쓸 수 있는 시간
starved() { [ -s "$STATE/starved" ]; }

# ── 앱이 남긴 줄 읽기.  here 로 자리를 적어 두면 그 뒤에 나온 줄만 본다
here() { MARK=$(grep -c '' "$LOG" 2> /dev/null); MARK=${MARK:-0}; }
fresh() { tail -n +"$((MARK + 1))" "$LOG" 2> /dev/null; }
# 그렇게 될 때까지 기다린다: till <초> <명령…>.  일에 정한 시간이 다 됐거나 파수꾼이 게임을 껐으면 그만둔다
till() { local t=$((SECONDS + $1)); shift; until "$@"; do if [ "$SECONDS" -ge "$t" ] || [ "$SECONDS" -ge "$END" ] || starved; then return 1; fi; sleep 1; done; }
has() { fresh | grep -qF -- "$1"; }
seen() { till "$2" has "$1"; }                                                   # seen <글> <초>: 그 글이 나올 때까지
painted() { fresh | grep -F '살핌 {' | tail -1 | grep -qE '"n":[{]"raf":[0-9]+,"drawn":[1-9]'; }
fights() { fresh > "$STATE/fresh.txt"; python3 "$HERE/read.py" fighting "$1" "$STATE/fresh.txt" > /dev/null; }      # 새로 나온 줄만 보아, 싸움의 시계가 가고 있는가
drawn() { till "$1" painted; }                                                   # drawn <초>: 지금 화면을 게임이 실제로 그리기 시작할 때까지. '첫 화면'이라고 말한 뒤에도 첫 장이 그려지기까지는 몇 초 걸리고, 그동안은 가림막만 보인다
titled() { seen "\"href\":\"oreh://app/$1\",\"ready\":true,\"screen\":\"title\"" 150 && drawn 60; }      # 그 주소의 첫 화면이 그려질 때까지
tell() { fresh | grep -F "$@" | cut -c1-240 | tail -6 | tr '\n' ' '; }           # 그 글이 든 줄 몇 개를 한 줄로
probe() { fresh | grep -F '살핌 {' | tail -1 | cut -c1-"${1:-700}"; }
webpid() { python3 "$HERE/read.py" last pid "$LOG" | cut -d/ -f1; }              # 지금 웹 화면을 그리는 과정의 번호
gpupid() { python3 "$HERE/read.py" last pid "$LOG" | cut -d/ -f2; }
give() {                                                                        # 앱이 보는 상자에 시킬 일을 놓는다: give <자바스크립트>.  그 뒤로는 시킨 다음에 나온 줄만 본다
  local box; box=$(grep -F '[oreh] 상자 ' "$LOG" 2> /dev/null | tail -1 | cut -d' ' -f3-); here
  if [ -z "$box" ]; then say "시킬 일을 놓을 자리를 모름"; return 1; fi
  printf '%s' "$1" > "$box.new" && mv "$box.new" "$box"
}
ask() { give "$1" && seen '시킨 일의 답: ' "$2"; }                                # 지금 화면에 시키고 답이 올 때까지 기다린다: ask <자바스크립트> <초>
said() { fresh | grep -qE "시킨 일의 답: $1"; }                                   # 방금 받은 답이 이 꼴인가
lives() { [ "${1:-0}" -gt 1 ] 2> /dev/null && kill -0 "$1" 2> /dev/null; }
cpu() { ps -o time= -p "$1" 2> /dev/null | awk -F: '{s = 0; for (i = 1; i <= NF; i++) s = s * 60 + $i; printf "%.2f", s}'; }      # 그 과정이 지금까지 쓴 셈 시간(초)
apppid() { pgrep -f "$DEV/data/Containers/Bundle/Application/.*/Keepers\.app/Keepers" 2> /dev/null | head -1; }
mem() { local m; m=$(python3 "$HERE/read.py" last mem "$LOG"); echo "앱/웹 화면/그림 ${m:-?}MB"; }      # 세 과정이 지금 쥔 메모리

# 맥이 숨을 돌릴 때까지 기다린다: calm <가장 길게, 초>.  셈틀 3개면 모두 300%. 맨 뒤로 물린 일꾼(차례 10 아래)은 우리를 막지 않으므로 세지 않는다
# 부담(지난 1분 동안 차례를 기다린 것의 수)도 본다. 갓 켠 시험기에서 부담이 100 을 훌쩍 넘을 때 1안을 열었더니, 그림을 맡는 과정이 제때 대답하지 못해 웹킷이 그것을 끈 적이 있다(아이패드 갈래에서 한 번). 다 가라앉은 뒤에도 60~100 은 된다
calm() { local t0=$SECONDS k l; while :; do k=$(ps -Axo pri,pcpu 2> /dev/null | awk '$1 > 10 {s += $2} END {printf "%d", s}'); l=$(sysctl -n vm.loadavg 2> /dev/null | awk '{printf "%d", $2}'); if { [ "${k:-999}" -le 170 ] && [ "${l:-0}" -le 110 ]; } || [ $((SECONDS - t0)) -ge "$1" ]; then break; fi; sleep 5; done; say "맥이 쓰는 셈틀 ${k:-?}%, 부담 ${l:-?} ($((SECONDS - t0))초 기다림)"; }

# 그림을 맡는 과정이 도중에 죽고 새로 켜졌으면, 까닭을 시험기의 기록에서 찾아 적는다
swapped() {
  local s; s=$(python3 "$HERE/read.py" swaps "$LOG"); if [ -z "$s" ]; then return 0; fi; say "그림을 맡는 과정이 죽고 새로 켜짐: $s"
  sim 60 spawn "$DEV" log show --last 6m --style compact --predicate 'process == "Keepers" AND eventMessage CONTAINS[c] "gpu"' 2>&1 | grep -v '살핌 {' | grep -iE 'exit|unrespons|terminat|crash|memory|invalidat' | cut -c1-320 | tail -12
}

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
killed() { echo "$(date +%H:%M:%S) $LOG" >> "$STATE/killed"; }
killweb() { local p; p=$(webpid); if lives "$p"; then kill -9 "$p" && killed && say "웹 화면 과정 $p 를 죽임"; else say "죽일 웹 화면 과정을 찾지 못함(${p:-없음})"; fi; }
# 웹 화면에게 버린 것을 지금 치우라고 한다(웹킷이 시험을 위해 들어 주는 말이다). 치우는 때는 웹킷이 알아서 정하므로 그냥 재면 이미 버린 것까지 쥐고 있는 것으로 보일 때가 있다
tidy() { local p a; p="$(webpid)/$(gpupid)"; a=$(python3 "$HERE/read.py" foot "$p"); sim 30 spawn "$DEV" notifyutil -p com.apple.WebKit.fullGC > "$LOGS/tidy.txt" 2>&1 || say "치우라는 말이 닿지 않음: $(tail -1 "$LOGS/tidy.txt" | cut -c1-160)"; sleep 4; say "버린 것을 치우라고 함: 웹 화면과 그림 ${a}MB → $(python3 "$HERE/read.py" foot "$p")MB"; }
rested() { sleep 8; tidy >&2; here; sleep 11; python3 "$HERE/read.py" rest "$LOG" "$MARK"; }      # 지금 화면이 가만히 있을 때의 메모리: 웹 화면과 그림(MB)
gone() { local k=0; while lives "$1" && [ "$k" -lt 20 ]; do k=$((k + 1)); sleep 1; done; ! lives "$1"; }      # 그 과정이 20초 안에 사라지는가

# 시험과 상관없는 시험기 속 일꾼(위젯, 시리, 건강, 뉴스 …)을 내보낸다: hush <가장 길게, 초>.  이름은 sim.py 가 골라, 맥을 많이 쓰는 것부터 적어 두었다.
# 갓 만든 시험기는 처음 켜질 때 이들이 한꺼번에 돌아 맥의 셈틀과 메모리를 다 써 버린다(위젯 하나에 250MB, 수십 개). 다 켜진 뒤에 부른다: 켜지는 도중에는 90초 동안 여덟도 내보내지 못했고, 한 번은 그러다 시험기가 끝내 켜지지 않았다
hush() {
  local k n=0 p="" t0=$SECONDS f="$LOGS/hush.txt"; : > "$f"
  for k in $(cat "$LOGS/quiet.txt" 2> /dev/null); do
    if [ $((SECONDS - t0)) -ge "$1" ]; then echo "못 함 $k: 시간이 다 됨" >> "$f"; continue; fi
    ( if m=$(sim 15 spawn "$DEV" launchctl bootout "system/$k" 2>&1) || m=$(sim 15 spawn "$DEV" launchctl remove "$k" 2>&1); then echo "나감 $k"; else echo "못 함 $k: $(echo "$m" | tail -1 | cut -c1-140)"; fi >> "$f" ) &
    p="$p $!"; n=$((n + 1)); if [ $((n % 4)) = 0 ]; then wait $p; p=""; fi
  done
  if [ -n "$p" ]; then wait $p; fi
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
    if sim 240 bootstatus "$DEV" -b >> "$LOGS/boot.txt" 2>&1; then break; fi
    say "켜지지 않음: $(tail -3 "$LOGS/boot.txt" | tr '\n' ' ')"
    if [ "$k" = 2 ]; then note boot FAIL "시험기가 켜지지 않음: $(tail -2 "$LOGS/boot.txt" | tr '\n' ' ')"; return; fi
    sim 60 shutdown "$DEV" > /dev/null 2>&1
  done
  note boot PASS "시험기가 $((SECONDS - t0))초 만에 켜짐"
  hush 75; calm 60                                                              # 처음 켜진 시험기는 한동안 뒤에서 제 일을 한다
  # 맥이 몹시 밀려 있으면 내보내라는 말이 닿기도 전에 시간이 다 된다(79개 가운데 하나도 내보내지 못한 날, 그 갈래 내내 부담이 200~300 이어서 싸우는 그림을 찍지 못했다). 반도 나가지 않았으면 숨을 돌린 뒤 한 번 더 한다
  if [ $(($(grep -c '^나감' "$LOGS/hush.txt") * 2)) -lt "$(grep -c '' "$LOGS/quiet.txt")" ]; then say "맥이 밀려 거의 내보내지 못함. 한 번 더 함"; calm 90; hush 120; calm 60; fi
  t0=$SECONDS
  for k in "$APPS"/*/Keepers.app; do
    if ! sim 240 install "$DEV" "$k" > "$LOGS/install.txt" 2>&1; then note install FAIL "$k: $(tail -3 "$LOGS/install.txt" | tr '\n' ' ')"; return; fi
  done
  note install PASS "앱 $(ls -d "$APPS"/*/Keepers.app | wc -l | tr -d ' ')개를 $((SECONDS - t0))초 만에 깔았음"; touch "$STATE/ready"
}

part_hub() {
  local p q; quit; BID="$ID"; calm 45; within 420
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
  if seen '"href":"oreh://app/g1/index.html","ready":true,"screen":"title"' 150 && drawn 60; then sleep 3; shot 03-g1-from-hub; fi
  q=$(webpid); seen '살아 있는 웹 화면 ' 15
  if gone "$p" && fresh | grep -F '살아 있는 웹 화면' | tail -1 | grep -qF '웹 화면 1개' && [ "$p" != "$q" ]; then note old-game-dropped PASS "대문의 과정 $p 는 사라지고 1안의 과정 $q 만 남음. 메모리: $(mem)"; else note old-game-dropped FAIL "앞의 과정 $p $(lives "$p" && echo '살아 있음' || echo '사라짐'), 지금 $q, $(tell '살아 있는 웹 화면')"; fi; swapped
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

# 가로 게임에서 대문으로 돌아온 뒤: 시험기는 세로로 들고 있는 전화기다. 대문이 가로로 누운 채 남지 않고 바로 서야 한다(아이폰만)
upright() {
  local z; here; seen '"href":"oreh://app/hub/index.html"' 20; z=$(python3 "$HERE/read.py" last size "$LOG")
  if [ "${z%x*}" -lt "${z#*x}" ] 2> /dev/null; then note hub-upright PASS "가로 게임에서 돌아온 대문이 세로로 섬(${z})"; else note hub-upright FAIL "대문의 크기가 ${z:-?}: 가로로 누워 있음"; fi
}

part_webdeath() {
  local a k s; within 400; a=$(apppid); here; killweb
  if seen '화면 과정이 닫힘 (1번째' 30 && seen "열기 $ROOT/g1/index.html?q=low" 10; then
    s=$(tell -e '닫힘' -e '열기'); sleep 1; shot 06-reopened-toast
    if titled 'g1/index.html?q=low' && sleep 1 && shot 07-g1-lighter; then note reopen-lighter PASS "가볍게 다시 연 1안의 첫 화면이 그려짐(07-g1-lighter). $s"; else shot 07-g1-lighter 1; note reopen-lighter FAIL "다시 열었으나 그려지지 않음. $s $(probe 520)"; fi
  else
    note reopen-lighter FAIL "$(fresh | tail -4 | cut -c1-240 | tr '\n' ' ')"; return
  fi
  here; killweb
  if seen '화면 과정이 닫힘' 25 && ! fresh | grep -qF '1분 안에 또'; then say "다시 여는 데 1분이 넘어 앱이 처음으로 셈. 바로 한 번 더"; here; seen '살핌 {"href":"oreh://app/g1/' 40; here; killweb; fi
  if seen '1분 안에 또' 25 && seen "다 열림 $ROOT/hub/index.html" 40; then note twice-to-hub PASS "$(tell -e '닫힘' -e '열기')"; upright; shot 08-hub-after-two; else shot 08-hub-after-two; note twice-to-hub FAIL "$(fresh | tail -4 | cut -c1-240 | tr '\n' ' ')"; fi
  k=$(apppid); if [ -n "$a" ] && [ "$a" = "$k" ]; then note app-survives PASS "그동안 앱(과정 $a)은 한 번도 꺼지지 않음"; else note app-survives FAIL "앱 과정이 ${a:-없음} 에서 ${k:-없음} 으로 바뀜"; fi
}

part_bridge() {
  local n; within 380
  if ! { launch 11-bridge 'g2/index.html' && seen '"ready":true,"screen":"title"' 150; }; then note bridge-calls FAIL "2안이 열리지 않음: $(fresh | tail -3 | cut -c1-240 | tr '\n' ' ')"; return; fi
  if ask 'var P=window.OrehPhone;[navigator.vibrate(30),navigator.vibrate([20,40,20]),navigator.vibrate(0),P.buzz(JSON.stringify([[60,128],[40,0],[120,255]])),P.awake(true),typeof P.status,typeof P.share,typeof P.checking,Object.keys(JSON.parse(P.status())).join("+")].join(" ")' 30 \
     && has '시킨 일의 답: true true true' && [ -n "$(apppid)" ]; then note bridge-calls PASS "$(tell '시킨 일의 답: true')"; else note bridge-calls FAIL "$(tell '시킨 일')"; fi
  # 답은 화면 안의 일이다. 앱까지 왔는지는 앱이 받아서 적은 줄로 본다. 차례대로 오므로 마지막 것(화면 켜 두기)을 기다린다
  if seen '앱이 받음: 화면 켜 두기 켬' 15 && has '앱이 받음: 진동 [[30,230]]' && has '앱이 받음: 진동 [[20,190],[40,0],[20,190]]' && has '앱이 받음: 진동 []' && has '앱이 받음: 진동 [[60,128],[40,0],[120,255]]'; then note bridge-arrives PASS "진동 무늬 넷과 화면 켜 두기가 앱까지 그대로 옴: $(fresh | grep -F '앱이 받음: ' | cut -c8-90 | tail -5 | tr '\n' ' ') (시험기에는 진동 장치가 없어 울림은 확인 못 함)"
  else note bridge-arrives FAIL "$(fresh | grep -F '앱이 받음: ' | cut -c8-120 | tail -6 | tr '\n' ' ')"; fi
  if ask 'window.OrehPhone.home();"home"' 30 && seen "다 열림 $ROOT/hub/index.html" 90; then
    seen '살아 있는 웹 화면' 15; sleep 2; shot 11-home-hub; n=$(fresh | grep -F '살아 있는 웹 화면' | tail -1)
    case "$n" in *"웹 화면 1개"*) note bridge-home PASS "2안에서 home() 을 부르니 대문으로 옴. $n" ;; *) note bridge-home FAIL "대문으로는 왔으나 ${n:-웹 화면 수를 적은 줄이 없음}" ;; esac
  else shot 11-home-hub 1; note bridge-home FAIL "$(fresh | tail -4 | cut -c1-240 | tr '\n' ' ')"; return; fi
  if ask 'window.OrehPhone.share("「지켜낸 사람들」 점검 결과 (시험으로 띄운 글입니다)");"shared"' 30; then
    sleep 8; if shot 12-share-sheet && n=$(lim 40 python3 "$HERE/read.py" differ "$SHOTS/11-home-hub.png" "$SHOTS/12-share-sheet.png"); then note share-sheet PASS "share() 를 부르니 화면의 ${n} 가 달라짐: 보내기 창이 뜸(12-share-sheet)"; else note share-sheet FAIL "보내기 창이 뜨지 않았거나 찍지 못함(앞의 그림과 다른 점 ${n:-?})"; fi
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
    drawn 40; sleep 2; shot 14-restored
    if ask '"smoke="+localStorage.getItem("oreh.smoke")' 30 && fresh | grep -qF '시킨 일의 답: smoke=kept'; then note saves-kept PASS "앱을 껐다 켜도 저장이 남음(localStorage)"; else note saves-kept FAIL "$(tell '시킨 일의 답')"; fi
  else note restore FAIL "다시 켜지지 않음: $(fresh | tail -3 | cut -c1-240 | tr '\n' ' ')"; fi
}

part_game() { play "$1" "$1/index.html"; }                                      # 모두 담은 앱에서 그 게임을 바로 연다
part_solo() { quit; BID="$ID.$1.test"; play "$1" ''; }                          # 그 게임만 담은 앱을 그냥 켠다(처음 열 곳을 정해 주지 않는다)
quit() { local k; for k in "" .g1.test .g2.test .g3.test .g1 .g2 .g3; do sim 30 terminate "$DEV" "$ID$k" > /dev/null 2>&1; done; }      # 다른 앱이 뒤에 남아 메모리를 쥐고 있지 않게

play() {
  local g="$1" first="$2" s i=0 n t0 r a pics=""; case "$g" in g1) s=battle ;; g2) s=mission ;; *) s=field ;; esac
  # ① 첫 화면
  sim 30 terminate "$DEV" "$BID" > /dev/null 2>&1; calm 60; within 360
  if ! NETTEST=1 launch "20-$g-title" "$first"; then note "$g-title" FAIL "앱이 켜지지 않음"; return; fi; t0=$SECONDS
  if seen '"ready":true,"screen":"title"' 150 && drawn 60; then
    t0=$((SECONDS - t0)); sleep 3; if shot "20-$g-title"; then note "$g-title" PASS "${t0}초 안에 첫 화면이 그려짐. 메모리: $(mem). $(probe 520)"; else note "$g-title" FAIL "첫 화면이라는데 화면이 비었거나 찍지 못함. $(probe 520)"; fi
    if [ -z "$first" ]; then upright_game "$g-stands" "$g" "아이폰에서 게임이 제 방향으로 섬"; alone "$g"; fi
  else shot "20-$g-title" 1; why; note "$g-title" FAIL "첫 화면이 되지 않았거나 그려지지 않음. 마지막 살핌: $(probe)"; fi
  swapped; sim 30 terminate "$DEV" "$BID" > /dev/null 2>&1; calm 30
  # ② 싸움: 2분 동안 스스로 싸우게 하고 10초쯤마다 찍는다. 찍기 앞과 뒤에 모두 싸움의 시계가 흐르고 있었던 그림만 '싸우는 그림'으로 친다
  within 390
  if ! launch "30-$g-battle" "$g/index.html?check=2&first=1"; then note "$g-battle" FAIL "앱이 켜지지 않음"; return; fi
  if seen "\"ready\":true,\"screen\":\"$s\"" 180; then
    while [ "$i" -lt 12 ] && ! fresh | grep -qF '점검 결과' && [ "$SECONDS" -lt "$END" ] && ! starved; do
      n="31-$g-battle-$(printf %02d "$((i + 1))")"
      if a=$(python3 "$HERE/read.py" fighting "$g" "$LOG") && shot "$n" 1; then
        i=$((i + 1))
        sleep 6; if r=$(python3 "$HERE/read.py" fighting "$g" "$LOG"); then pics="$pics $n"; say "싸우는 그림 $n: 찍기 앞 $a, 찍은 뒤 $r"; fi
        if [ "$pics" = " $n" ]; then say "싸우는 동안의 메모리: $(mem)"; fi
      else sleep 5; fi
    done
  fi
  r=$(python3 "$HERE/read.py" battle "$g" "$LOG"); a=$?; r=$(echo "$r" | tr '\n' ' ')
  if [ "$a" = 0 ] && [ -n "$pics" ]; then note "$g-battle" PASS "$r. 싸우는 그림:$pics"; else shot "31-$g-battle-last" 1; note "$g-battle" FAIL "$r. 싸우는 그림:${pics:- 없음}"; fi; swapped
  seen '점검 결과' 75; sleep 3; shot "32-$g-result"
  if fresh | grep -qF '점검 결과'; then note "$g-check-finished" PASS "점검이 끝까지 돌아 결과표가 뜸"; else note "$g-check-finished" FAIL "점검이 끝나지 않음. 마지막 살핌: $(probe)"; return; fi
  # ③ 그 게임만 담은 앱에서 결과를 닫으면 대문이 아니라 그 게임의 첫 화면으로 돌아온다
  if [ -n "$first" ]; then return; fi
  if ask 'var b=document.querySelectorAll("#oc .sheet .r button");b[b.length-1].click();"closed"' 30 && titled "$g/index.html" && sleep 2 && shot "33-$g-back"; then note "$g-back-to-title" PASS "결과를 닫으니 그 게임의 첫 화면으로 돌아옴(33-$g-back)"; else note "$g-back-to-title" FAIL "$(tell '시킨 일') 마지막 살핌: $(probe)"; return; fi
  again "$g"
}

# ④ 오래 놀아도 메모리가 쌓이지 않는가. 점검 결과를 닫고 돌아온 첫 화면에서 잇는다
#   <g>-memory  두 전투를 번갈아 네 번 연다(ci/again.js). 그동안은 게임이 스스로 다시 여는 일을 막아 두므로 모두가 웹 화면의 같은 과정에서 일어난다. 같은 전투를 마치고 쉴 때의 메모리가 한 바퀴 더 돈 뒤에
#               60MB 넘게 늘었으면 한 바퀴를 더 돌아 본다: 처음 몇 판은 한 번 읽어 두고 계속 쓰는 것이 차느라 는다. 거기서도 60MB 넘게 늘면 쌓이는 것이다
#   <g>-renew   게임이 여덟 판마다 스스로를 다시 여는 일(shared/pace.js 의 renew)을 지금 시킨다. 하던 자리에서 이어지고 앞의 과정은 사라져야 한다(App/GameViewController.swift 의 afresh).
#               새로 연 뒤가 이번에 쉬는 동안 가장 무거웠던 때보다 60MB 넘게 무거우면 잘못이다
#               점검 결과를 닫는 것도 스스로를 다시 여는 일이므로, 그렇게 돌아온 첫 화면은 갓 켠 때만큼 가벼워야 한다
# 전투를 여는 동안 어디까지 커지는지도 쉬지 않고 잰다(맥이 세어 주는 값이고, 아이폰이 앱을 끌 때 보는 것과 같은 값이다). 그림이 600MB 를 넘으면 메모리가 작은 아이폰에서 위험하므로 사람이 보게 한다(LOOK)
# 여는 데 걸린 시간도 잰다(<g>-open). 여느 때보다 크게 늦으면 사람이 보게 한다
again() {
  local g="$1" p q m k n r s h to on f w0 x0 w1=0 x1=0 a0=0 b0=0 top bad="" new=""; within 600
  f=$(python3 "$HERE/read.py" last mem "$LOGS/20-$g-title.err" | cut -d/ -f2-); f="${f:-0/0}"; read -r w0 x0 <<< "$(rested)"; p="$(webpid)/$(gpupid)"
  if ! give "$(cat "$HERE/again.js")(4,16)"; then note "$g-memory" FAIL "시키지 못함"; return; fi; m="$MARK"
  lim 400 python3 "$HERE/read.py" peak "$p" "$LOG" "$m" 380 > "$STATE/peak.txt" 2>&1 & k=$!
  for n in 2 4; do if till 220 turned "$n"; then sleep 2; tidy; fi; done      # 한 바퀴에 한 번만 치우게 한다. 버린 것이 남은 채로 다음 전투를 열 때 어디까지 커지는지도 보아야 하므로
  wait "$k" || bad=1; top=$(tail -1 "$STATE/peak.txt"); r=$(python3 "$HERE/read.py" again "$LOG" "$m"); s=$?
  if [ "$s" = 2 ] && [ -z "$bad" ]; then
    say "아직 늘고 있어 한 바퀴 더 돎: $(echo "$r" | tr '\n' ' ')"
    if give "$(cat "$HERE/again.js")(2,16)" && till 150 turned 2; then sleep 2; tidy; till 60 turned 끝; fi; r=$(python3 "$HERE/read.py" again "$LOG" "$m"); s=$?
  fi
  if [ "$s" != 0 ] || [ "$(webpid)/$(gpupid)" != "$p" ]; then bad=1; fi
  r="두 전투를 번갈아 이어 열었다 닫음: $(echo "$r" | tr '\n' ' ')(과정 $p → $(webpid)/$(gpupid)) $(tail -n +"$((m + 1))" "$LOG" | grep -F '되풀이 멈춤' | cut -c8-200)"
  if [ -z "$bad" ]; then note "$g-memory" PASS "$r"; else note "$g-memory" FAIL "$r"; fi
  h=$(echo "$r" | grep -oE '[0-9]+/[0-9]+MB' | cut -d/ -f1 | sort -n | tail -1)      # 이번에 전투를 마치고 쉴 때 가장 무거웠던 웹 화면
  r=$(echo "$top" | sed -n 's/.*그림 \([0-9]*\)MB (.*/\1/p'); if [ "${r:-9999}" -gt 600 ]; then note "$g-peak" LOOK "전투를 여는 동안 메모리가 크게 부풂: ${top:-재지 못함}"; else note "$g-peak" PASS "전투를 여는 동안에도 메모리가 크게 부풀지 않음: $top"; fi
  if r=$(python3 "$HERE/read.py" opening "$g" "$LOG" "$m"); then note "$g-open" PASS "$r"; else note "$g-open" LOOK "${r:-재지 못함}"; fi

  case "$g" in g1) to='{screen:"map",params:{}}'; on=map ;; g2) to='{name:"map",params:{}}'; on=map ;; *) to='{id:"dabudong",story:false,then:"scroll"}'; on=scroll ;; esac      # 지금 있는 자리 그대로(3안은 다부동의 싸움터 위에 펼친 두루마리)
  bad=""; q=$(webpid); read -r a0 b0 <<< "$(python3 "$HERE/read.py" last mem "$LOG" | cut -d/ -f2- | tr / ' ')"
  if ask "window.__pace.hold(false);\"renew=\"+window.__pace.renew($to)" 30 && said 'renew=true' && seen '웹 화면을 새로 만듦' 20 && here && seen "\"ready\":true,\"screen\":\"$on\"" 150 && drawn 60; then
    read -r w1 x1 <<< "$(rested)"; if ! shot "34-$g-renewed"; then bad="${bad}화면이 비었거나 찍지 못함. "; fi
    if [ "$(webpid)" = "$q" ] || ! gone "$q"; then bad="${bad}앞의 과정이 남음. "; fi
    # 쓰던 웹 화면이 사라진 사이에 아이폰이 그림 과정까지 함께 내보내고 새로 켜기도 한다(iOS 27 에서 보임). 그림 메모리까지 통째로 비워지는 일이라 잘못이 아니다. 앱이 '그림 과정이 닫힘'이라고 적었을 때만, 곧 쓰던 중에 죽었을 때만 잘못으로 친다
    if [ "$(gpupid)" != "${p#*/}" ]; then if tail -n +"$((m + 1))" "$LOG" | grep -q '그림 과정이 닫힘'; then bad="${bad}그림 과정이 죽음. "; else new="그림 과정도 새것으로 바뀜(${p#*/} → $(gpupid)). "; fi; fi
    # 바로 앞의 값이 아니라 이번에 쉬는 동안 가장 무거웠던 때와 견준다. 3안은 새로 연 자리에도 다음 싸움터를 펼쳐 두어 갓 연 무게가 늘 303~321MB 인데(여섯 번 잼), 앞의 값은 버린 것을 마침 치운 뒤면 250MB 까지 내려가 있다.
    # 그것과 견주면 가벼울수록 빨개진다(실제로 그랬다). 게임이 두 벌 돌거나 앞의 것이 남으면 250MB 넘게 무거워져 이 자로도 걸린다
    if [ "${h:-0}" -lt "${a0:-0}" ]; then h="$a0"; fi
    if [ "${w1:-0}" -eq 0 ] || [ "$w1" -gt $((${h:-0} + 60)) ]; then bad="${bad}새로 열었는데 쉴 때 가장 무거웠던 것(${h}MB)보다도 무거움. "; fi
  else bad="새로 열려 이어지지 않음: $(tell '시킨 일') $(probe 300) "; shot "34-$g-renewed" 1; fi
  if [ "${w0:-9999}" -gt $((${f%/*} + 100)) ] || [ "${x0:-9999}" -gt $((${f#*/} + 100)) ]; then bad="${bad}점검 뒤의 첫 화면이 무거움. "; fi
  r="웹 화면/그림: 새로 열기 앞 ${a0:-?}/${b0:-?}MB, 뒤 ${w1:-?}/${x1:-?}MB (웹 화면 과정 $q → $(webpid)). 첫 화면은 처음 켰을 때 ${f}MB, 점검 결과를 닫고 돌아왔을 때 ${w0:-?}/${x0:-?}MB"
  if [ -z "$bad" ]; then note "$g-renew" PASS "게임이 여덟 판마다 하는 '새로 열기'를 시키니 앞의 과정이 사라지고 하던 자리($on)에서 이어짐(34-$g-renewed). $new$r"; else note "$g-renew" FAIL "$bad$r"; fi; swapped
}
# 오래 이어 하기: 게임 하나만 담은 앱을 켜 서로 다른 전투 넷을 세 바퀴(열두 판) 이어 한다. 게임이 여덟 판마다 스스로를 새로 여는 일은 막아 둔다: 그 일이 없어도 쌓이지 않아야 한다
part_long() {
  local g="$1" p m n k r s top; quit; BID="$ID.$g.test"; calm 60; within 840
  if ! { launch "50-$g-long" '' && titled "$g/index.html"; }; then shot "50-$g-long" 1; note "$g-long" FAIL "첫 화면이 되지 않음: $(probe)"; return; fi
  sleep 4; p="$(webpid)/$(gpupid)"
  if ! give "$(cat "$HERE/again.js")(12,16,1)"; then note "$g-long" FAIL "시키지 못함"; return; fi; m="$MARK"
  lim 760 python3 "$HERE/read.py" peak "$p" "$LOG" "$m" 740 > "$STATE/peak.txt" 2>&1 & k=$!
  for n in 1 2 3 4 5 6 7 8 9 10 11 12; do if till 150 turned "$n"; then sleep 2; tidy; fi; if [ "$n" = 6 ]; then shot "51-$g-long-half"; fi; done
  wait "$k"; top=$(tail -1 "$STATE/peak.txt"); r=$(python3 "$HERE/read.py" long "$LOG" "$m"); s=$?; r="$(echo "$r" | tr '\n' ' ') $top $(tail -n +"$((m + 1))" "$LOG" | grep -F '되풀이 멈춤' | cut -c8-200)"
  if [ "$(webpid)/$(gpupid)" != "$p" ]; then s=3; r="도중에 과정이 바뀜($p → $(webpid)/$(gpupid)). $r"; fi
  if [ "$s" = 0 ]; then note "$g-long" PASS "서로 다른 전투 넷을 세 바퀴(열두 판) 이어 해도 쌓이지 않음. $r"; else note "$g-long" FAIL "$r"; fi; swapped
}
turned() { fresh | grep -qE "화면 경고: 되풀이 (${1}번째 전투를 마침|끝|멈춤)"; }

# 게임 하나만 담은 앱의 첫 화면에서 볼 것. 지금 화면은 처음 켠 그대로여야 한다
alone() {
  local g="$1" other=g1 a; if [ "$g" = g1 ]; then other=g2; fi
  a=$(grep -F '열기 ' "$LOG" | head -1)
  if [ "$a" = "[oreh] 열기 $ROOT/$g/index.html" ] && grep -qF "켜면 여는 쪽 $g, 이름표 $BID," "$LOG"; then note "$g-opens-itself" PASS "아무 데도 정해 주지 않고 켜니 바로 그 게임이 열림. $(grep -F '켜면 여는 쪽' "$LOG" | head -1)"; else note "$g-opens-itself" FAIL "처음 연 곳: $a. $(grep -F '켜면 여는 쪽' "$LOG" | head -1)"; fi
  if seen '바깥 주소 시험: blocked' 20 && fresh | grep -qF '바깥 주소 막기 켜짐'; then note "$g-no-internet" PASS "$(tell '바깥 주소')"; else note "$g-no-internet" FAIL "$(tell '바깥 주소')"; fi
  # home() 이 없고 '게임 고르기'도 없다. 대신 '발열 점검'이 화면 안에 보인다
  if ask '(function(){var t=document.querySelector("#trial > button"),r=t&&t.getBoundingClientRect(),v=t&&getComputedStyle(t).display!=="none"&&t.textContent==="발열 점검"&&r.left>=0&&r.top>=0&&r.right<=innerWidth&&r.bottom<=innerHeight;return ["home="+typeof window.OrehPhone.home,"pick="+[].filter.call(document.querySelectorAll("button"),function(b){return b.textContent.indexOf("게임 고르기")>=0}).length,"trial="+(v?[r.left,r.top,r.right,r.bottom].map(Math.round).join(","):"none")].join(" ")})()' 30 \
     && said 'home=undefined pick=0 trial=[0-9]'; then note "$g-no-picker" PASS "'게임 고르기'도, 대문으로 가는 길도 없음. '발열 점검'은 보임: $(tell '시킨 일의 답')"; else note "$g-no-picker" FAIL "$(tell '시킨 일')"; fi
  if ask 'document.querySelector("#trial > button").click();var d=document.querySelector("#trial > div");"asks "+(d?d.innerText.replace(/\s+/g," "):"none")' 30 && said 'asks 발열 점검 .*30분 점검 시작.*닫기'; then
    sleep 2; shot "21-$g-trial"
    if ask 'var b=document.querySelectorAll("#trial > div button");b[b.length-1].click();"left="+document.querySelectorAll("#trial > div").length' 30 && said 'left=0'; then note "$g-trial" PASS "'발열 점검'을 누르니 안내가 뜨고(21-$g-trial), '닫기'를 누르니 사라짐"; else note "$g-trial" FAIL "닫히지 않음: $(tell '시킨 일')"; fi
  else note "$g-trial" FAIL "안내가 뜨지 않음: $(tell '시킨 일')"; fi
  if ask "var a=document.createElement(\"a\");a.href=\"../$other/index.html\";document.body.append(a);a.click();a.remove();\"link\"" 30 && seen "담기지 않은 쪽으로 가는 링크: 그대로 있음 /$other/index.html" 20 && seen "\"href\":\"oreh://app/$g/index.html\",\"ready\":true,\"screen\":\"title\"" 20 && ! fresh | grep -qF '열기 '; then note "$g-stays" PASS "다른 게임으로 가는 링크를 눌러도 그대로 있음. $(tell '담기지 않은')"; else note "$g-stays" FAIL "$(fresh | tail -4 | cut -c1-240 | tr '\n' ' ')"; fi
}

part_apps() {
  local f; within 200
  sim 60 listapps "$DEV" > "$LOGS/listapps.txt" 2> "$LOGS/listapps.err.txt"; lim 30 plutil -convert xml1 -o "$LOGS/listapps.plist" "$LOGS/listapps.txt"      # simctl 은 옛 꼴로 적는다
  if f=$(python3 "$HERE/read.py" apps "$LOGS/listapps.plist" g1 g2 g3 2>&1); then note three-apps PASS "$f"; else note three-apps FAIL "$f"; fi
  for f in g1 g2 g3; do sips -s format png "$(ls "$APPS/$f/Keepers.app/AppIcon"*60x60@2x.png | head -1)" --out "$SHOTS/09-icon-$f.png" > /dev/null 2>&1 || say "$f 의 아이콘 그림을 꺼내지 못함"; done
  # 홈 화면에 나란히 놓인 모습: 손으로 넘길 수 없으므로, 켰다가 끄면 그 앱이 놓인 쪽이 보이기를 바란다(보이지 않아도 잘못은 아니다)
  BID="$ID.g3.test"; launch 09-home '' && seen '다 열림' 60; sim 30 terminate "$DEV" "$BID" > /dev/null 2>&1; sleep 5; shot 09-home-screen 1; return 0
}

# 게임 하나만 담은 앱들을 차례로 켜서 첫 화면만 본다: titles <g1 g2 g3 …>.  세워 든 아이패드에서도 가로 게임이 옆으로 눕지 않고 바로 서야 한다(App/GameViewController.swift 의 room)
part_titles() {
  local g; quit; calm 60; within 540
  for g in "$@"; do
    quit; BID="$ID.$g.test"
    if launch "50-$g-title" '' && titled "$g/index.html" && sleep 3 && shot "50-$g-title"; then upright_game "$g-own-title" "$g" "그 게임만 담은 앱을 켜니 첫 화면이 그려짐(50-$g-title)"
    else shot "50-$g-title" 1; why; note "$g-own-title" FAIL "첫 화면이 되지 않았거나 그려지지 않음. 마지막 살핌: $(probe)"; fi
  done
}
upright_game() { local z; if z=$(python3 "$HERE/read.py" stands "$2" "$LOG"); then note "$1" PASS "$3. $z, 메모리: $(mem)"; else note "$1" FAIL "$3. $z"; fi; }      # upright_game <이름> <g> <설명>

# 눕혀 든 아이패드: wide <g1 g2 g3 …>.  시험기를 손으로 돌릴 길이 없다. 그래서 묶은 앱의 설명서(Info.plist)에 가로만 적은 것을 하나 더 만들어 깐다. 가로만 되는 앱을 켜면 시험기가 화면을 눕힌다. 속의 프로그램은 똑같다
# 시험기가 눕지 않으면 게임의 잘못이 아니므로 LOOK 으로 적는다: 그때는 눕혀 든 아이패드를 확인하지 못한 것이다
part_wide() {
  local g a z; quit; calm 30; within 420
  for g in "$@"; do
    quit; BID="$ID.$g.test"; a="$OUT/wide/Keepers.app"; rm -rf "$OUT/wide"; mkdir -p "$OUT/wide"; cp -R "$APPS/$g/Keepers.app" "$OUT/wide/"
    if ! { plutil -replace 'UISupportedInterfaceOrientations~ipad' -json '["UIInterfaceOrientationLandscapeLeft","UIInterfaceOrientationLandscapeRight"]' "$a/Info.plist" && plutil -replace UIRequiresFullScreen -bool YES "$a/Info.plist" \
         && codesign -f -s - "$a" && sim 120 install "$DEV" "$a"; } > "$LOGS/wide.txt" 2>&1; then note "$g-wide" LOOK "가로만 되는 앱을 깔지 못해 해 보지 못함: $(tail -2 "$LOGS/wide.txt" | tr '\n' ' ')"; continue; fi
    if launch "52-$g-wide" '' && titled "$g/index.html" && sleep 3 && shot "52-$g-wide"; then
      z=$(python3 "$HERE/read.py" last size "$LOG")
      if [ "${z%x*}" -gt "${z#*x}" ] 2> /dev/null; then upright_game "$g-wide" "$g" "눕혀 든 아이패드에서 첫 화면이 그려짐(52-$g-wide)"; else note "$g-wide" LOOK "시험기가 눕지 않아 눕혀 든 아이패드를 보지 못함(자리 ${z:-?})"; fi
    else shot "52-$g-wide" 1; note "$g-wide" FAIL "첫 화면이 되지 않았거나 그려지지 않음. 마지막 살핌: $(probe)"; fi
  done
  quit; rm -rf "$OUT/wide"
}

# 창만 닫혔다가 다시 열린다: window <g>.  앱은 켜진 채로 아이폰이 뒤에 있던 창을 거두어 갔다가, 앱을 다시 부르면 새 창을 줄 때와 같은 일이다(시험용으로 묶은 앱이 스스로 그렇게 해 본다: App/SceneDelegate.swift 의 reconnect)
part_window() {
  local g="$1" p a m s; quit; BID="$ID.$g.test"; calm 30; within 300
  if ! { launch "49-$g-window" '' && titled "$g/index.html"; }; then note "$g-window" FAIL "첫 화면이 되지 않음: $(probe)"; return; fi
  p=$(webpid); a=$(apppid); give '#window'; m="$MARK"
  if seen '창이 닫힘: 게임을 버림' 20 && seen "열기 $ROOT/$g/index.html" 30; then
    here; if titled "$g/index.html" && seen '살아 있는 웹 화면 ' 15 && sleep 2 && shot "49-$g-window"; then
      s=$(tail -n +"$((m + 1))" "$LOG" | grep -F -e '창이 닫힘' -e '사라짐' -e '열기 ' -e '살아 있는' | cut -c8-90 | tr '\n' '/')
      case "$s" in *'게임 화면이 사라짐'*'웹 화면 1개, 게임 화면 1개'*) if gone "$p" && [ "$(apppid)" = "$a" ]; then note "$g-window" PASS "창이 닫히니 앞의 게임(과정 $p)이 통째로 버려지고, 다시 열린 창에서 게임이 하나만 돎(49-$g-window). $s"; return; fi ;; esac
      note "$g-window" FAIL "앞의 게임이 남음(과정 $p $(lives "$p" && echo '살아 있음' || echo '사라짐')): $s"; return
    fi
  fi
  shot "49-$g-window" 1; note "$g-window" FAIL "창이 닫혔다가 다시 열리지 않음: $(tail -n +"$((m + 1))" "$LOG" | grep -vF '살핌 {' | tail -5 | cut -c1-200 | tr '\n' ' ') $(probe)"
}

# 정식 출시용으로 묶은 앱: store <g1 g2 g3 …>.  시험용 고리가 빠져 있어, 앱이 스스로 남기는 몇 줄과 찍은 화면으로만 본다
# 장수를 줄이는 고리(OREH_FPS)도 없다. 그냥 두면 그리는 일이 맥을 통째로 차지해 GitHub 와도 말이 끊긴다(셋을 한 맥에서 내리 켜 보려다 35분 동안 끝나지 않고 기록 없이 잘린 적이 있다). 그래서
# 한 갈래에서 하나씩만, 다른 것을 다 본 뒤에 켜고, 밖에서 그리는 과정들을 잠깐씩 세워 셋에 하나쯤만 돌게 한다
WEBKIT='com\.apple\.WebKit\.(WebContent|GPU)'
leash() { local p k; while [ -e "$STATE/leash" ]; do p=$(pgrep -f "$WEBKIT" | tr '\n' ' '); for k in 1 2 3 4 5; do kill -STOP $p; sleep 0.14; kill -CONT $p; sleep 0.07; done; if [ -z "$p" ]; then sleep 0.5; fi; done > /dev/null 2>&1; }
part_store() {
  local g a k l; within 400
  for g in "$@"; do
    quit; calm 30; BID="$ID.$g"; k=0; touch "$STATE/leash"
    # launch 는 시험용 값을 모두 주고 켠다. 정식 출시용은 '점검 싸움부터 열라'는 말(OREH_OPEN)을 듣지 않고 첫 화면을 열어야 하고, 살핌과 상자의 줄도 남기지 않아야 한다
    if launch "60-$g-store" "$g/index.html?check=2&first=1"; then
      leash & l=$!
      if seen "다 열림 $ROOT/" 90; then
        for k in 1 2 3 4 5 6 7 8; do      # 첫 화면이 그려졌다고 알려 줄 고리가 없으므로 찍은 것을 보고 안다. 가림막을 첫 화면으로 잘못 안 적이 있다(아이패드에서는 빈 띠 때문에 한 색이 넓지 않다). 그래서 흩어짐으로 가린다
          sleep 10; if shot "60-$g-store" 1 && lim 30 python3 "$HERE/read.py" look "$SHOTS/60-$g-store.png" 20 > /dev/null; then break; fi; k=0; say "아직 가림막"; if [ "$SECONDS" -ge "$END" ]; then break; fi
        done
      fi
      a=$(apppid); rm -f "$STATE/leash"; wait "$l"
    fi
    if [ -z "$(grep -F '다 열림 ' "$LOG")" ]; then why; shot "60-$g-store" 1; note "$g-store" FAIL "정식 출시용이 제시간에 열리지 않음: $(tail -4 "$LOG" | cut -c1-240 | tr '\n' ' ')"; continue; fi
    if [ "$(grep -F '열기 ' "$LOG" | head -1)" != "[oreh] 열기 $ROOT/$g/index.html" ] || grep -qE '살핌 |상자 |살아 있는 웹 화면|화면 경고|바깥 주소 시험' "$LOG" || [ -z "$a" ]; then note "$g-store" FAIL "시험용 값을 들었거나 앱이 꺼짐(앱 과정 ${a:-없음}): $(head -8 "$LOG" | cut -c1-200 | tr '\n' ' ')"
    elif [ "$k" -gt 0 ]; then note "$g-store" PASS "정식 출시용이 첫 화면을 띄움(60-$g-store). 시험용 값은 듣지 않음: $(cut -c8-160 "$LOG" | tr '\n' '/' | cut -c1-420)"
    else note "$g-store" FAIL "정식 출시용이 열렸고 시험용 값도 듣지 않으나, 첫 화면이 그려진 것을 보지 못함(60-$g-store)"; fi
  done
  quit
}

# 그림을 맡는 과정만 죽여 본다: gpudeath <g>.  메모리가 모자라 아이폰이 그것만 죽이면, 웹 화면은 살아 있어도 게임이 담아 둔 그림이 모두 빈다. 앱이 알아차려(App/bridge.js 의 ⑤) 같은 게임을 다시 열어야 한다
fight() { ask "window.__game.goto(\"$2\");\"went\"" 30 && till 200 fights "$1"; }       # 첫 화면에서 바로 싸움으로: fight <g> <게임이 아는 이름>
killgpu() { local p; p=$(gpupid); if lives "$p"; then kill -9 "$p" && killed && say "그림을 맡는 과정 $p 를 죽임"; else say "죽일 그림 과정을 찾지 못함(${p:-없음})"; return 1; fi; }
part_gpudeath() {
  local g="$1" to a s m w="앱이 알아차려"; case "$g" in g1) to=battle:chuncheon ;; g2) to=mission:chuncheon ;; *) to=field:chuncheon ;; esac
  quit; BID="$ID"; calm 60; within 660
  if ! { launch "43-$g-gpudeath" "$g/index.html" && titled "$g/index.html" && fight "$g" "$to"; }; then shot "43-$g-gpu-before" 1; note "$g-gpudeath" FAIL "싸움이 열리지 않아 해 보지 못함: $(probe)"; return; fi
  shot "43-$g-gpu-before"; a=$(apppid)
  ask '(function(){var c=document.createElement("canvas"),g=c.getContext("2d"),t0=performance.now(),i,a;c.width=c.height=2;g.fillStyle="#0c0";g.fillRect(0,0,2,2);g.getImageData(0,0,1,1);a=performance.now();for(i=0;i<40;i++)g.getImageData(0,0,1,1);return "first "+(a-t0).toFixed(1)+"ms, each "+((performance.now()-a)/40).toFixed(2)+"ms"})()' 30 && say "싸우는 도중에 점 하나를 읽는 데 걸리는 시간: $(tell '시킨 일의 답')"
  # ① 앞에서 싸우는 도중에
  here; m="$MARK"; if ! killgpu; then note "$g-gpudeath" FAIL "죽일 과정을 찾지 못함"; return; fi
  shot "44-$g-gpu-gone" 1      # 앱이 알아차리기 전의 화면이 찍히면, 그대로 두었을 때 어떻게 되는지 보인다
  if seen '과정이 닫힘 (1번째' 60 && seen "열기 $ROOT/$g/index.html?q=low" 15; then
    s=$(tell -e '닫힘' -e '열기'); if ! has '그림 과정이 닫힘'; then w="웹 화면의 과정까지 함께 죽어 앱이"; fi
    if titled "$g/index.html?q=low" && fight "$g" "$to" && shot "45-$g-gpu-after" && [ "$(apppid)" = "$a" ]; then note "$g-gpudeath" PASS "그림을 맡는 과정을 죽이니 $w 같은 게임을 가볍게 다시 열었고, 거기서 연 싸움이 돎(45-$g-gpu-after). 앱은 꺼지지 않음. $s"
    else shot "45-$g-gpu-after" 1; note "$g-gpudeath" FAIL "다시 열었으나 싸움이 돌지 않음: $(probe)"; fi
    # ② 뒤에 있는 동안에: 앞으로 오면 품질을 낮추지 않고 조용히 다시 연다
    here; away; if seen '앞에서 물러남' 30; then sleep 3; killgpu; sleep 3; back; fi
    if seen "뒤에 있는 동안 " 60 && seen '조용히 다시 엶' 10 && titled "$g/index.html" && sleep 2 && shot "46-$g-gpu-back" && [ "$(apppid)" = "$a" ]; then note "$g-gpudeath-behind" PASS "뒤에 있는 동안 죽이니, 앞으로 왔을 때 같은 게임을 제 품질로 조용히 다시 엶(46-$g-gpu-back). $(tell -e '닫힘' -e '조용히' -e '열기')"
    else shot "46-$g-gpu-back" 1; note "$g-gpudeath-behind" FAIL "$(fresh | grep -vF '살핌 {' | tail -5 | cut -c1-200 | tr '\n' ' ') $(probe)"; fi
  else shot "45-$g-gpu-after" 1; note "$g-gpudeath" FAIL "앱이 알아차리지 못함: $(fresh | grep -vF '살핌 {' | tail -5 | cut -c1-200 | tr '\n' ' ') $(probe)"; fi
  quit      # 일부러 죽인 뒤 다시 열 때까지 게임이 남긴 오류는 탓하지 않는다: 이름을 바꾸어 적는다
  awk -v m="$m" 'NR == m + 1 || index($0, "앞에서 물러남") { bad = 1 } index($0, "열기 ") { bad = 0 } NR > m && bad { sub(/화면 오류: /, "화면 오류(일부러 죽인 뒤): ") } { print }' "$LOG" > "$LOG.new" && mv "$LOG.new" "$LOG"
}

part_deaths() {
  local g="$1" a k n=0; quit; BID="$ID.$g.test"; within 330
  if ! { launch "40-$g-deaths" '' && seen '"ready":true,"screen":"title"' 150; }; then note "$g-deaths" FAIL "첫 화면이 되지 않음: $(probe)"; return; fi
  a=$(apppid)
  while [ "$n" -lt 6 ]; do                                                      # 맥이 느려 1분을 넘기면 앱은 처음부터 다시 센다. 그래서 여섯 번까지 해 본다
    n=$((n + 1)); here; killweb; if ! seen '화면 과정이 닫힘' 30; then break; fi
    if seen '안내 글: ' 3; then break; fi
    seen "\"href\":\"oreh://app/$g/index.html?q=low\",\"ready\":true" 60; say "${n}번째: $(tell -e '닫힘' -e '열기')"; if [ "$n" = 2 ]; then shot "40-$g-second" 1; fi
  done
  if fresh | grep -qF '안내 글: 게임이 자꾸 멈춥니다.'; then
    sleep 12; shot "41-$g-waits"
    if fresh | grep -qF '열기 '; then note "$g-deaths" FAIL "안내 글을 띄우고도 저절로 다시 엶: $(tell '열기')"; else note "$g-deaths" PASS "잇따라 죽으니(${n}번 죽임) 가볍게 다시 열다가 멈추고 안내 글을 띄움. 12초가 지나도 저절로 열지 않음: $(grep -F -e '닫힘 (' -e '열기 ' "$LOG" | cut -c8-90 | tr '\n' ' ')"; fi
    give '"tap"'; if seen '안내 글을 누름' 20 && seen "\"href\":\"oreh://app/$g/index.html?q=low\",\"ready\":true,\"screen\":\"title\"" 90 && drawn 60 && sleep 3 && shot "42-$g-after-tap"; then note "$g-tap-reopens" PASS "안내 글을 누르니 그 게임의 첫 화면이 가볍게(q=low) 열려 그려짐(42-$g-after-tap)"; else note "$g-tap-reopens" FAIL "$(fresh | tail -4 | cut -c1-240 | tr '\n' ' ')"; fi
  else shot "41-$g-waits" 1; note "$g-deaths" FAIL "${n}번 죽여도 안내 글이 뜨지 않음: $(grep -F -e '닫힘 (' -e '열기 ' "$LOG" | cut -c8-90 | tr '\n' ' ')"; fi
  k=$(apppid); if [ -n "$a" ] && [ "$a" = "$k" ]; then note "$g-app-survives" PASS "그동안 앱(과정 $a)은 한 번도 꺼지지 않음"; else note "$g-app-survives" FAIL "앱 과정이 ${a:-없음} 에서 ${k:-없음} 으로 바뀜"; fi
}

# 위가 덮인 동안, 그리고 적자마자 꺼졌을 때: cover <g>
#   <g>-cover   알림 센터나 제어 센터가 위를 덮은 동안 싸움이 서 있고, 벗겨져도 멈춤 창에서 기다리다가, '이어서'를 누르면 이어지는가(App/bridge.js 의 ⑥). 시험기에서는 알림 센터를 내릴 길이 없다. 그래서 아이폰이 그때 앱에 하는 말(앞에서 물러남, 앞에 있음)을 시험용 앱이 스스로 되풀이한다
#   <g>-rest    그 멈춤 창이 떠 있는 동안 뒤의 싸움터를 거의 그리지 않는가(열). 방어선은 1초에 다섯 장, 나머지 둘은 한 장도 그리지 않는다
#   <g>-saved   저장을 적은 바로 그 순간에 앱이 죽어도 다시 켜면 남아 있는가. 이긴 직후에 앱을 밀어 닫는 것보다 더 모진 일이다. 웹 화면의 기록만 믿으면 가끔 사라진다(0.5초쯤 모았다가 적는다)
#   <g>-mirror  웹 화면의 기록을 통째로 지워도, 앱 쪽에 적어 둔 것(App/Kept.swift)으로 되살아나는가
CLOCK='(function(){var s=window.__game.state||{},b=s.battle&&typeof s.battle==="object"?s.battle:s.field&&typeof s.field==="object"?s.field:s,go=[].filter.call(document.querySelectorAll("button"),function(e){return /이어서|이어 하기|이어하기/.test(e.textContent)&&e.getBoundingClientRect().width>0})[0];'
clock() { ask "${CLOCK}return \"t=\"+Number(b.t||0).toFixed(2)+\" hidden=\"+document.hidden+\" window=\"+!!go})()" 30 && fresh | grep -F '시킨 일의 답: ' | tail -1 | sed 's/.*시킨 일의 답: //'; }      # 싸움의 시계, 게임이 가려진 줄 아는지, 멈춤 창이 떠 있는지
press() { ask "${CLOCK}if(!go)return \"none\";var r=go.getBoundingClientRect(),o={bubbles:true,cancelable:true,composed:true,pointerId:7,pointerType:\"touch\",isPrimary:true,button:0,clientX:r.x+r.width/2,clientY:r.y+r.height/2};go.dispatchEvent(new PointerEvent(\"pointerdown\",o));setTimeout(function(){go.dispatchEvent(new PointerEvent(\"pointerup\",o));go.click()},150);return \"pressed\"})()" 30 && said pressed; }
# 그래픽 칩에 그리라고 시킨 적이 있는 장만 센다. count 로 세기 시작하고, rate 로 그때부터 1초에 몇 장이었는지 읽는다
count() { ask '(function(){var C=window.__drawn={n:0,on:0,t:performance.now()},P=WebGL2RenderingContext.prototype;["drawArrays","drawElements","drawArraysInstanced","drawElementsInstanced"].forEach(function(k){var o=P[k];P[k]=function(){if(!C.on){C.on=1;C.n++;setTimeout(function(){C.on=0},0)}return o.apply(this,arguments)}});return "counting"})()' 30; }
rate() { ask '(function(){var C=window.__drawn;return "drawn="+(C.n/(performance.now()-C.t)*1000).toFixed(1)})()' 30 && fresh | grep -F '시킨 일의 답: drawn=' | tail -1 | sed 's/.*drawn=//' | grep -oE '^[0-9.]+'; }
bared() { tail -n +"$(($1 + 1))" "$LOG" | grep -qF '앞에 있음'; }
dead() { ! lives "$1"; }
part_cover() {
  local g="$1" to a b c d m s p n r k; case "$g" in g1) to=battle:chuncheon ;; g2) to=mission:chuncheon ;; *) to=field:chuncheon ;; esac
  quit; BID="$ID.$g.test"; calm 60; within 660
  if ! { launch "53-$g-cover" '' && titled "$g/index.html" && fight "$g" "$to"; }; then shot "53-$g-cover" 1; note "$g-cover" FAIL "싸움이 열리지 않아 해 보지 못함: $(probe)"; return; fi
  ask 'document.body.dispatchEvent(new PointerEvent("pointerdown",{bubbles:true}));"touched"' 30
  give '#cover 24'; m="$MARK"
  if seen '덮인 동안 게임을 세움' 15; then
    sleep 2; a=$(clock); sleep 5; b=$(clock); shot "53-$g-covered" 1; till 60 bared "$m"; sleep 2; c=$(clock); sleep 3; d=$(clock); s="덮인 동안 ${a} → ${b}, 벗겨진 뒤 ${c} → ${d}"
    count; sleep 5; r=$(rate); case "$g" in g1) k=8 ;; *) k=1 ;; esac
    if [ -z "$r" ]; then note "$g-rest" LOOK "그린 장수를 세지 못함: $(tell '시킨 일의 답')"; elif awk "BEGIN {exit !($r <= $k)}"; then note "$g-rest" PASS "멈춤 창이 떠 있는 동안 1초에 ${r}장만 그림(${k}장까지)"; else note "$g-rest" FAIL "멈춤 창 뒤에서 1초에 ${r}장을 그림(${k}장까지여야 함)"; fi
    case "$a" in *'hidden=true window=true') ;; *) a=bad ;; esac
    if [ "$a" = "$b" ] && [ "${a/hidden=true/hidden=false}" = "$c" ] && [ "$c" = "$d" ] && press && till 90 fights "$g"; then note "$g-cover" PASS "위가 덮인 동안 싸움이 서 있고, 벗겨져도 멈춤 창에서 기다리다가, 누르니 이어짐(53-$g-covered). $s"
    else shot "53-$g-uncovered" 1; note "$g-cover" FAIL "$s. 그 뒤: $(tell '시킨 일의 답') $(probe 300)"; fi
  else note "$g-cover" FAIL "덮여도 게임이 서지 않음: $(tail -n +"$((m + 1))" "$LOG" | grep -vF '살핌 {' | tail -4 | cut -c1-200 | tr '\n' ' ')"; fi
  p=$(apppid); s="at-once-$RANDOM"; give "#die localStorage.setItem(\"oreh.smoke\",\"$s\")"
  if [ -n "$p" ] && till 30 dead "$p" && sleep 1 && launch "54-$g-after-die" '' && titled "$g/index.html" && ask '"smoke="+localStorage.getItem("oreh.smoke")' 30; then
    if said "smoke=$s"; then note "$g-saved" PASS "저장을 적자마자(같은 순간에) 앱을 죽였는데도, 다시 켜니 남아 있음"; else note "$g-saved" FAIL "적자마자 죽이니 저장이 사라짐: $(tell '시킨 일의 답') (적은 것 $s)"; fi
  else note "$g-saved" FAIL "죽였다가 다시 켜지 못함(앱 과정 ${p:-없음}): $(fresh | tail -3 | cut -c1-240 | tr '\n' ' ')"; fi
  quit; a=$(sim 30 get_app_container "$DEV" "$BID" data 2> /dev/null); n=0
  if [ -n "$a" ] && [ -d "$a/Library/WebKit" ]; then n=$(find "$a/Library/WebKit" -type f -iname '*localstorage*' | grep -c ''); find "$a/Library/WebKit" -type f -iname '*localstorage*' | sed 's/.*WebKit/   지움: WebKit/' | cut -c1-200; find "$a/Library/WebKit" -type f -iname '*localstorage*' -delete; fi
  if [ "$n" = 0 ]; then note "$g-mirror" LOOK "웹 화면이 기록을 적은 파일을 찾지 못해 해 보지 못함: $(ls "$a/Library/WebKit" 2> /dev/null | tr '\n' ' ')"
  elif launch "55-$g-mirror" '' && titled "$g/index.html" && ask '"smoke="+localStorage.getItem("oreh.smoke")' 30; then
    if said "smoke=$s"; then note "$g-mirror" PASS "웹 화면의 기록(파일 ${n}개)을 통째로 지우고 켜도 앱 쪽에 적어 둔 것으로 되살아남. $(grep -F '앱 쪽에 적어 둔 기록' "$LOG" | tail -1 | cut -c8-60)"; else note "$g-mirror" FAIL "웹 화면의 기록을 지우니 사라짐: $(tell '시킨 일의 답') $(grep -F '앱 쪽' "$LOG" | tail -3 | cut -c8-120 | tr '\n' ' ')"; fi
  else note "$g-mirror" FAIL "웹 화면의 기록을 지우고 나서 다시 켜지 못함: $(fresh | tail -3 | cut -c1-240 | tr '\n' ' ')"; fi
}

# 점검하던 도중에 앱이 통째로 꺼진다(전화기가 메모리를 거두어 갔을 때와 같은 일): cut <g>.  다시 켜면 그 게임의 첫 화면 위에 그때까지 적은 점검표가 뜨고, '쓰는 중에 꺼짐'이 적혀 있어야 한다
part_cut() {
  local g="$1" a; quit; BID="$ID.$g.test"; calm 30; within 400
  # 사람이 하듯 첫 화면의 단추로 점검을 시작한다: '발열 점검' → '30분 점검 시작'
  if ! { launch "47-$g-cut" '' && titled "$g/index.html" && ask 'document.querySelector("#trial > button").click();document.querySelector("#trial > div button").click();"pressed"' 30 && seen "열기 $ROOT/$g/index.html?check=30&first=1" 20 && till 200 fights "$g"; }; then shot "47-$g-cut" 1; note "$g-cut" FAIL "'30분 점검 시작'을 눌러도 싸움이 열리지 않음: $(tell '시킨 일' ) $(probe)"; return; fi
  sleep 12; sim 30 terminate "$DEV" "$BID" > /dev/null 2>&1; sleep 2; say "싸우던 앱을 통째로 끔"      # 점검은 10초마다 적어 둔다
  if launch "48-$g-after-cut" '' && seen '점검 결과"' 150 && drawn 60 && ask 'document.querySelector("#oc textarea").value.replace(/\s+/g," ")' 30; then
    sleep 2; shot "48-$g-after-cut"; a=$(fresh | grep -F '시킨 일의 답: ' | tail -1 | cut -c1-420)
    case "$a" in *" 꺼짐1"*"지난번 닫힘: 쓰는 중에 꺼짐"*) note "$g-cut" PASS "'발열 점검'에서 '30분 점검 시작'을 누르니 점검이 시작됨. 점검하던 앱을 통째로 껐다가 켜니 그때까지 적은 점검표가 뜸(48-$g-after-cut): ${a#*시킨 일의 답: }" ;; *) note "$g-cut" FAIL "점검표에 꺼진 일이 제대로 적히지 않음: $a" ;; esac
  else shot "48-$g-after-cut" 1; note "$g-cut" FAIL "다시 켠 뒤 점검표가 뜨지 않음: $(tell '시킨 일') $(probe)"; fi
}

part_finish() {
  local n k did; within 150; touch "$STATE/stop"; did=$(grep '^PASS ' "$RESULT" | grep -cvE '^PASS (boot|install) ')      # 여기서 스스로 적는 것을 빼고, 정말 해 본 것이 몇 가지인가
  # 시험이 죽이지 않았는데 죽은 과정: 앱이 알아차려 다시 열었더라도 놀던 사람은 하던 싸움을 잃는다. 그래서 한 번이라도 '안 됨'이다. 맥이 멈춰 있던 바로 그때 한 번뿐이면 눈으로 보게 한다(LOOK)
  n=$(python3 "$HERE/read.py" lost "$STATE/killed" "$LOGS/load.txt" "$LOGS"/*.err 2>&1); k=$?
  case "$k" in 0) note nothing-lost PASS "시험이 일부러 죽인 것($(grep -c '' "$STATE/killed")번) 말고는 웹 화면이나 그림을 맡는 과정이 죽은 적이 없음" ;; 10) note nothing-lost LOOK "맥이 30초 넘게 멈춘 바로 그때 과정이 한 번 죽었고, 앱이 알아차려 같은 게임을 다시 엶: $n" ;; 11) note nothing-lost FAIL "시험이 시키지 않았는데 과정이 죽음: $n" ;; *) note nothing-lost FAIL "세어 보지 못함($k): $n" ;; esac
  echo "===== 화면마다: 그린 장수, 오류, 경고"; python3 "$HERE/read.py" pages $(ls "$LOGS"/*.err 2> /dev/null)
  echo "===== 맥의 사정"; python3 "$HERE/read.py" load "$LOGS/load.txt"
  echo "===== 무엇이 맥을 썼나(1분에 한 번. * 는 시험기 속의 것)"; head -90 "$LOGS/procs.txt" 2> /dev/null
  if [ -s "$LOGS/gpu.txt" ]; then echo "===== 그림을 맡는 과정이 커졌을 때 무엇이 자리를 차지했나"; cat "$LOGS/gpu.txt"; fi
  echo "===== 시험기에서 내보낸 일꾼"; grep -c '^나감' "$LOGS/hush.txt" 2> /dev/null; grep '^못 함' "$LOGS/hush.txt" 2> /dev/null | head -8
  echo "===== 스스로 죽은 기록(DiagnosticReports)"; n=$HOME/Library/Logs/DiagnosticReports; cp "$n"/*[Kk]eepers*.ips "$n"/*WebKit*.ips "$LOGS/" 2> /dev/null; python3 "$HERE/read.py" crash "$LOGS" "$n" /Library/Logs/DiagnosticReports
  if ls "$LOGS"/*[Kk]eepers*.ips "$LOGS"/*WebKit*.ips > /dev/null 2>&1; then note no-crash FAIL "앱이나 웹 화면이 스스로 죽은 기록이 있음"; else note no-crash PASS "앱도 웹 화면도 스스로 죽은 기록이 없음"; fi
  for n in "$STATE"/going-*; do if [ -e "$n" ]; then n=$(basename "$n"); note "${n#going-}" FAIL "정한 시간이 지나 도중에 잘림"; fi; done
  if ls "$STATE"/starved* > /dev/null 2>&1; then note mac-held-up FAIL "$(cat "$STATE"/starved* | tr '\n' ' ')"; fi
  if grep -qs '화면 오류: ' "$LOGS"/*.err; then note no-page-errors FAIL "화면 안에서 난 오류 $(cat "$LOGS"/*.err | grep -c '화면 오류: ')줄(위의 '화면마다'를 볼 것)"; else note no-page-errors PASS "화면 안에서 난 오류(console.error, 잡지 못한 오류)가 한 줄도 없음"; fi
  n=$(cat "$LOGS"/*.err 2> /dev/null | grep -E '^\[oreh\] (없는 파일|열지 못함|없는 화면)' | cut -c8-160 | sort | uniq -c | head -12 | tr '\n' '/'); if [ -n "$n" ]; then note no-missing-files FAIL "앱 안에서 찾지 못한 것이 있음: $n"; else note no-missing-files PASS "앱 안에서 찾지 못한 파일이 하나도 없음"; fi
  sim 60 shutdown "$DEV" > /dev/null 2>&1                                        # 시험기를 꺼서 뒤에 남은 일(실제 아이폰용으로 만들어 보기)에 맥을 비워 준다
  echo; echo "===== 결과 ====="; cat "$RESULT"; echo "================"
  if grep -q '^FAIL ' "$RESULT"; then echo "안 된 것이 $(grep -c '^FAIL ' "$RESULT")가지 있습니다."; exit 1; fi
  if grep -q '^LOOK ' "$RESULT"; then echo "사람이 볼 것(LOOK)이 $(grep -c '^LOOK ' "$RESULT")가지 있습니다."; fi
  if [ "$did" = 0 ]; then echo "해 본 것이 하나도 없습니다."; exit 1; fi
}

job="$1"; shift
if [ "$job" = finish ]; then part_finish; exit 0; fi
rm -f "$STATE/leash"; was=$(grep -c '^FAIL ' "$RESULT"); going="$STATE/going-$job${1:+-$1}"; touch "$going"
if [ "$job" = boot ]; then part_boot
elif [ ! -e "$STATE/ready" ]; then note "$job${1:+-$1}" FAIL "시험기가 준비되지 않아 하지 못함"
else
  if starved; then mv "$STATE/starved" "$STATE/starved-$(date +%H%M%S)"; fi      # 앞의 일에서 파수꾼이 게임을 껐더라도 다음 일은 해 본다(앞의 일은 이미 '안 됨'으로 적혔다)
  "part_$job" "$@"
fi
rm -f "$going"
[ "$(grep -c '^FAIL ' "$RESULT")" = "$was" ]                                   # 이 일에서 안 된 것이 있으면 1: 도는 중에도 어느 일이 잘못됐는지 밖에서 보인다. 다음 일은 그래도 이어서 한다(ios.yml)
