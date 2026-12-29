#!/bin/bash
# 초안을 살아 있는 장소로 옮긴다: golive.sh kit | rain | spring | ridge | quiet | hungnam | frozen | village
# 그 사이 남이 살아 있는 파일을 고쳤으면 세 갈래로 합친다(git merge-file). 겹치면 멈춘다. 문법 검사에 걸리면 되돌린다.
cd /work/games; T=$(date +%H%M%S); W=art/g2env_c; B=$W/bak; declare -A N=([rain]=rain_front [spring]=spring_hills [ridge]=mountain_ridge [quiet]=quiet_front [hungnam]=hungnam_port [frozen]=frozen_han [village]=snow_village)
for a in "$@"; do
  if [ $a = kit ]; then n=kit_g2env_c; L=g2/js/world/kit/$n.js; else n=${N[$a]}; L=g2/js/world/places/$n.js; fi; D=$W/draft/$L; O=$W/base/$n.js
  [ -f $D ] || { echo "$a: 초안 없음"; continue; }; cmp -s $D $L && { echo "$a: 같음"; continue; }
  if cmp -s $O $L; then cp $D $B/new.$a.js; else echo "$a: 살아 있는 파일이 바뀌어 합칩니다"; git merge-file -p $D $O $L > $B/new.$a.js || { echo "$a: 겹침 → $B/new.$a.js"; continue; }; fi
  node --experimental-vm-modules --no-warnings tools/g2/env/g2env_c/syn.mjs $B/new.$a.js || { echo "$a: 문법"; continue; }
  cp -p $L $B/$a.$T.js; cp $B/new.$a.js $B/put.$a.js; mv $B/put.$a.js $L
  if node --experimental-vm-modules --no-warnings tools/check_syntax.mjs g2 > $B/syntax.log 2>&1; then echo "$a → $L ($(tail -n 1 $B/syntax.log))"; cp $L $O; cp $L $D; else tail -n 4 $B/syntax.log; cp -p $B/$a.$T.js $B/put.$a.js; mv $B/put.$a.js $L; echo "$a: 되돌림"; fi
done
