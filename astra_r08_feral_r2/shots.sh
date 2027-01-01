# pictures of the finished model and one sheet of them:  bash shots.sh LIGHT HEIGHT SAMPLES VIEW...   (NAME, WHO)
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1 THREADS=2 NAME=${NAME:-new}; B=${WHO:-$PWD/work/astra_r08_feral_r2.blend}; L=$1; H=$2; S=$3; shift 3; a=(); b=(); i=0; for v in "$@"; do if [ $((i%2)) = 0 ]; then a+=($v); else b+=($v); fi; i=$((i+1)); done
../bvenv/bin/python src/g_view.py $B $L $H $S "${a[@]}" > work/v1.log 2>&1 & [ ${#b[@]} -gt 0 ] && ../bvenv/bin/python src/g_view.py $B $L $H $S "${b[@]}" > work/v2.log 2>&1 & wait; grep -h "rror" work/v1.log work/v2.log
../bvenv/bin/python - $NAME $L $H "$@" <<'P'
import sys
from PIL import Image
o,l,h,v=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4:]; I=[Image.open(f'work/view/{o}_{l}_{x}.png') for x in v]; n=min(len(I),4 if len(I)>6 or len(I)==4 else 3); r=-(-len(I)//n); w=max(i.width for i in I); W=Image.new('RGB',(w*n,h*r))
for k,i in enumerate(I): W.paste(i,(k%n*w,k//n*h))
W.thumbnail((2000,2000)); W.save(f'work/{o}_{l}.png')
P
