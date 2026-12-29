#!/bin/bash
# 브라우저 한 번에 여러 장소를 찍는다: run.sh <이름> <JOBS.json> [폭x높이] [dpr] → art/g2env_c/b/<이름>/<tag>_<n>.jpg , 기록 art/g2env_c/b/<이름>.log
G=/work/games; N=$1; O=$G/art/g2env_c/b/$N; mkdir -p $O; : > $G/art/g2env_c/b/$N.log
if grep -q '^{"real"' $2; then # 진짜 임무 사진(목록에 real@사본@전투[@q~low]:초[/yaw/pitch],초 로 적는다)
  read -r A B QQ <<< "$(node -e 'const j=JSON.parse(require("fs").readFileSync(process.argv[1]));console.log(...j.real)' $2)"; Q=$QQ $G/tools/g2/env/g2env_c/real.sh $A $B "$(node -e 'const j=JSON.parse(require("fs").readFileSync(process.argv[1]));console.log(JSON.stringify(j.t))' $2)" > $G/art/g2env_c/b/$N.end.log; mv $G/art/g2env_c/real/$A/${B}_*.jpg $O/ 2>/dev/null; exit; fi
case $N in low*) Q=q=low;; mid*) Q=q=mid;; esac # 이름이 low·mid 로 시작하면 그 품질로 찍는다
export JOBS_FILE=$2 OUT_DIR=$O HEAVY_WAIT=${HW:-2700} LIMIT_S=${LIMIT_S:-42}
$G/test/heavy node $G/test/shot.mjs g2 --page env.html --query 'id=_show&pack=nest&still=1&ui=0'${Q:+"&$Q"} --size ${3:-390x844} --dpr ${4:-1} --out $O/zz.png --time ${T:-75} --do $G/tools/g2/env/g2env_c/shots.mjs 2>&1 | cut -c1-1200 > $G/art/g2env_c/b/$N.end.log
rm -f $O/zz.png; date -u >> $G/art/g2env_c/b/$N.log
