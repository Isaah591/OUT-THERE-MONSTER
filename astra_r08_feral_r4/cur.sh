# the current C (round 3) with the cameras that round 3 has not used for it, as the reference of this round's sheets:  bash cur.sh
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1 THREADS=1 HEADV=C NAME=cur; B=$PWD/../astra_r08_feral_r3/work/astra_r08_feral_r3.blend; V="../bvenv/bin/python src/g_view.py"; rm -f work/cur.done
( $V $B day 900 9 front back headr neck34 stump armL mouth ) > work/u1.log 2>&1 & ( $V $B day 900 9 neckL neckR nape stumpF stumpS arms; $V $B night 900 9 front q34 head stump ) > work/u2.log 2>&1 & wait; echo done > work/cur.done
