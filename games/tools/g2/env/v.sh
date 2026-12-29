#!/bin/bash
# v.sh <query> <out.jpg> <VIEWS json> [size] [height] : 여러 장을 찍어 한 줄로 붙인다. 자리가 날 때까지 오래 기다린다(뒤에서 돌린다)
G=/work/games; B=$(basename "$2" .jpg); D=$G/art/g2env/v/$B; mkdir -p $D; rm -f $D/*.png; export VIEWS="$3"; export HEAVY_WAIT=${HEAVY_WAIT:-1500}
$G/test/heavy node $G/test/shot.mjs g2 --page env.html --query "$1&still=1&ui=0" --size ${4:-390x844} --out $D/z.png --time 170 --do $G/tools/g2/env/views.mjs --verbose 2>&1 | grep -v "^saved" | cut -c1-1500
rm -f $D/z.png; N=$(node -e "console.log(JSON.parse(process.env.VIEWS).map(v=>'$D/z_'+v.n+'.png').join(' '))"); convert $N -resize x${5:-844} +append -quality 90 $2 && echo "ok $2"
