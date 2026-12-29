#!/bin/bash
# 진짜 임무 화면(사람·총·글까지): real.sh <전투> ['[{"t":7},{"t":28}]'] → art/g2env_b/real/<전투>_<초>.jpg 와 한 장으로 모은 <전투>.jpg (앞에 test/heavy 줄을 선다)
G=/work/games; B=$1; O=$G/art/g2env_b/real; mkdir -p $O; rm -f $O/${B}_*.jpg; export OUT=$O/$B LIMIT_S=${LIMIT_S:-46}; D='[{"t":7},{"t":28}]'; export REAL="${2:-$D}"
HEAVY_WAIT=${HW:-2700} $G/test/heavy node $G/test/shot.mjs g2 --page mission.html --size 390x844 --dpr 1 --query "m=$B&intro=0&seed=1${Q:+&$Q}" --time ${T:-90} --do $G/tools/g2/env/g2env_c/real.mjs --out $O/zz_$B.png 2>&1 | cut -c1-600 > $O/$B.log
rm -f $O/zz_$B.png; L=$(ls -tr $O/${B}_*.jpg 2>/dev/null); [ -n "$L" ] && nice -n 10 montage $L -tile x1 -geometry +3+3 -background '#111' -quality 90 $O/$B.jpg; echo "끝 $(date -u +%T)" >> $O/$B.log
