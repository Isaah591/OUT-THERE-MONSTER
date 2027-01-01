# the pictures of round 2:  bash final2.sh      (work/astra_r08_refined.blend and the game file; two sets side by side)
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1 THREADS=2 NAME=new; W=$PWD/work/astra_r08_refined.blend; R="../bvenv/bin/python src/a_view.py"
($R $W day 1000 24 legs legsS legsB legsF front q34; $R $W night 1000 28 ingame front side) > work/f1.log 2>&1 &
($R $W day 1000 24 side back hand hips; $R $W night 1000 28 q34 back legs; $R game day 1000 20 front q34 side back legs legsS legsB legsF; $R game night 1000 28 ingame legs) > work/f2.log 2>&1 & wait
