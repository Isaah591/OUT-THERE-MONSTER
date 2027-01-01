# relief, materials, one Blender file:  bash skin.sh
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1; P="../bvenv/bin/python -u"; $P src/g_skin.py body > work/s1.log 2>&1 & $P src/g_skin.py head > work/s2.log 2>&1 & wait; $P src/g_rods.py trim; $P src/g_build.py > work/s3.log 2>&1; grep -h "rror" work/s?.log; tail -qn 1 work/s1.log work/s3.log
