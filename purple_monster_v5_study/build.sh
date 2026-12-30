# builds both studies from the corrected baseline.      bash build.sh hides|mouths      results in work/ (not in git: large, and every file can be rebuilt)
# needs the baseline sculpt purple_monster_v5_face/model/work/s_x_face.npz and the reference data purple_monster_v5/model/work/refine_base.npz, refine_soft.npz (only read)
set -e; HERE=$(cd "$(dirname "$0")"; pwd); REPO=$HERE/..; P=${P:-$REPO/bvenv/bin/python}; export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1; mkdir -p $HERE/work; cd $HERE/work; S=$HERE/hide/src; M=$HERE/mouth/src
if [ "$1" = hides ]; then
  ln -sf $REPO/purple_monster_v5_face/model/work/s_x_face.npz O.npz
  $P $S/under.py .010; $P $S/strokes.py; $P $S/form.py .026 1.0; $P $S/field.py; $P $S/keep.py          # clean body, anatomy, form, directions, outline kept
  for k in taut old scarred; do ($P $S/hide.py $k $k.npz; $P $S/sew.py $k.npz H_$k.npz) & done; wait
else
  # first run purple_monster_v5_teeth_grotesque/src/run.sh WORKFOLDER and link or copy its gum.npz, rawmap.npz, base_box.npz, box.npz and head_base.npz here
  for k in HUMAN QUILLS RIDGE THROAT; do ($P $M/forms.py $k; $P $REPO/purple_monster_v5_teeth_grotesque/src/join.py $k) & done; wait          # s_NAME.npz
  $P $M/check_roots.py HUMAN QUILLS RIDGE THROAT
fi
