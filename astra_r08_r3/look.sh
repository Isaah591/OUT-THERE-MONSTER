# clay previews: bash look.sh NAME HEIGHT SAMPLES FILES VIEWS...   (two sets side by side)
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1 THREADS=2; N=$1; H=$2; S=$3; F=$4; shift 4; a=(); b=(); i=0; for v in "$@"; do if [ $((i%2)) = 0 ]; then a+=($v); else b+=($v); fi; i=$((i+1)); done
timeout 112 ../bvenv/bin/python src/clay.py $N $H $S $F "${a[@]}" > work/l1.log 2>&1 & [ ${#b[@]} -gt 0 ] && timeout 112 ../bvenv/bin/python src/clay.py $N $H $S $F "${b[@]}" > work/l2.log 2>&1 & wait; grep -h "rror" work/l1.log work/l2.log
