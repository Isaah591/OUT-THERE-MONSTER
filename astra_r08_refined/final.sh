# final pictures of one of the three:  bash final.sh game|high|new      (the game file is only needed by torch)
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1 THREADS=2 NAME=new; W=$1; [ $1 = new ] && W=$PWD/work/astra_r08_refined.blend
[ $1 = game ] || ../bvenv/bin/python src/a_view.py $W day 1000 28 front q34 side back face mouth backtop shoulderR shoulderL hand hips > /dev/null 2>&1; ../bvenv/bin/python src/a_view.py $W night 1000 32 front q34 side back $([ $1 = game ] || echo head) > /dev/null 2>&1
