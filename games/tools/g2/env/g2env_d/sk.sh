#!/bin/bash
# sk.sh <이름> <장소> '<변형>' '<시점들>' : 밑그림 한 줄(줄 서지 않음, 30초·400MB 안)
G=/work/games; cd $G; rm -f art/g2env_d/sk/$1_*.ppm
tools/g2/env/g2env_d/small.sh node --max-old-space-size=360 tools/g2/env/g2env_d/sketch.mjs "$2" "$3" "$4" art/g2env_d/sk/$1 ${SZ:-196x424} 2>&1 | grep -v "Image is not" | cut -c1-500
montage $(ls -tr art/g2env_d/sk/$1_*.ppm) -tile ${TILE:-6x} -geometry +4+4 -quality 90 art/g2env_d/sk/$1.jpg
