# builds the four sets of teeth, each on a copy of the same body.      bash build.sh WORKFOLDER      results: C_CAT, C_CRUSHER, C_GAUNT, C_VETERAN and C_HUMAN (.npz; the current teeth) in the work folder (not in git: large, and every file can be rebuilt)
# WORKFOLDER must hold: H_healed.npz                                                       from  purple_monster_v5_r4_study/build.sh
#                       s_HUMAN.npz                                                        from  purple_monster_v5_study/build.sh
#                       O.npz (= purple_monster_v5_face/model/work/s_x_face.npz), gum.npz, rawmap.npz, base_box.npz, box.npz, head_base.npz   from  purple_monster_v5_teeth_grotesque/src/run.sh
# TOOTH_H=.0008 builds a coarser set for a quick look
set -e; HERE=$(cd "$(dirname "$0")"; pwd); REPO=$HERE/..; P=${P:-$REPO/bvenv/bin/python}; export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1; cd "$1"; STUDY=$REPO/purple_monster_v5_study
for k in CAT CRUSHER GAUNT VETERAN; do ($P $HERE/src/fangs.py $k; $P $REPO/purple_monster_v5_teeth_grotesque/src/join.py $k) & done; wait
$P $STUDY/mouth/src/check_roots.py CAT CRUSHER GAUNT VETERAN
for k in HUMAN CAT CRUSHER GAUNT VETERAN; do $P $STUDY/both.py H_healed.npz s_$k.npz C_$k.npz; done
$P $REPO/purple_monster_v5_r4_study/check_parts.py O.npz C_CAT.npz C_CRUSHER.npz C_GAUNT.npz C_VETERAN.npz
# the list for ../purple_monster_v5_r4_study/pictures.sh, then:  W=PICTURES bash ../purple_monster_v5_r4_study/pictures.sh pics.txt;  python sheets.py PICTURES
i=0; : > pics.txt; for k in HUMAN CAT CRUSHER GAUNT VETERAN; do F=$PWD/C_$k.npz; printf '%s\n' "$F torch close,closeq n${i}_torch 800 32" "$F torch closeql,face n${i}_torch 800 32" "$F torch bust n${i}_torch 800 32" "$F torch front n${i}_torch 900 26" "$F day close,closeq n${i}_day 800 24" "$F day closeql n${i}_day 800 24" >> pics.txt; i=$((i+1)); done
