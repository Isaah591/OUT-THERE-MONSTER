# builds the four layered mouths, each on a copy of the same body.      bash build.sh WORKFOLDER      results: C_SECOND, C_SHARK, C_WITHIN, C_CROWDED (.npz) in the work folder (not in git: large, and every file can be rebuilt)
# WORKFOLDER must hold what ../purple_monster_v5_predator_teeth/build.sh needs, and its results s_GAUNT.npz and C_GAUNT.npz (the outer row on its own)
# OUTER=CAT, CRUSHER or VETERAN puts another set in front.     TOOTH_H=.0008 builds a coarser mouth for a quick look
set -e; HERE=$(cd "$(dirname "$0")"; pwd); REPO=$HERE/..; P=${P:-$REPO/bvenv/bin/python}; export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1; cd "$1"; SETS="SECOND SHARK WITHIN CROWDED"
for k in $SETS; do ($P $HERE/src/layers.py $k; $P $REPO/purple_monster_v5_teeth_grotesque/src/join.py $k) & done; wait
$P $HERE/src/hold.py s_${OUTER:-GAUNT}.npz s_SECOND.npz s_SHARK.npz s_WITHIN.npz s_CROWDED.npz
$P $REPO/purple_monster_v5_study/mouth/src/check_roots.py $SETS
for k in $SETS; do $P $REPO/purple_monster_v5_study/both.py H_healed.npz s_$k.npz C_$k.npz; done
$P $REPO/purple_monster_v5_r4_study/check_parts.py O.npz C_SECOND.npz C_SHARK.npz C_WITHIN.npz C_CROWDED.npz
# the list for ../purple_monster_v5_r4_study/pictures.sh, then:  W=PICTURES bash ../purple_monster_v5_r4_study/pictures.sh pics.txt;  python sheets.py PICTURES
: > pics.txt; for q in n3:GAUNT m1:SECOND m2:SHARK m3:WITHIN m4:CROWDED; do i=${q%:*}; F=$PWD/C_${q#*:}.npz; printf '%s\n' "$F torch close,closeq ${i}_torch 800 32" "$F torch closeql,face ${i}_torch 800 32" "$F torch bust ${i}_torch 800 32" "$F torch front ${i}_torch 900 26" "$F day close,closeq ${i}_day 800 24" "$F day closeql ${i}_day 800 24" >> pics.txt; done
