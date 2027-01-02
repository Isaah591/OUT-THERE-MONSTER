#!/bin/bash
# ASTRA R08, Roblox model: steps 2 and 3 in one go (after a_solid.py and a_mesh.py body): cut into parts, mouth, doubled points, charts, closing surfaces.   bash a_run.sh PYTHON
set -e; cd "$(dirname "$0")/.."; P=${1:-python}; export PYTHONDONTWRITEBYTECODE=1
$P src/a_mesh.py parts >> work/mesh.log 2>&1; $P src/a_jaw.py repair > work/repair.log 2>&1; $P src/a_jaw.py spread >> work/repair.log 2>&1; echo mesh done >> work/repair.log
printf '%s\n' Torso Neck RightArm LeftArm RightLeg LeftLeg Head Jaw Muscles Eyes | xargs -P 3 -I{} sh -c "$P src/a_uv.py uv {} > work/uv_{}.log 2>&1"
printf '%s\n' Torso Neck RightArm LeftArm RightLeg LeftLeg | xargs -P 3 -I{} sh -c "$P src/a_uv.py caps {} > work/caps_{}.log 2>&1"
echo all done >> work/repair.log
