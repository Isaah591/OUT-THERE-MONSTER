"""ASTRA R08, rigged for Roblox: writes the numbers of the exported file into the Studio kit and bundles it.

    python b_studio.py           -> studio/AstraR08_R6_Studio.rbxmx and what its tests need (studio/tests/fixture.json)
    python b_studio.py between   -> analysis/pose_test.json: the pose test measured between the poses as well, ten moments of every move, with the limits of the approved skeleton and the jaw's collision test (needs embreex)"""
import json, os, sys
import numpy as np, scipy.spatial  # noqa
from scipy.spatial.transform import Rotation as Q, Slerp
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); sys.path[:0] = [HERE, f'{REPO}/astra_r08_r6_rig/src']
import s_bones as R, s_mesh as M, s_pose as P  # noqa: E402
ST = f'{ROOT}/studio'; AX = np.array([(-1, 0, 0), (0, 0, 1), (0, 1, 0)], float)          # Blender (left, back, up) -> Roblox (right, up, back)
v3 = lambda q, n=4: 'Vector3.new(%s)' % ', '.join(f'{x + 0.0:.{n}f}' for x in q); PO = P.poses(); S, W = P.SHUT, P.WIDE
PO['LeftArmRaised'] = (P.arm('Left', fwd=45, out=10, elbow=30, lift=15), None)          # the skeleton's own test pose LeftArmHigh goes 10 degrees further, and there an upper tooth touches the arm
# what the test shows: pose, jaw (None: as in the pose), seconds to get there, seconds to stay, what the Output says
SHOW = [('Rest', None, .5, 1.5, 'as he stands, the mouth 34 degrees open'), ('Rest', S, 1.5, 1.5, 'the mouth shuts'), ('Rest', W, 3, 1.5, 'and opens slowly, as wide as it goes: no tooth may touch another or the opposite jaw'), ('Rest', S, .25, 1, 'snaps shut'), ('Rest', W, .5, .8, ''), ('Rest', S, .25, 1, ''),
        ('HeadTurnLeft', None, 1.2, .5, 'the head turns to his left'), ('HeadTurnLeft', W, .8, .8, ''), ('HeadTurnRight', None, 1.8, .5, 'and to his right'), ('HeadTurnRight', W, .8, .8, ''), ('HeadDown', None, 1.2, .8, 'down'), ('HeadUp', None, 1.5, .8, 'and up'),
        ('ClawsOpen', None, 1.2, 1, 'the long claws spread'), ('ClawsClosed', None, .8, 1, 'and close'), ('RightArmForward', None, 1.2, .8, 'the long arm reaches forward'), ('RightArmOut', None, 1.2, .8, 'outwards'), ('LeftArmRaised', None, 1.5, 1, 'the short arm lifts: the thin sinew below it belongs to him'),
        ('StalkingStride', None, 1.5, 1.5, 'a stalking step'), ('ClawStrike', None, 1, 1.5, 'a strike with the long arm'), ('CrouchMenace', None, 1.5, 1.5, 'crouched, threatening'), ('RearUp', None, 1.5, 1.5, 'rearing up'), ('Rest', None, 1.5, .5, 'back to the way he stands')]


def show():
    for n, jaw, go, stay, say in SHOW: p, mv = PO[n]; p = dict(p); p.update({} if jaw is None else {'Jaw': (jaw, 0, 0)}); yield n, p, mv, go, stay, say


def data():
    B = json.load(open(f'{REPO}/astra_r08_r6_game/analysis/part_boxes.json')); tris = json.load(open(f'{REPO}/astra_r08_r6_game/analysis/game_mesh.json'))['triangles']; parts = []
    for p, b in B.items(): (a, c, d), (x, y, z) = b['size'], b['centre']; parts.append(f'\t{p} = {{ size = {v3((a, d, c))}, at = {v3((-x, z, y))} }},')
    top = max(b['centre'][2] + b['size'][2] / 2 for b in B.values()); low = min(b['centre'][2] - b['size'][2] / 2 for b in B.values()); bones = [f"\t{n} = {{ {f'parent = {chr(34)}{R.PARENT[n]}{chr(34)}, ' if R.PARENT[n] else ''}at = {v3(AX @ P.REST[n][:3, 3] / M.STUD)} }}," for n in R.NAMES]; poses, fx = [], []; m4 = lambda m: [round(float(x), 6) + 0.0 for x in np.r_[AX @ m[:3, 3] / M.STUD, (AX @ m[:3, :3]).ravel()]]
    for n, p, mv, go, stay, say in show():
        fr = P.frames(p, mv); t = {b: AX @ np.degrees(Q.from_matrix(fr[b][:3, :3] @ P.REST[b][:3, :3].T).as_rotvec()) for b in R.NAMES}; move = AX @ (fr['Pelvis'][:3, 3] - P.REST['Pelvis'][:3, 3]) / M.STUD
        poses.append(f"\t{{ name = \"{n}\", say = \"{say}\", move_for = {go:g}, hold = {stay:g}, move = {v3(move)}, turn = {{ {', '.join(f'{b} = {v3(x, 3)}' for b, x in t.items() if np.linalg.norm(x) > 1e-3)} }} }},"); fx.append({b: m4(m) for b, m in fr.items()})
    json.dump(dict(bones=[dict(name=n, parent=R.PARENT[n], rest=m4(P.REST[n])) for n in R.NAMES], poses=fx), open(f'{ST}/tests/fixture.json', 'w'), separators=(',', ':')); return {'--@PARTS': '\n'.join(parts), '--@HEIGHT': f'{top - low:.3f}, {tris}', '--@ORDER': ', '.join(f'"{n}"' for n in R.NAMES), '--@BONES': '\n'.join(bones), '--@POSES': '\n'.join(poses)}


def kit():
    s = open(f'{ST}/src/AstraCheck.luau').read(); t = open(f'{ST}/src/AstraPoseTest.server.luau').read()
    for k, x in data().items(): assert s.count(k) == 1, k; s = s.replace(k, x)
    assert ']]>' not in s + t; item = lambda cls, ref, name, src: [f'\t\t<Item class="{cls}" referent="{ref}">', '\t\t\t<Properties>', f'\t\t\t\t<string name="Name">{name}</string>', f'\t\t\t\t<ProtectedString name="Source"><![CDATA[{src}]]></ProtectedString>', '\t\t\t</Properties>', '\t\t</Item>']
    x = ['<roblox version="4">', '\t<Item class="Folder" referent="RBX0">', '\t\t<Properties>', '\t\t\t<string name="Name">AstraR08_R6_Studio</string>', '\t\t</Properties>', *item('ModuleScript', 'RBX1', 'AstraCheck', s), *item('Script', 'RBX2', 'AstraPoseTest', t), '\t</Item>', '</roblox>', '']; open(f'{ST}/AstraR08_R6_Studio.rbxmx', 'w', newline='\n').write('\n'.join(x)); print('wrote studio/AstraR08_R6_Studio.rbxmx;', len(R.NAMES), 'bones,', len(SHOW), 'steps,', sum(x[2] + x[3] for x in SHOW), 'seconds')


def steps():
    """the moments between: every bone goes straight from one pose to the next about its own joint, as CFrame:Lerp does it"""
    loc = lambda fr: {b: P.INV[b] @ P.REST[R.PARENT[b]] @ np.linalg.inv(fr[R.PARENT[b]]) @ fr[b] if R.PARENT[b] else P.INV[b] @ fr[b] for b in R.NAMES}; last, out = None, []
    for n, p, mv, *_ in show():
        new = loc(P.frames(p, mv))
        if last:
            sl = {b: Slerp([0, 1], Q.from_matrix([last[1][b][:3, :3], new[b][:3, :3]])) for b in R.NAMES}
            for i in range(1, 11): a = i / 10; out.append((f'{last[0]} > {n}', a, {b: sl[b](a).as_matrix() for b in R.NAMES}, {'Pelvis': P.REST['Pelvis'][:3, :3] @ ((1 - a) * last[1]['Pelvis'][:3, 3] + a * new['Pelvis'][:3, 3])}))
        last = (n, new)
    return out


def one(j):
    import s_audit as A, s_jaw as J, s_test as T
    n, a, p, mv = j; r = T.measure(J.m, J.w, p, mv); s, _ = A.sink(r['q']); hit = J.touch(r['q'], J.PAIRS); root = ROOTS; k = hit.get('jaw | neck')
    if k and k[1] <= root + 1: del hit['jaw | neck']
    return dict(move=n, at=a, shortest=round(r['low'], 3), longest=round(r['high'], 3), turned_cm2=round(r['turned'], 2), gap_mm=round(r['gap'], 5), sinks_cm={k: round(x - REST0[k], 2) for k, x in s.items() if x - REST0[k] > .3}, touching=hit)


if __name__ == '__main__':
    if sys.argv[1:] != ['between']: kit()
    else:
        import s_audit as A, s_jaw as J; from multiprocessing import get_context
        REST0 = A.sink(J.v)[0]; ROOTS = J.touch(J.v, [('jaw', 'neck')])['jaw | neck'][1]; L = steps()
        with get_context('fork').Pool(4) as p: r = p.map(one, L, 2)
        json.dump(dict(moments=len(r), moves=len(SHOW) - 1, longest=max(x['longest'] for x in r), shortest=min(x['shortest'] for x in r), turned_cm2=max(x['turned_cm2'] for x in r), gap_mm=max(x['gap_mm'] for x in r), results=r), open(f'{ROOT}/analysis/pose_test.json', 'w'), indent=1); print(len(r), 'moments; longest', max(x['longest'] for x in r), 'shortest', min(x['shortest'] for x in r), 'turned', max(x['turned_cm2'] for x in r), 'gap', max(x['gap_mm'] for x in r)); [print(x) for x in r if x['touching'] or x['sinks_cm'] or x['longest'] > 1.6 or x['shortest'] < .45 or x['turned_cm2'] > 10]
