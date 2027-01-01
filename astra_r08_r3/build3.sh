# only the surface, parts and colour again, the forms stay:  bash build3.sh
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1; for n in body head; do ../bvenv/bin/python -u src/f_skin.py $n > work/s_$n.log 2>&1 & done; wait; bash build2.sh
