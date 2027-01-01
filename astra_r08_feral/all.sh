# everything at full fineness:  bash all.sh [BODYSTEP HEADSTEP]
cd "$(dirname "$0")"; rm -f work/done; bash form.sh ${1:-.0066} ${2:-.0036}; bash skin.sh; echo built > work/done
