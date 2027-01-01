# every picture of the sheets, 900 high:  bash final.sh
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1 THREADS=2 NAME=new; rm -f work/final.done; B=$PWD/work/astra_r08_feral_r2.blend; V="../bvenv/bin/python src/g_view.py"
(  $V $B day 900 12 front q34 face head profile mouth headr;  $V $B night 900 12 front q34 face head profile ) > work/f1.log 2>&1 &
(  $V $B day 900 12 side back chest shoulderL backtop handR handL flank feet;  $V $B night 900 12 side back gameL gameR ) > work/f2.log 2>&1 &
wait; export IRIS=1          # the monster in the game, with the eyes he has in the picture from the game
$V game day 900 12 front q34 face head profile mouth > work/f3.log 2>&1 &
$V game night 900 12 front q34 face head profile gameL gameR > work/f4.log 2>&1 &
wait; grep -h "rror" work/f?.log; echo done > work/final.done
