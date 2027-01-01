# all new pictures (round 5's and round 4's come from their own work/view; same cameras, same lights):  bash pictures.sh [JOB ...]
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1 THREADS=2; F=work/astra_r08_feral_r6.blend; N=work/near.blend; S="../bvenv/bin/python src/g_series.py"
[ -f $N ] || NEAR=1 BLEND=near ../bvenv/bin/python src/g_build.py > work/p_build.log 2>&1
job() { case $1 in
  open1) NEAR=1 $S $N s day 900 9 "0 17 34 43" jawF jawS;;   open2) NEAR=1 $S $N s day 900 9 "0 17 34 43" jawQ jawR;;
  series) NEAR=1 $S $N s day 900 9 "8 26" jawS; NEAR=1 $S $N s parts 900 6 "0 8 17 26 34 43" jawS;;
  torch) NEAR=1 $S $N s night 900 9 "0 17 34 43" jawQ;;
  face) $S $F new day 900 9 34 face head eye; $S $F new night 900 9 34 face head;;
  body) $S $F new day 820 9 34 front q34 side back;;
  film1) NEAR=1 $S $N f day 480 6 "$(seq -s ' ' 0 2 42) 43" jawS;;   film2) NEAR=1 $S $N f day 480 6 "$(seq -s ' ' 0 2 42) 43" jawQ;;
esac; }; export -f job; export F N S
[ $# = 0 ] && set -- open1 open2 series torch face body film1 film2; printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'job {} > work/p_{}.log 2>&1; echo {} done; grep -h rror work/p_{}.log'
