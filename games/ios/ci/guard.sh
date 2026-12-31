#!/bin/bash
# 파수꾼: 빌린 맥(메모리 7GB)이 시험기와 게임을 버티지 못하고 통째로 멈추는 일을 막는다.
#   sudo nice -n -10 bash guard.sh <결과 폴더> &        <결과 폴더>/state/stop 이 생기면 끝난다
# 맥이 멈추면 GitHub 와 연결이 끊겨 그때까지의 로그가 하나도 남지 않는다(첫 시험은 연결이 끊긴 채 로그 없이 끝났다). 그래서
#   ① 5초마다 맥의 부담과 앱의 세 과정(앱, 웹 화면, 그림)이 쓰는 메모리를 logs/load.txt 에 한 줄로 적고
#      (1분에 한 번은 맥을 가장 많이 쓰는 과정 스무 가지를 logs/procs.txt 에)
#   ② 메모리가 30초 넘게 바닥이거나 디스크가 1GB 아래로 내려가면 게임을 끄고 state/starved 에 까닭을 적는다(시험은 '안 됨'으로 끝나고 로그는 남는다)
set -u
OUT="$1"; L="$OUT/logs/load.txt"; bad=0; end=$((SECONDS + 3000)); next=$((SECONDS + 45))
num() { case "$1" in '' | *[!0-9.]*) echo 0 ;; *) echo "${1%.*}" ;; esac; }
while [ "$SECONDS" -lt "$end" ] && [ ! -e "$OUT/state/stop" ]; do
  level=$(num "$(sysctl -n kern.memorystatus_vm_pressure_level 2> /dev/null)")                       # 1 보통, 2 모자람, 4 바닥
  free=$(num "$(memory_pressure -Q 2> /dev/null | awk '/free percentage/ {gsub("%", "", $NF); print $NF}')")
  swap=$(num "$(sysctl -n vm.swapusage 2> /dev/null | sed -n 's/.*used = \([0-9.]*\)M.*/\1/p')")
  disk=$(num "$(df -m / 2> /dev/null | awk 'NR == 2 {print $4}')")
  load=$(sysctl -n vm.loadavg 2> /dev/null | awk '{print $2 "/" $3}')
  # 이름이 잘리지 않게 파일의 자리를 통째로 받아 끝의 이름만 본다. 웹 화면의 과정은 WebContent, 그림을 맡는 과정은 GPU 라는 이름이 들어 있다
  ours=$(ps -Axo rss,comm 2> /dev/null | awk '{r = $1; $1 = ""; sub(/.*\//, "")} /^ ?Keepers$/ {a += r} /WebContent/ {w += r; n++} /WebKit.*GPU|GPUExtension/ {g += r} END {printf "앱%d 웹%d(%d개) 그림%d", a / 1024, w / 1024, n, g / 1024}')
  busy=$(ps -Axo pcpu,rss,comm -r 2> /dev/null | awk 'NR > 1 && NR <= 5 {c = $1; r = $2; $1 = $2 = ""; sub(/.*\//, ""); sub(/^ */, ""); printf "%s %d%% %dMB, ", substr($0, 1, 30), c, r / 1024}')
  echo "$(date +%H:%M:%S) 부담 $load 메모리단계 $level 남음 $free% 스왑 ${swap}MB 디스크 ${disk}MB | $ours | $busy" >> "$L"
  if [ "$SECONDS" -ge "$next" ]; then      # 1분에 한 번은 무엇이 맥을 쓰는지 스무 가지를 적는다(이름만. 이 로그는 누구나 볼 수 있으므로 과정에 넘긴 값은 적지 않는다)
    next=$((SECONDS + 60)); { echo "== $(date +%H:%M:%S) 과정 $(ps -Ax | wc -l | tr -d ' ')개, 부담 $load"; ps -Axo pcpu,rss,etime,comm -r | awk 'NR > 1 && NR <= 21' | cut -c1-200; } >> "$OUT/logs/procs.txt"
  fi
  if [ "$level" -ge 4 ]; then bad=$((bad + 1)); else bad=0; fi
  why=""
  if [ "$bad" -ge 6 ]; then why="맥의 메모리가 30초 넘게 바닥(스왑 ${swap}MB)"; fi
  if [ "$disk" -gt 0 ] && [ "$disk" -lt 1024 ]; then why="맥의 디스크가 ${disk}MB 만 남음"; fi
  if [ -n "$why" ]; then
    echo "$(date +%H:%M:%S) 파수꾼이 게임을 끔: $why" | tee -a "$L" >> "$OUT/state/starved"
    pkill -9 -f 'Keepers\.app/Keepers'; pkill -9 -f 'com\.apple\.WebKit\.(WebContent|GPU)'
    bad=0; sleep 20
  fi
  sleep 5
done
