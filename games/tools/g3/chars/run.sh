#!/bin/bash
# run a script of this folder isolated: ./run.sh hero_paint.py --fast
D=/work/games/tools/g3/chars; f=$1; shift
exec nice -n 10 /opt/art/bin/python -I -c "import sys,runpy; sys.path.insert(0,'$D'); sys.argv=['$f']+sys.argv[1:]; runpy.run_path('$D/$f',run_name='__main__')" "$@"
