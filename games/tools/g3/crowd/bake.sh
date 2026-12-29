#!/bin/bash
# motions of the crowd, in the queue for long calculations and at low priority: ./bake.sh bake|slip
G=/work/games
CROWD_OUT=${CROWD_OUT:-$G/art/toonchars/stage} CALC_WAIT=2700 exec $G/test/calc nice -n 10 timeout ${T:-900} /opt/art/bin/python -I $G/tools/g3/crowd/motion.py "$@"
