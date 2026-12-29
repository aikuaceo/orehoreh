#!/bin/bash
# 초안을 얹은 게임 사본(코드만 베끼고 큰 자료는 원본을 가리킨다): snap.sh <이름> <초안 폴더>  →  art/g2env_c/snap/<이름>
# 진짜 임무 화면을 게시 전에 보려고 쓴다: node <사본>/test/shot.mjs g2 --page mission.html …
G=/work/games; S="$G/art/g2env_c/snap/$1"; mkdir -p "$S/g2" "$S/shared" "$S/test"
rm -rf "$S/g2/js" "$S/g2/css"; cp -r "$G/g2/js" "$S/g2/js"; cp -r "$G/g2/css" "$S/g2/css"; cp "$G"/g2/*.html "$S/g2/"; ln -sfn "$G/g2/assets" "$S/g2/assets"
for f in "$G"/shared/*; do n="$(basename "$f")"; if [ -d "$f" ]; then ln -sfn "$f" "$S/shared/$n"; else cp -f "$f" "$S/shared/$n"; fi; done
cp -f "$G"/test/*.mjs "$S/test/"; [ -n "$2" ] && cp -r "$2/g2/js/." "$S/g2/js/"; echo "$S"
