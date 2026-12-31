#!/bin/bash
# 파수꾼: 빌린 맥(셈틀 3개, 메모리 7GB)이 시험기와 게임을 버티지 못하고 통째로 멈추는 일을 막는다.
#   sudo nice -n -20 bash guard.sh <결과 폴더> &        <결과 폴더>/state/stop 이 생기면 끝난다
# 맥이 멈추면 GitHub 와 연결이 끊겨 그때까지의 로그가 하나도 남지 않는다(첫 시험은 연결이 끊긴 채 로그 없이 끝났다). 그래서
#   ① 5초마다 맥의 부담과 앱의 세 과정(앱, 웹 화면, 그림)이 쓰는 메모리를 logs/load.txt 에 한 줄로 적고, 1분에 한 번은 무엇이 셈틀과 메모리를 많이 쓰는지 logs/procs.txt 에 적는다
#   ② 우리 시험과 상관없는 시험기 속 과정(위젯, 건강, 뉴스 …)은 맨 뒤로 물린다: 맥이 놀 때만 돈다
#   ③ 그림을 맡는 과정이 400MB 를 넘으면 무엇이 자리를 차지하는지 세 번까지 logs/gpu.txt 에 적는다(1안은 첫 장을 그리기 직전 몇 초 동안만 커졌다가 돌아온다)
#   ④ 메모리가 30초 넘게 바닥이거나 디스크가 1GB 아래로 내려가면 게임을 끄고 state/starved 에 까닭을 적는다(시험은 '안 됨'으로 끝나고 로그는 남는다)
#   ⑤ 게임이 도는 동안 맥이 2분 반 넘게 한 번도 숨을 돌리지 못했을 때도 그렇게 한다(이 파수꾼은 맨 앞차례인데도 5초마다 돌 것이 그만큼 밀린 것이다. 잘 끝난 날에는 길어야 50초 밀렸다)
# 이 로그는 누구나 볼 수 있으므로 과정의 이름만 적고, 과정에 넘긴 값은 적지 않는다.
set -u
OUT="$1"; L="$OUT/logs/load.txt"; bad=0; peeks=0; last=$SECONDS; end=$((SECONDS + 3000)); next=$((SECONDS + 30)); low=" "
NOISY='Widget|Health|Fitness|News|Maps|Weather|Stocks|Tips|Podcasts|Reminders|Photos|Siri|Intelligence|intelligence|Suggest|suggest|biome|Biome|knowledge|proactive|chronod|spotlight|Spotlight|searchd|analysisd|healthd|healthappd|geod|navd|homed|gamed|nano|triald|generative|modelmanager|modelcatalog|callhistory|remindd|calaccessd|contactsd|ScreenTime|UsageTracking|FamilyControls|Snapshot|Extension'
num() { case "$1" in '' | *[!0-9.]*) echo 0 ;; *) echo "${1%.*}" ;; esac; }
# 많이 쓰는 것부터 열두 가지: top12 <ps 의 차례(-r 셈틀, -m 메모리)>.  시험기 속의 것에는 * 를 붙인다
top12() { ps -Axo pcpu,rss,comm "$1" 2> /dev/null | awk 'NR > 1 && NR <= 13 {c = $1; r = $2; $1 = $2 = ""; s = /RuntimeRoot/ ? "*" : ""; sub(/.*\//, ""); sub(/^ */, ""); printf "%s%s %d%% %dMB, ", s, substr($0, 1, 34), c, r / 1024}'; }
while [ "$SECONDS" -lt "$end" ] && [ ! -e "$OUT/state/stop" ]; do
  level=$(num "$(sysctl -n kern.memorystatus_vm_pressure_level 2> /dev/null)")                       # 1 보통, 2 모자람, 4 바닥
  free=$(num "$(memory_pressure -Q 2> /dev/null | awk '/free percentage/ {gsub("%", "", $NF); print $NF}')")
  swap=$(num "$(sysctl -n vm.swapusage 2> /dev/null | sed -n 's/.*used = \([0-9.]*\)M.*/\1/p')")
  disk=$(num "$(df -m / 2> /dev/null | awk 'NR == 2 {print $4}')")
  load=$(sysctl -n vm.loadavg 2> /dev/null | awk '{print $2 "/" $3}')
  # 이름이 잘리지 않게 파일의 자리를 통째로 받아 끝의 이름만 본다. 웹 화면의 과정은 WebContent, 그림을 맡는 과정은 GPU 라는 이름이 들어 있다. SimMetalHost 는 시험기의 그림을 맥에서 대신 그리는 과정이다
  ours=$(ps -Axo rss,comm 2> /dev/null | awk '{r = $1; $1 = ""; if (/RuntimeRoot/) {t += r; m++} sub(/.*\//, "")} /^ ?Keepers$/ {a += r} /WebContent/ {w += r; n++} /WebKit.*GPU|GPUExtension/ {g += r} /SimMetalHost/ {h += r} END {printf "앱%d 웹%d(%d개) 그림%d 맥의그림%d 시험기%d(%d개)", a / 1024, w / 1024, n, g / 1024, h / 1024, t / 1024, m}')
  busy=$(top12 -r | cut -d, -f1-4)
  echo "$(date +%H:%M:%S) 부담 $load 메모리단계 $level 남음 $free% 스왑 ${swap}MB 디스크 ${disk}MB | $ours | $busy" >> "$L"
  if [ "$peeks" -lt 3 ] && [ "$(num "$(echo "$ours" | sed -n 's/.*개. 그림\([0-9]*\) .*/\1/p')")" -gt 400 ]; then
    peeks=$((peeks + 1)); p=$(ps -Axo pid,rss,comm 2> /dev/null | awk '/WebKit.*GPU|GPUExtension/ && $2 > m {m = $2; p = $1} END {print p}')
    { echo "== $(date +%H:%M:%S) $ours"; footprint "$p" 2>&1 | grep -v '^ *$' | cut -c1-120 | head -32; } >> "$OUT/logs/gpu.txt"
  fi
  if [ "$SECONDS" -ge "$next" ]; then
    next=$((SECONDS + 60)); { echo "== $(date +%H:%M:%S) 과정 $(ps -Ax | wc -l | tr -d ' ')개, 부담 $load, 맨 뒤로 물린 것 $(echo "$low" | wc -w | tr -d ' ')개"; echo "셈틀: $(top12 -r)"; echo "메모리: $(top12 -m)"; } >> "$OUT/logs/procs.txt"
  fi
  for p in $(ps -Axo pid,comm 2> /dev/null | grep RuntimeRoot | sed 's|^ *\([0-9]*\) .*/\([^/]*\)$|\1 \2|' | grep -E " .*($NOISY)" | grep -v -E 'WebKit|SpringBoard|Safari|Shar' | cut -d' ' -f1); do
    case "$low" in *" $p "*) ;; *) taskpolicy -b -p "$p" 2> /dev/null; low="$low$p " ;; esac
  done
  if [ "$level" -ge 4 ]; then bad=$((bad + 1)); else bad=0; fi
  why=""
  if [ "$bad" -ge 6 ]; then why="맥의 메모리가 30초 넘게 바닥(스왑 ${swap}MB)"; fi
  if [ "$disk" -gt 0 ] && [ "$disk" -lt 1024 ]; then why="맥의 디스크가 ${disk}MB 만 남음"; fi
  slow=$((SECONDS - last)); last=$SECONDS
  if [ "$slow" -gt 150 ] && pgrep -f 'Keepers\.app/Keepers' > /dev/null; then why="맥이 ${slow}초 동안 멈춰 있었음"; fi
  if [ -n "$why" ]; then
    echo "$(date +%H:%M:%S) 파수꾼이 게임을 끔: $why" | tee -a "$L" >> "$OUT/state/starved"
    pkill -9 -f 'Keepers\.app/Keepers'; pkill -9 -f 'com\.apple\.WebKit\.(WebContent|GPU)'
    bad=0; sleep 20; last=$SECONDS
  fi
  sleep 5
done
