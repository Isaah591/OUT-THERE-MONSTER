#!/bin/bash
# rebuilds the version with the refined teeth from the corrected baseline, in a work folder:   bash run.sh WORKFOLDER PYTHON
# needs what purple_monster_v5_face/src/face/run.sh needs, and the baseline itself: purple_monster_v5_face/model/work/s_x_face.npz (README there: backup)
set -e; S=$(cd "$(dirname "$0")" && pwd); F=$S/../../purple_monster_v5_face/src/face; P=$2; mkdir -p "$1"; cd "$1"; export PYTHONDONTWRITEBYTECODE=1
$P $F/base.py; $P $F/anat.py; $P $F/face.py; mv newbox.npz base_box.npz      # the baseline's own head block, made again
$P $S/bare.py &  $P $S/numbering.py & wait                                    # the mouth before it had teeth; the baseline's point numbers
$P $S/gumfield.py      # the corrected mouth lining with bare gums
$P $S/teeth.py         # 17 separate teeth, and the gum drawn up round their roots
$P $S/join.py          # set into a copy of the baseline: s_x_teeth.npz
