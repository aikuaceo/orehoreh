#!/bin/bash
# 여러 모습을 브라우저 없이 그려 한 장에 모은다: [SS=2] [COLS=2] [W=700] run.sh <views.json> <이름(폴더)> [모습 이름…]  → art/g3env_b/<이름>/<모습>.png, art/g3env_b/<이름>.jpg
# 길게 걸리는 묶음은 test/calc 를 앞에 붙인다.
G=$(cd "$(dirname "$0")/../../../.." && pwd); T="$G/tools/g3/env/b"; V="$1"; D="$G/art/g3env_b/$2"; N="$2"; shift 2; mkdir -p "$D"; export LIBGL_ALWAYS_SOFTWARE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=${LP:-2}
L=$(node -e 'const v=JSON.parse(require("fs").readFileSync(process.argv[1])),w=process.argv.slice(2);const m=new Map();for(const q of v){if(w.length&&!w.some(n=>n===q.n||(n.endsWith("*")&&q.n.startsWith(n.slice(0,-1)))))continue;const k=JSON.stringify([q.id,q.v||{}]);if(!m.has(k))m.set(k,[]);m.get(k).push(q.n)}for(const l of m.values())console.log(l.join(" "))' "$V" "$@")
A=(); while read -r l; do [ -z "$l" ] && continue; nice -n 10 node --max-old-space-size=700 "$T/look.mjs" "$V" "$D" $l || continue; SHEET= nice -n 10 /opt/art/bin/python -I "$T/look.py" "$D" $l; for n in $l; do rm -f "$D/$n.raw"; A+=("$n"); done; done <<< "$L"
nice -n 10 /opt/art/bin/python -I "$T/sheet.py" "$D" "$G/art/g3env_b/$N.jpg" "${COLS:-2}" "${W:-700}" "${A[@]}"
