# every new picture of the sheets, 900 high (the current C comes from cur.sh and ../astra_r08_feral_r3, the game's model from ../astra_r08_feral_r2; same cameras and lights):  bash final.sh
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1 THREADS=2 HEADV=C NAME=new; rm -f work/final.done; B=$PWD/work/astra_r08_feral_r4.blend; V="../bvenv/bin/python src/g_view.py"
( $V $B day 900 9 stump front face mouth side neckL neckR stumpF arms; $V $B night 900 9 face front ) > work/f1.log 2>&1 & ( $V $B day 900 9 q34 head profile headr back neck34 nape stumpS armL; $V $B night 900 9 q34 stump head ) > work/f2.log 2>&1 &
wait; grep -h "rror" work/f?.log; echo done > work/final.done
