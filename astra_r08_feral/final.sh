# every picture of the sheets, 900 high:  bash final.sh      (the pictures of the in-game model: g_view.py game day|night 900 12 ...)
cd "$(dirname "$0")"; rm -f work/final.done
bash shots.sh day 900 12 front q34 side back face mouth headr chest shoulderL backtop handR handL flank feet
bash shots.sh night 900 14 front q34 side back face mouth profile gameL gameR
[ -f ../astra_r08_r3/work/astra_r08_r3.blend ] && NAME=r3 WHO=$PWD/../astra_r08_r3/work/astra_r08_r3.blend bash shots.sh day 900 12 front
echo done > work/final.done
