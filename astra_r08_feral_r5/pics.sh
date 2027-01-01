# quick pictures and one sheet of them:  bash pics.sh SHEET HEIGHT SAMPLES FILES VIEW...
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1 THREADS=2; O=$1; H=$2; S=$3; F=$4; shift 4; a=(); b=(); i=0; for v in "$@"; do if [ $((i%2)) = 0 ]; then a+=($v); else b+=($v); fi; i=$((i+1)); done
../bvenv/bin/python src/clay.py $O $H $S $F "${a[@]}" > work/v1.log 2>&1 & [ ${#b[@]} -gt 0 ] && ../bvenv/bin/python src/clay.py $O $H $S $F "${b[@]}" > work/v2.log 2>&1 & wait; grep -h "rror" work/v1.log work/v2.log
../bvenv/bin/python - $O $H "$@" <<'P'
import sys
from PIL import Image
o,h,v=sys.argv[1],int(sys.argv[2]),sys.argv[3:]; I=[Image.open(f'work/view/{o}_{x}.png') for x in v]; n=min(len(I),4 if len(I)>6 or len(I)==4 else 3); r=-(-len(I)//n); w=max(i.width for i in I); W=Image.new('RGB',(w*n,h*r))
for k,i in enumerate(I): W.paste(i,(k%n*w,k//n*h))
W.thumbnail((2000,2000)); W.save(f'work/{o}.png')
P
