# parts, colour, Blender file (after build1.sh):  bash build2.sh        (embreex: EMBREE=folder that holds it, if it is not in bvenv)
set -o pipefail; cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=${EMBREE:-}; P=../bvenv/bin/python
($P src/f_parts.py 2>&1 | cut -c1-240 | tail -6; $P src/f_paint.py 2>&1 | cut -c1-300 | tail -3; $P src/f_build.py 2>&1 | grep "built\|rror") > work/b2.log 2>&1; echo built2 >> work/b2.log
