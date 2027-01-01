# pictures of the painted model:  bash shots.sh LIGHT HEIGHT SAMPLES VIEW...      (two sets side by side)
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1 THREADS=2 NAME=${NAME:-new}; B=${BLEND:-$PWD/work/astra_r08_r3.blend}; L=$1; H=$2; S=$3; shift 3; a=(); b=(); i=0; for v in "$@"; do if [ $((i%2)) = 0 ]; then a+=($v); else b+=($v); fi; i=$((i+1)); done
../bvenv/bin/python src/a_view.py $B $L $H $S "${a[@]}" > work/s1.log 2>&1 & [ ${#b[@]} -gt 0 ] && ../bvenv/bin/python src/a_view.py $B $L $H $S "${b[@]}" > work/s2.log 2>&1 & wait; grep -h "rror" work/s1.log work/s2.log
