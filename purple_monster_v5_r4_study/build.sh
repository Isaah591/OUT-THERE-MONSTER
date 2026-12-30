# builds the closed hides and the new teeth, each on a copy.      bash build.sh WORKFOLDER      results: C_A1, C_A2, C_A3, C_B1 (.npz) in the work folder (not in git: large, and every file can be rebuilt)
# WORKFOLDER must hold: field.npz, keep.npz, O.npz   from  purple_monster_v5_study/build.sh hides
#                       gum.npz, rawmap.npz, base_box.npz, box.npz, head_base.npz   from  purple_monster_v5_teeth_grotesque/src/run.sh
set -e; HERE=$(cd "$(dirname "$0")"; pwd); REPO=$HERE/..; P=${P:-$REPO/bvenv/bin/python}; export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1; cd "$1"; STUDY=$REPO/purple_monster_v5_study
for k in healed veined; do ($P $HERE/hide/src/closed.py $k $k.npz; $P $STUDY/hide/src/sew.py $k.npz H_$k.npz) & done; wait
for k in STRETCHED FORKED SPLINTERED; do ($P $HERE/mouth/src/shapes.py $k; $P $REPO/purple_monster_v5_teeth_grotesque/src/join.py $k) & done; wait
$P $STUDY/mouth/src/check_roots.py STRETCHED FORKED SPLINTERED
$P $STUDY/both.py H_healed.npz s_STRETCHED.npz C_A1.npz; $P $STUDY/both.py H_healed.npz s_FORKED.npz C_A2.npz; $P $STUDY/both.py H_healed.npz s_SPLINTERED.npz C_A3.npz; $P $STUDY/both.py H_veined.npz s_STRETCHED.npz C_B1.npz
$P $HERE/check_parts.py O.npz C_A1.npz C_A2.npz C_A3.npz C_B1.npz
