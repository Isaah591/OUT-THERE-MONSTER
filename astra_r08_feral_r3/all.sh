# everything at full fineness, one Blender file with the body and all three heads in it:  bash all.sh [BODYSTEP HEADSTEP]
cd "$(dirname "$0")"; rm -f work/done; mkdir -p work/view analysis; bash form.sh ${1:-.0064} ${2:-.0039}; PYTHONDONTWRITEBYTECODE=1 ../bvenv/bin/python src/g_build.py A,B,C > work/s3.log 2>&1; grep -h "rror" work/s3.log; tail -n 1 work/s3.log; echo built > work/done
