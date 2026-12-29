#!/bin/bash
# men.sh nk look --fast : runs men.py isolated and gently
exec nice -n 10 timeout ${T:-400} /opt/art/bin/python -I /work/games/tools/g3/crowd/men.py "$@"
