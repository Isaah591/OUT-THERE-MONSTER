# everything that had to stay, and the jaw at every whole degree from shut to wide open:  EMBREE=folder_with_embreex bash check.sh
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$EMBREE"; P=../bvenv/bin/python; F=work/astra_r08_feral_r6.blend; rm -f work/skin_head_C.npz; $P src/g_check.py eye > work/c_eye.log 2>&1
for k in size teeth rods seen whole body; do echo $k; done | xargs -P 3 -I{} sh -c "$P src/g_check.py {} > work/c_{}.log 2>&1"
if [ -z "$NOJAW" ]; then for k in 0 1 2; do $P src/g_jaw.py $F work/sw_$k.json $(seq $k 3 43) > work/sw_$k.log 2>&1 & done; wait; $P src/g_jaw.py $F analysis/counter_check.json -12 60 > work/ctl.log 2>&1; fi; $P src/g_check.py jaw > work/c_jaw.log 2>&1
for k in eye size teeth rods seen whole body jaw; do echo "== $k"; head -n ${1:-60} work/c_$k.log; done
