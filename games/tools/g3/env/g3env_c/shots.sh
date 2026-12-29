#!/bin/bash
# 여러 화면 한 번에: shots.sh <폴더 이름> [views.json]   (art/g3env_c/<폴더>/v_<이름>.png)
G=$(cd "$(dirname "$0")/../../../.." && pwd); D=$G/art/g3env_c/$1; mkdir -p "$D"; export VIEWS="$(cat "${2:-$D/views.json}")"; cd "$G"
F=$(python3 -c "import json,os,urllib.parse;v=json.loads(os.environ['VIEWS'])[0];o=v.get('v',{});print('id='+v['id']+''.join('&%s=%s'%(k,urllib.parse.quote(str(x))) for k,x in o.items() if k in('time','weather','season')))")
HEAVY_WAIT=${HEAVY_WAIT:-900} test/heavy node test/shot.mjs g3 --page env.html --query "$F&n=60&back=13.5&up=6&look=4&prep=1" --size 844x390 --dpr ${DPR:-1} --out "$D/v.png" --do tools/g3/env/g3env_c/views.mjs --time ${T:-1500} > "$D/log.txt" 2>&1; echo "끝 $?" >> "$D/log.txt"; tail -5 "$D/log.txt" | cut -c1-400
