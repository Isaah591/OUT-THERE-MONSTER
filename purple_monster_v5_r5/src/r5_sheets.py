"""Purple Monster V5 R5: before and after.    python r5_sheets.py  -> renders/

The pictures are drawn by ../purple_monster_v5_r4_colour/src/c_look.py (R4's meshes with the maps of test C: r5_check.py same proves that this is R5's file, value for value). Nothing is brightened.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'purple_monster_v5_r4_colour', 'src'))
import c_sheets as C
C.O = os.path.join(HERE, '..', 'renders'); T = 'PURPLE MONSTER V5 R5: '; NOTE = 'Same model, same camera, same night light, nothing brightened. My own night scene, not Roblox.'
row = lambda a, L: [(dict(name=f'{a}_{l}_{v}'), t, u) for l, v, t, u in L]
if __name__ == '__main__':
    B, A = 'BEFORE: R4', 'AFTER: R5, THE FINAL COLOUR (your choice, test C)'; torch = [('torch', 'body', 'front', ''), ('torch', 'q34', 'three-quarter', ''), ('torch', 'back', 'back', ''), ('torch', 'face', 'face', ''), ('torch', 'hand', 'its right hand', '')]; less = [('dim', 'body', 'weak or distant torch', 'a quarter of the light'), ('dim', 'face', 'the same light, face', ''), ('moon', 'body', 'moonlight only', 'no torch')]
    C.sheet('r5_1_torch', T + 'BY TORCHLIGHT', [NOTE], [(B, C.WARN, 620, row('r4', torch)), (A, C.GOOD, 620, row('C', torch))]); C.sheet('r5_2_darker', T + 'WITH LESS LIGHT', [NOTE], [(B, C.WARN, 620, row('r4', less)), (A, C.GOOD, 620, row('C', less))])
