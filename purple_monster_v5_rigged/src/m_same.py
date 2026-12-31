"""Purple Monster V5, rigged: the exported character against R5's approved file: shape, texture coordinates, materials and all 28 maps.    python m_same.py -> analysis/check_same.json"""
import hashlib, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); src = open(f'{REPO}/purple_monster_v5_r4_colour/src/c_check.py').read().split('ok = bad = 0')[0]; g = dict(__file__=f'{REPO}/purple_monster_v5_r4_colour/src/c_check.py', __name__='c'); exec(compile(src, 'c_check', 'exec'), g)
A, B = g['read'](f'{REPO}/purple_monster_v5_r5/export/PurpleMonsterV5_R5_Static.fbx'), g['read'](f'{ROOT}/export/PurpleMonsterV5.fbx'); R = []
def say(t, c, **k): R.append(dict(check=t, ok=bool(c), **k)); print('ok  ' if c else 'FAIL', t, k or '')
say('7 meshes: points, faces, normals and texture coordinates identical to R5, to the last bit', len(B[0]) == 7 and A[0] == B[0]); far = max(float(np.abs(a - b).max()) for n in A[5] for a, b in zip(A[5][n], B[5][n])); say('tangents equal up to rounding', far < 1e-6, largest_difference=far); say('material settings identical', A[2] == B[2]); say('all 28 maps identical to R5', len(B[3]) == 28 and A[3] == B[3]); new = set(B[1]) - set(A[1]); say('size, place and orientation of all 7 parts identical', all(B[1].get(k) == v for k, v in A[1].items())); say('added: 20 bones and the skeleton that holds them, nothing else', len(new) == 21 and 'PurpleMonsterV5' in new and not any(x.startswith('PurpleMonsterV5_') for x in new))
from collections import Counter
more = Counter(B[4]) - Counter(A[4]); say('maps and materials linked in the same way; the only new links belong to the skeleton', not Counter(A[4]) - Counter(B[4]) and not any(('Texture' in str(x) or 'Material' in str(x) or 'Video' in str(x)) for x in more))
json.dump(R, open(f'{ROOT}/analysis/check_same.json', 'w'), indent=1)
