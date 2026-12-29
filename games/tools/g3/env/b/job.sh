#!/bin/bash
# 그릴 것 목록(art/g3env_b/todo.txt)을 위에서부터 하나씩 그린다. 줄에 세워 두고(test/calc tools/g3/env/b/job.sh) 차례가 오면 그때의 목록과 그때의 코드로 그린다.
# 한 줄: <모음 그림 이름> <칸 수> <칸 폭> <SS> <views.json> [모습 이름…]      이미 하나가 돌고 있으면 바로 끝난다(한 사람이 한 번에 하나). 한 번에 최대 MAX 초(기본 900).
G=$(cd "$(dirname "$0")/../../../.." && pwd); A="$G/art/g3env_b"; Q="$A/todo.txt"; exec 7>"$A/job.lock"; flock -n 7 || { echo "이미 하나가 돌고 있다"; exit 0; }
T0=$SECONDS; while (( SECONDS-T0 < ${MAX:-900} )); do
  L=$(head -n1 "$Q" 2>/dev/null); [ -z "$L" ] && break; tail -n +2 "$Q" > "$Q.t"; mv "$Q.t" "$Q"; set -f; set -- $L; set +f; n=$1; c=$2; w=$3; ss=$4; v=$5; shift 5; set -f
  echo "$(date +%T) 시작 $n" >> "$A/job.log"; SS=$ss COLS=$c W=$w "$G/tools/g3/env/b/run.sh" "$v" "$n" "$@" > "$A/$n.log" 2>&1 7>&-; set +f; echo "$(date +%T) 끝 $n $(grep -ci '잘못\|error\|warn' "$A/$n.log")" >> "$A/job.log"
done
