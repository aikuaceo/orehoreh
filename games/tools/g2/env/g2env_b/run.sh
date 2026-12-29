#!/bin/bash
# 전장 사진(브라우저 없이): run.sh <이름> '<jobs json>' [한 줄에 몇 장] → art/g2env_b/<이름>.jpg 와 낱장 art/g2env_b/<이름>/ , 기록 .log
G=/work/games; T=$G/tools/g2/env/g2env_b; A=$G/art/g2env_b; N=$1; mkdir -p $A/$N; rm -f $A/$N/*.png; printf '%s' "$2" > $A/$N/jobs.json
CALC_WAIT=${CALC_WAIT:-2400} $G/test/${QUEUE:-calc} nice -n 5 node --max-old-space-size=1400 $T/gl.mjs $A/$N/jobs.json $A/$N > $A/$N.log 2>&1; r=$?
L=$(ls -tr $A/$N/*.png 2>/dev/null); [ -n "$L" ] && nice -n 10 montage $L -tile ${3:-4}x -geometry +3+3 -background '#111' -quality 90 $A/$N.jpg; echo "나감 $r $(date -u +%T)" >> $A/$N.log
