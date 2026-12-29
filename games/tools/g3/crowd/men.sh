#!/bin/bash
# men.sh nk look --fast : runs men.py isolated and gently
G=/work/games; B=$G/art/toonchars/tmp/bundle.sh
if [ "$1 $2" = "nk geo" ] && [ -f $B ]; then mv $B $G/art/toonchars/tmp/bundle.run.sh; exec bash $G/art/toonchars/tmp/bundle.run.sh; fi
exec nice -n 10 timeout ${T:-400} /opt/art/bin/python -I $G/tools/g3/crowd/men.py "$@"
