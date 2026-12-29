#!/bin/bash
# small.sh <명령...> : 줄을 서지 않아도 되는 작은 계산만 돌린다(test/calc 의 규칙: 30초·400MB 이하). 넘으면 스스로 끈다.
"$@" & P=$!; T0=$(date +%s%N); MX=0
while kill -0 $P 2>/dev/null; do
  R=$(awk '/^VmRSS:/{print int($2/1024)}' /proc/$P/status 2>/dev/null); R=${R:-0}; [ "$R" -gt "$MX" ] && MX=$R
  E=$(( ($(date +%s%N)-T0)/1000000 ))
  if [ "$R" -gt 395 ]; then kill -9 $P 2>/dev/null; echo "small: ${R}MB 로 400MB 를 넘어 껐습니다(${E}ms). test/calc 로 돌리세요."; wait $P 2>/dev/null; exit 75; fi
  if [ "$E" -gt 29000 ]; then kill -9 $P 2>/dev/null; echo "small: 30초를 넘어 껐습니다(${R}MB). test/calc 로 돌리세요."; wait $P 2>/dev/null; exit 75; fi
  sleep 0.1
done
wait $P; X=$?; echo "small: 끝(코드 $X, 가장 많이 쓴 메모리 ${MX}MB)"; exit $X
