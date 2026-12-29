#!/bin/bash
# 장소들을 그림 없이 끝까지 돌려 본다(자바스크립트 오류 찾기): dry.sh 'jukmi dabu …'
G=/work/games; T=$G/tools/g2/env/g2env_b
python3 -I $G/art/g2env_b/jobs.py "$1" hip | python3 -I -c "
import json,sys
for j in json.load(sys.stdin): print(j['tag'],j['id'],json.dumps(j['v']),sep='\t')" | while IFS=$'\t' read -r t id v; do echo "== $t"; timeout ${DRY_T:-170} nice -n 3 node --max-old-space-size=700 --import $T/hook.mjs $T/dry.mjs $id "$v" 2>&1 | grep -v "^\[.*s\] 땅$" | cut -c1-900 | tail -${2:-6}; done
