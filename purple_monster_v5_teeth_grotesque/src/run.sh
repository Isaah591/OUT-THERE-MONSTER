#!/bin/bash
# rebuilds the four variations from the corrected baseline, in a work folder:   bash run.sh WORKFOLDER PYTHON
# needs what purple_monster_v5_face/src/face/run.sh needs, and the baseline itself: purple_monster_v5_face/model/work/s_x_face.npz (README there: backup)
set -e; S=$(cd "$(dirname "$0")" && pwd); F=$S/../../purple_monster_v5_face/src/face; T=$S/../../purple_monster_v5_teeth/src; P=$2; mkdir -p "$1"; cd "$1"; export PYTHONDONTWRITEBYTECODE=1
$P $F/base.py; $P $F/anat.py; $P $F/face.py; mv newbox.npz base_box.npz      # the baseline's own head block, made again
$P $T/bare.py &  $P $T/numbering.py & wait                                    # the mouth before it had teeth; the baseline's point numbers
$P $T/gumfield.py                                                             # the corrected mouth lining with bare gums
for n in A B C D; do (export OPENBLAS_NUM_THREADS=1; $P $S/grow.py $n && $P $S/join.py $n) & done; wait          # the teeth, set into a copy of the baseline: s_X.npz
