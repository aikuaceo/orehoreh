#!/bin/bash
# pk.sh <장소> <variant json> <VIEWS json> <name> [size] : 브라우저 없는 빠른 미리보기 → art/g2env/pk/<name>.jpg
# 30초를 넘기는 계산이라 함께 쓰는 줄(test/calc)에 선다. 기다림은 CALC_WAIT 초(기본 1800).
G=/work/games; cd $G; O=$G/art/g2env/pk/$4; rm -f ${O}_*.png; CALC_WAIT=${CALC_WAIT:-1800} test/calc nice -n 3 node tools/g2/env/peek.mjs "$1" "$2" "$3" $O ${5:-390x844} 2>&1 | tail -12 | cut -c1-1500
N=$(node -e "console.log(JSON.parse(process.argv[1]).map(v=>'$O'+'_'+v.n+'.png').join(' '))" "$3"); convert $N +append -quality 90 $O.jpg && echo "ok $O.jpg"
