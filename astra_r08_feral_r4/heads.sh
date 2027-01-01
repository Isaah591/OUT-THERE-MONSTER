# the head:  bash heads.sh [STEP]
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1; P="../bvenv/bin/python -u"; ( $P src/g_head.py C ${1:-.0039} && $P src/g_teeth.py C && $P src/g_rods.py head C && $P src/g_skin.py head_C ) > work/hd.log 2>&1; grep -h "rror" work/hd.log; grep -h "size\|^teeth" work/hd.log
