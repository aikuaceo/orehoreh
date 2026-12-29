#!/bin/bash
# 진짜 브라우저 사진 묶음: web.sh <views.json> <이름(폴더)> <이름,이름*…> [칸 수] [칸 폭]   → art/g3env_b/<이름>/*.png 와 <이름>.jpg.  앞에 HEAVY_WAIT=2700 을 붙여 부른다(안에서 test/heavy 에 선다)
G=$(cd "$(dirname "$0")/../../../.." && pwd); D="$G/art/g3env_b/$2"; mkdir -p "$D"; cd "$G"; F=$(node -e 'console.log(JSON.parse(require("fs").readFileSync(process.argv[1]))[0].id)' "$1")
VF="$1" VN="$3" VO="$D" test/heavy node test/shot.mjs g3 --page env.html --query "id=dry_valley&n=${N:-60}&fov=39.5&prep=1&q=${Q:-high}" --size 844x390 --dpr ${DPR:-1} --out "$D/_.png" --do tools/g3/env/b/shots.mjs --time ${TIME:-400} > "$D.log" 2>&1; echo "끝 $?" >> "$D.log"
L=$(node -e 'const v=JSON.parse(require("fs").readFileSync(process.argv[1])),w=process.argv[2].split(",");console.log(v.filter(q=>w.some(n=>n===q.n||(n.endsWith("*")&&q.n.startsWith(n.slice(0,-1))))).map(q=>q.n).join(" "))' "$1" "$3")
nice -n 10 /opt/art/bin/python -I tools/g3/env/b/sheet.py "$D" "$D.jpg" "${4:-3}" "${5:-560}" $L >> "$D.log" 2>&1
