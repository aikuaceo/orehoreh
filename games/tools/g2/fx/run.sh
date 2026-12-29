#!/bin/bash
# run.sh <장면> <출력 폴더> [sim 옵션…] : 조금씩 끊어 가며 끝까지 돌린다. 브라우저가 아닌 긴 계산이므로 자리는 test/calc 에서 받는다(Q=heavy 로 바꿀 수 있다)
G="$(cd "$(dirname "$0")/../../.." && pwd)"; sc=$1; out=$2; shift 2; mkdir -p "$out"; export HEAVY_WAIT=${HEAVY_WAIT:-2400} CALC_WAIT=${CALC_WAIT:-2400}; BIN=${SIM:-$G/art/g2fx/bin/sim}
for i in $(seq 1 ${PARTS:-7}); do "$G/test/${Q:-calc}" "$BIN" "$sc" "$out" --budget ${BUDGET:-150} "$@"; c=$?; [ $c = 3 ] && continue; [ $c = 75 ] && continue; exit $c; done; exit 3
