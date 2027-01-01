# everything at full fineness:  bash all.sh [BODYSTEP HEADSTEP]
cd "$(dirname "$0")"; rm -f work/done; mkdir -p work/view analysis; export PYTHONDONTWRITEBYTECODE=1
../bvenv/bin/python src/g_orig.py > work/orig.log 2>&1          # the head of the monster in the game, taken apart
bash form.sh ${1:-.0064} ${2:-.0036}; bash skin.sh; echo built > work/done
