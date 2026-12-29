#!/bin/bash
# living faces of the story pictures: ./lips.sh dalgu seoyun … | ./lips.sh --index
exec nice -n 10 timeout ${T:-1500} /opt/art/bin/python -I /work/games/tools/g3/chars_more/lips.py "$@"
