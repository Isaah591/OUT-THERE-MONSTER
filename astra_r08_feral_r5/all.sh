# everything at full fineness, one Blender file:  bash all.sh [BODYSTEP HEADSTEP]
cd "$(dirname "$0")"; mkdir -p work/view analysis renders; rm -f work/done; bash body.sh ${1:-.0064} & bash heads.sh ${2:-.0039} & wait; PYTHONDONTWRITEBYTECODE=1 ../bvenv/bin/python src/g_build.py C,B > work/s3.log 2>&1; grep -h "rror" work/s3.log; tail -n 1 work/s3.log; echo built > work/done
