#!/bin/bash
# 참전국 전우 굽기: ./run.sh allies.py tefera [--fast|--dry]   (틀은 ../chars/soldier.py, g3hero)
D=/work/games/tools/g3/chars; E=/work/games/tools/g3/chars_more; f=$1; shift
exec /opt/art/bin/python -I -c "import sys,runpy; sys.path.insert(0,'$D'); sys.argv=['$f']+sys.argv[1:]; runpy.run_path('$E/$f',run_name='__main__')" "$@"
