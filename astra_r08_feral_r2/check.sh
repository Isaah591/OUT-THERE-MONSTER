# all measurements side by side:  bash check.sh
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$EMBREE"; for k in size teeth rods seen whole; do ../bvenv/bin/python src/g_check.py $k > work/c_$k.log 2>&1 & done; ../bvenv/bin/python src/g_thick.py > work/c_thick.log 2>&1 & wait; for k in size thick teeth rods seen whole; do echo "== $k"; tail -n ${1:-60} work/c_$k.log; done
