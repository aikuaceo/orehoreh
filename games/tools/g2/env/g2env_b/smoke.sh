#!/bin/bash
# 연기 기둥 셋을 굽는다(계산 줄에서): test/calc tools/g2/env/g2env_b/smoke.sh [크기배율]
G=/work/games; T=$G/tools/g2/env/g2env_b; O=$G/art/g2env_b/smoke; P=/opt/art/bin/python; Z=${1:-.62}
$P -I $T/smoke.py $O/t2 5 .22 tall || exit 1
$P -I $T/smoke.py $O/p1 5 $Z tall; $P -I $T/smoke.py $O/p2 12 $Z wide; $P -I $T/smoke.py $O/p3 23 $Z thin
