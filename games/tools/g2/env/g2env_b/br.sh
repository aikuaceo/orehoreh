#!/bin/bash
# 진짜 브라우저로 여러 장소를 한 번에: br.sh <이름> '<jobs json>' [한 줄에 몇 장] [폭x높이] [dpr] → art/g2env_b/<이름>.jpg , 낱장 art/g2env_b/<이름>/ , 기록 .log
G=/work/games; T=$G/tools/g2/env/g2env_b; A=$G/art/g2env_b; N=$1; mkdir -p $A/$N; rm -f $A/$N/*.png; printf '%s' "$2" > $A/$N/jobs.json
export JOBS_FILE=$A/$N/jobs.json OUT_DIR=$A/$N HEAVY_WAIT=${HW:-2700} LIMIT_S=${LIMIT_S:-120}
$G/test/heavy node $G/test/shot.mjs g2 --page env.html --query "id=_show&pack=nest&still=1&ui=0${Q:+&$Q}" --size ${4:-390x844} --dpr ${5:-1} --out $A/$N/zz.png --time ${TT:-200} --do $T/br_shots.mjs 2>&1 | cut -c1-1200 > $A/$N.log
rm -f $A/$N/zz.png; L=$(ls -tr $A/$N/*.png 2>/dev/null); [ -n "$L" ] && nice -n 10 montage $L -tile ${3:-4}x -geometry +3+3 -background '#111' -quality 90 $A/$N.jpg; echo "끝 $(date -u +%T)" >> $A/$N.log
