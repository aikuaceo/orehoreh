#!/bin/bash
# 찍은 화면을 작게 줄여 글(base64)로 바꿔 로그에 찍는다. 로그만 읽을 수 있는 곳에서도 화면을 꺼내 볼 수 있게 하려는 것이다.
#   shots.sh <shots 폴더>
# -----BEGIN SHOT 이름----- 과 -----END SHOT 이름----- 사이의 줄을 이어 붙여 base64 로 풀면 JPEG 이다. 원래 크기의 PNG 는 artifact 로 올린다.
set -u
DIR="$1"; TMP="${RUNNER_TEMP:-/tmp}/oreh-shot.jpg"
lim() { perl -e 'alarm shift @ARGV; exec @ARGV; exit 127' "$@"; }
ls -1 "$DIR"/*.png > /dev/null 2>&1 || { echo "찍은 화면이 없습니다"; exit 0; }
for f in "$DIR"/*.png; do
  n=$(basename "$f" .png); side=1000; q=60
  case "$n" in 31-*) side=800; q=50 ;; esac                       # 싸우는 동안 여러 장 찍은 것은 더 작게
  size=$(lim 20 sips -g pixelWidth -g pixelHeight "$f" 2> /dev/null | awk '/pixel/ {printf "%s ", $2}')
  if lim 30 sips -Z "$side" -s format jpeg -s formatOptions "$q" "$f" --out "$TMP" > /dev/null 2>&1; then
    echo "-----BEGIN SHOT $n-----"
    base64 -b 1000 -i "$TMP"
    echo "-----END SHOT $n-----"
    echo "shot $n: ${size}px, $(wc -c < "$TMP" | tr -d ' ') bytes as jpeg"
  else
    echo "shot $n: 줄이지 못함 (${size}px)"
  fi
done
