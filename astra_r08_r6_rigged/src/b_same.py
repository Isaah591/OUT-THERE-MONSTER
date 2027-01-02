"""ASTRA R08, rigged for Roblox: the rigged file against the static file of the approved model: shape, texture coordinates, materials and all 40 maps.    python b_same.py -> analysis/check_same.json"""
import json, os, sys
import numpy as np
from collections import Counter
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); c_ = f'{REPO}/purple_monster_v5_r4_colour/src/c_check.py'; g = dict(__file__=c_, __name__='c'); exec(compile(open(c_).read().split('ok = bad = 0')[0], 'c_check', 'exec'), g)          # the file reader of the Purple Monster's colour tests
A, B = g['read'](f'{REPO}/astra_r08_r6_game/export/AstraR08_R6_Static.fbx'), g['read'](f'{ROOT}/export/AstraR08_R6_Rigged.fbx'); R = []


def say(t, c, **k): R.append(dict(check=t, ok=bool(c), **k)); print('ok  ' if c else 'FAIL', t, k or '')


say('ten meshes: points, faces, normals and texture coordinates identical to the approved Roblox model, to the last bit', len(B[0]) == 10 and A[0] == B[0]); far = max(float(np.abs(a - b).max()) for n in A[5] for a, b in zip(A[5][n], B[5][n])); say('tangents equal up to rounding', far < 1e-6, largest_difference=far); say('material settings identical', A[2] == B[2]); say('all 40 maps identical', len(B[3]) == 40 and A[3] == B[3])
new = set(B[1]) - set(A[1]); say('size, place and orientation of all ten parts identical', all(B[1].get(k) == v for k, v in A[1].items()), differing=[k for k, v in A[1].items() if B[1].get(k) != v]); say('added: 30 bones and the skeleton that holds them, nothing else', len(new) == 31 and 'AstraR08' in new and not any(x.startswith('AstraR08_') for x in new), new=len(new))
more = Counter(B[4]) - Counter(A[4]); say('maps and materials linked in the same way; the only new links belong to the skeleton', not [x for x in Counter(A[4]) - Counter(B[4]) if 'Model' not in str(x)] and not any(('Texture' in str(x) or 'Material' in str(x) or 'Video' in str(x)) for x in more), gone=[str(x) for x in Counter(A[4]) - Counter(B[4])][:3]); json.dump(R, open(f'{ROOT}/analysis/check_same.json', 'w'), indent=1); print(sum(r['ok'] for r in R), 'of', len(R))
