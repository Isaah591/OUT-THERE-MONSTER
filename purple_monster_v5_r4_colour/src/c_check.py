"""Is a test really R4 with other colours and nothing else?    python c_check.py    reads the exported files back, value by value -> analysis/check.json"""
import hashlib, json, os, sys
import numpy as np
import bpy, addon_utils
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); R4 = os.path.join(ROOT, '..', 'purple_monster_v5_r4')
addon_utils.enable('io_scene_fbx')
from io_scene_fbx import parse_fbx
TAN = (b'LayerElementTangent', b'LayerElementBinormal')          # worked out afresh from points, normals and texture coordinates at every export: equal up to rounding
sha = lambda b: hashlib.sha256(b).hexdigest()


def read(p):
    """every value of the file: geometry (points, faces, normals, tangents, texture coordinates), placement, materials, links; pictures apart"""
    root, _ = parse_fbx.parse(p, use_namedtuple=True); objs = [e for e in root.elems if e.id == b'Objects'][0]; name = {}; geo, model, mat, pic, tan, link = {}, {}, {}, {}, {}, []
    dump = lambda e: [(e.id, [np.asarray(v).tobytes() if hasattr(v, 'tolist') or hasattr(v, 'typecode') else v for v in e.props], [dump(c) for c in e.elems])]
    for e in objs.elems:
        n = e.props[1].split(b'\0')[0].decode() if len(e.props) > 1 and isinstance(e.props[1], bytes) else ''; name[e.props[0]] = e.id.decode() + ':' + n
        if e.id == b'Geometry': geo[n] = sha(repr([dump(c) for c in e.elems if c.id not in TAN]).encode()); tan[n] = [np.asarray(q.props[0], float) for c in e.elems if c.id in TAN for q in c.elems if q.id in (b'Tangents', b'Binormals')]
        elif e.id == b'Model': model[n] = sha(repr([dump(c) for c in e.elems]).encode())
        elif e.id == b'Material': mat[n] = sha(repr([dump(c) for c in e.elems]).encode())
        elif e.id == b'Video':
            f = [c.props[0] for c in e.elems if c.id in (b'RelativeFilename', b'Filename')][0].decode().replace('\\', '/').split('/')[-1]
            for c in e.elems:
                if c.id == b'Content' and c.props and len(c.props[0]): pic[f] = sha(c.props[0])
    for c in [e for e in root.elems if e.id == b'Connections'][0].elems: link.append((name.get(c.props[1], 'root').split('.')[0], name.get(c.props[2], 'root').split('.')[0], c.props[3].decode() if len(c.props) > 3 else ''))
    return geo, model, mat, pic, sorted(link), tan


ok = bad = 0; out = {}


def say(c, t):
    global ok, bad
    ok += c; bad += not c; print('  ok   ' if c else '  FAIL ', t)


A = read(os.path.join(R4, 'export', 'PurpleMonsterV5_R4_Static.fbx'))
for t in sys.argv[1:] or ('C', 'D', 'E'):
    B = read(os.path.join(ROOT, 'export', f'PurpleMonsterV5_R4_Test_{t}.fbx')); print('Test', t)
    say(len(B[0]) == 7 and A[0] == B[0], '7 meshes: points, faces, normals and texture coordinates identical to R4, to the last bit'); far = max(np.abs(a - b).max() for n in A[5] for a, b in zip(A[5][n], B[5][n])); say(all(len(A[5][n]) == len(B[5][n]) == 2 for n in A[5]) and far < 1e-6, f'tangents, recalculated by every export, equal up to rounding (largest difference {far:.1e})'); say(A[1] == B[1], 'size, place and orientation of all parts identical'); say(A[2] == B[2], 'material settings identical'); say(A[4] == B[4], 'maps linked in the same way')
    diff = sorted(k for k in A[3] if A[3][k] != B[3].get(k)); say(set(A[3]) == set(B[3]) and len(B[3]) == 28, '28 maps embedded under the same names'); say(diff == sorted(k for k in A[3] if '_Color' in k or '_Metalness' in k), f'exactly the 7 colour and 7 metalness maps differ, the 7 normal and 7 roughness maps are identical')
    say(all(B[3][k] == sha(open(f'{ROOT}/maps/{t}/{k}', 'rb').read()) for k in diff), 'the new maps in the file are the ones in maps/' + t); out[t] = dict(changed=diff)
print(f'{ok} passed, {bad} failed'); json.dump(dict(passed=int(ok), failed=int(bad), tests=out), open(f'{ROOT}/analysis/check.json', 'w'), indent=1)
