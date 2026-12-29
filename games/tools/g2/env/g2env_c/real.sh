#!/bin/bash
# real.sh <사본 이름> <전투> [REAL json]  → art/g2env_c/real/<사본>/<전투>_<초>.jpg   (앞에 test/heavy 줄을 선다)
G=/work/games; N=$1; B=$2; O=$G/art/g2env_c/real/$N; mkdir -p $O; export OUT=$O/$B; [ -n "$3" ] && export REAL="$3"
HEAVY_WAIT=${HW:-2700} $G/test/heavy node $G/art/g2env_c/snap/$N/test/shot.mjs g2 --page mission.html --size 390x844 --dpr 1 --query "m=$B&intro=0&seed=1${Q:+&$Q}" --time ${T:-75} --do $G/tools/g2/env/g2env_c/real.mjs --out $O/zz_$B.png > $O/$B.log 2>&1; tail -n 5 $O/$B.log | cut -c1-300
