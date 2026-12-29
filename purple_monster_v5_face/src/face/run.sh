#!/bin/bash
# rebuilds the corrected sculpt from the approved one, in a work folder:   bash run.sh WORKFOLDER PYTHON
# needs purple_monster_v5/model/work (approved sculpt s_x_arms.npz, its marks q_dread.npz and the sculpt's volume q_dread_field.npy) and: pip install embreex scikit-image
set -e; S=$(cd "$(dirname "$0")" && pwd); P=$2; mkdir -p "$1"; cd "$1"
$P $S/base.py         # the block of the volume that holds the head, and the head's pose
$P $S/anat.py         # the form of skull and muzzle under the hide
$P $S/face.py         # new insides: three closed sockets; palate, gums, tongue, cheek walls, throat; pinholes closed
$P $S/whole.py        # joined with the untouched rest: every old point keeps its number and place
$P $S/pose5.py .005,.016,.009 s      # approved pose; flaps of hide whose two sides had crossed are untangled
$P $S/paint.py posed_s.npz s_x_face.npz      # colour for the new insides only
