# body and the three heads at a given fineness:  bash form.sh BODYSTEP HEADSTEP
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1; P="../bvenv/bin/python -u"; ( $P src/g_form.py $1 && $P src/g_rods.py && $P src/g_claws.py && $P src/g_skin.py body && $P src/g_rods.py trim ) > work/b.log 2>&1 &
for n in A B C; do ( $P src/g_head.py $n $2 && $P src/g_teeth.py $n && $P src/g_rods.py head $n && $P src/g_skin.py head_$n ) > work/hd_$n.log 2>&1 & done; wait; grep -h "rror" work/b.log work/hd_?.log; grep -h "size" work/hd_?.log; tail -n 1 work/b.log
