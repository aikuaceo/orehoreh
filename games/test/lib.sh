# heavy, first, calc 가 함께 쓰는 함수. 고칠 때는 새 파일로 써서 mv 로 바꾼다(돌고 있는 셸이 읽는 중일 수 있다).
mem_mb(){ awk '/^MemAvailable:/{print int($2/1024)}' /proc/meminfo; }
kills(){ dmesg 2>/dev/null | grep -c 'Killed process'; }
# 메모리가 $1 MB 넘게 남을 때까지 기다린다(최대 $2 초). 그래도 모자라면 그냥 시작한다.
mem_wait(){ local t=$SECONDS; while [ "$(mem_mb)" -lt "$1" ] && [ $((SECONDS-t)) -lt "$2" ]; do sleep 1; done; }
# 돌리고, 도는 동안 커널이 메모리 부족으로 무언가를 껐으면 알려 준다.
run_told(){ local k0 r k1; k0=$(kills); "$@"; r=$?; k1=$(kills)
  if [ "${k1:-0}" -gt "${k0:-0}" ]; then echo "!! 도는 동안 컴퓨터 메모리가 모자라 커널이 프로그램 $((k1-k0))개를 껐습니다. 'Target crashed', 'Killed', 'page closed' 가 보이면 게임 잘못이 아니니 고치지 말고 다시 돌리세요." >&2; fi
  return $r; }
