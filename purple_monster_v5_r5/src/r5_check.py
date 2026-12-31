"""Purple Monster V5 R5: the checks.    python r5_check.py same | file | scale    -> analysis/check_*.json

same     every value of the exported file against R4's: only the 7 colour and 7 metalness maps may differ, and all 28 maps must be the ones in textures/
file     R4's own 20 checks on the file (structure, size, facing, closed parts, seams, whole teeth, distance to the approved sculpt), run on R5's file
scale    R4's check of all three monsters side by side, with R5's file
"""
import hashlib, json, os, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..')); REPO = os.path.dirname(ROOT); FILE = f'{ROOT}/export/PurpleMonsterV5_R5_Static.fbx'


def same():
    import numpy as np
    src = open(f'{REPO}/purple_monster_v5_r4_colour/src/c_check.py').read().split('ok = bad = 0')[0]; g = dict(__file__=f'{REPO}/purple_monster_v5_r4_colour/src/c_check.py', __name__='c'); exec(compile(src, 'c_check', 'exec'), g); A = g['read'](f'{REPO}/purple_monster_v5_r4/export/PurpleMonsterV5_R4_Static.fbx'); B = g['read'](FILE); R = []
    say = lambda t, c, **k: (R.append(dict(check=t, ok=bool(c), **k)), print('ok  ' if c else 'FAIL', t, k or ''))
    say('7 meshes: points, faces, normals and texture coordinates identical to R4, to the last bit', len(B[0]) == 7 and A[0] == B[0]); far = max(float(np.abs(a - b).max()) for n in A[5] for a, b in zip(A[5][n], B[5][n])); say('tangents, recalculated by every export, equal up to rounding', far < 1e-6, largest_difference=far)
    say('size, place and orientation of all parts identical', A[1] == B[1]); say('material settings identical', A[2] == B[2]); say('maps linked in the same way', A[4] == B[4]); diff = sorted(k for k in A[3] if A[3][k] != B[3].get(k)); say('only the 7 colour and 7 metalness maps differ', set(A[3]) == set(B[3]) and diff == sorted(k for k in A[3] if '_Color' in k or '_Metalness' in k), changed=len(diff))
    say('all 28 maps in the file are the ones in textures/', len(B[3]) == 28 and all(v == hashlib.sha256(open(f'{ROOT}/textures/{k}', 'rb').read()).hexdigest() for k, v in B[3].items())); return R


if __name__ == '__main__':
    k = sys.argv[1]
    if k == 'same': R = same(); json.dump(R, open(f'{ROOT}/analysis/check_same.json', 'w'), indent=1); print(sum(r['ok'] for r in R), 'passed,', sum(not r['ok'] for r in R), 'failed')
    else:          # R4's script, word for word, pointed at R5's file and R5's analysis folder
        p = f'{REPO}/purple_monster_v5_r4/src/r4_check.py'; s = open(p).read(); a = s.count('PurpleMonsterV5_R4_Static.fbx'); s = s.replace('purple_monster_v5_r4/export/PurpleMonsterV5_R4_Static.fbx', 'purple_monster_v5_r5/export/PurpleMonsterV5_R5_Static.fbx').replace("os.path.join(S.ROOT, 'export', 'PurpleMonsterV5_R4_Static.fbx')", repr(FILE)).replace("os.path.join(S.ROOT, 'analysis'", f"os.path.join({ROOT!r}, 'analysis'"); assert a == 2 and 'R4_Static' not in s; sys.path.insert(0, os.path.dirname(p)); exec(compile(s, p, 'exec'), dict(__file__=p, __name__='__main__'))
