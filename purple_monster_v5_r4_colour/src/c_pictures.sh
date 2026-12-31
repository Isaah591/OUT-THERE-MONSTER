#!/bin/bash
# all pictures for the sheets, four at a time.    bash c_pictures.sh [new]    -> work/look/      new: only those that are missing or older than their maps
cd "$(dirname "$0")/.."; export PYTHONDONTWRITEBYTECODE=1 THREADS=1; N=$1
{ for a in r4 gs astra C D E B; do echo "$a torch wide 760 20"; done
  for a in r4 D C E gs astra; do echo "$a dim wide 760 20"; done
  for a in r4 B C D E; do for l in torch dim moon; do echo "$a $l body 760 20"; done; done
  for a in r4 C D E; do for l in torch dim; do echo "$a $l face 640 20"; done; echo "$a torch hand 640 20"; echo "$a torch back 760 20"; done
  for a in r4 C D E; do echo "$a dim body 760 20 0"; done; } | while read a l v h s sky; do p=work/look/${a}_${l}_$v${sky:+_sky$sky}.npy; if [ -z "$N" ] || [ ! -e $p ] || { [ -e maps/$a ] && [ $p -ot maps/$a/PurpleMonsterV5_Torso_Color.png ]; } ; then echo "$a $l $v $h $s${sky:+ $sky}"; fi; done | xargs -P 4 -L1 ../bvenv/bin/python src/c_look.py > work/pictures.log 2>&1
grep -c LOOK work/pictures.log; grep "Error\|error" work/pictures.log; echo ALL PICTURES DONE
