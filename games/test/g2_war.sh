#!/bin/bash
# 45개 전투를 짧은 브라우저 여러 번으로 끝까지 돌린다: test/g2_war.sh [g2_war.mjs 에 넘길 말…]   (처음부터 다시: test/g2_war.sh --again 1)
cd "$(dirname "$0")/.." || exit 1; N=${WAR_RUNS:-60}; first="$*"; rest=$(echo "$*" | sed 's/--again 1//'); L=$(mktemp)
for i in $(seq 1 "$N"); do a="$rest"; [ "$i" = 1 ] && a="$first"
  HEAVY_WAIT=1500 test/first node test/g2_war.mjs $a 2>&1 | tee "$L"; grep -q '남은 전투가 없습니다' "$L" && break; sleep 1; done
rm -f "$L"; node test/g2_war.mjs --list 1 $rest
