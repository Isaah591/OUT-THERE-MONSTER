# every step after the forms:  bash all.sh        (embreex: installed in bvenv, or EMBREE=folder that holds it)
set -eo pipefail; cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=${EMBREE:-}; P=../bvenv/bin/python
rm -f work/astra_r08_refined.blend; $P src/r_plates.py body 2>&1 | tail -1 & $P src/r_plates.py head 2>&1 | tail -1 & wait; $P src/r_parts.py 2>&1 | cut -c1-300 | tail -8; $P src/r_paint.py 2>&1 | cut -c1-300 | tail -2; $P src/r_build.py 2>&1 | grep "built\|rror"
