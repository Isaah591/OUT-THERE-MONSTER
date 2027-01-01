# the forms and the surface, head and body side by side:  bash build1.sh
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1 FORMCACHE=${FORMCACHE:-/dev/shm/astra_form}; mkdir -p $FORMCACHE; P="../bvenv/bin/python -u"
[ -f work/info.pkl ] || true; ($P src/f_form.py && $P src/f_skin.py body) > work/b_body.log 2>&1 & ([ "$1" = body ] || $P src/f_head.py && while [ ! -f work/info.pkl ]; do sleep 1; done; [ "$1" = body ] || $P src/f_skin.py head) > work/b_head.log 2>&1 & wait; echo built1 >> work/b_body.log
