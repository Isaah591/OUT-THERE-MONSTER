#!/bin/bash
# all pictures of the finished file that the sheets use.   bash a_pictures.sh PYTHON
cd "$(dirname "$0")/.."; P=${1:-python}; export PYTHONDONTWRITEBYTECODE=1 THREADS=${THREADS:-3}
JAW=34 $P src/a_view.py game day 900 32 head stump
JAW=34 $P src/a_view.py game day 760 28 eye
JAW=34 $P src/a_view.py game night 760 32 head
JAW=34 $P src/a_view.py game day 900 32 front q34 side back
JAW="0 17 34 43" $P src/a_view.py game day 560 24 jawS jawQ
echo pictures done
