# every picture of the sheets (900 high):  bash final.sh            (the pictures of the earlier versions, cur_* and game_*, come from ../astra_r08_refined/work/view)
cd "$(dirname "$0")"; OLD=$PWD/../astra_r08_refined/work/astra_r08_refined.blend
bash shots.sh day 900 14 front q34 side back face mouth profile backtop shoulderR shoulderL hips legs legsS legsB toes arm hand handL
bash shots.sh night 900 18 front q34 side back ingame head
[ -z "$SKIPOLD" ] && [ -f $OLD ] && NAME=cur BLEND=$OLD bash shots.sh day 900 14 profile shoulderL arm handL
echo finished > work/final.log
