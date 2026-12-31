"""Purple Monster V5, rigged: writes the numbers of the exported files into the Studio kit and bundles it.    python m_studio.py -> studio/PurpleMonsterV5_Studio.rbxmx"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m_clips as C  # noqa: E402
from k_mesh import STUD  # noqa: E402
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); ST = f'{ROOT}/studio'; REPO = os.path.dirname(ROOT); AX = np.array([(-1, 0, 0), (0, 0, 1), (0, 1, 0)], float)          # Blender (left, back, up) -> Roblox (right, up, back)
v3 = lambda q, n=4: 'Vector3.new(%s)' % ', '.join(f'{x + 0.0:.{n}f}' for x in q)
MOMENTS = dict(Idle=(0, 40, 80, 110, 150), Walk=(0, 9, 18, 27), Attack=(5, 14, 18, 24, 32)); PRIORITY = dict(Idle='Idle', Walk='Movement', Attack='Action')


def rotvec(m): from scipy.spatial.transform import Rotation as Q; return np.degrees(Q.from_matrix(m).as_rotvec())


if __name__ == '__main__':
    B = json.load(open(f'{REPO}/purple_monster_v5_r5/analysis/part_boxes.json')); tris = json.load(open(f'{REPO}/purple_monster_v5_r4/analysis/game_mesh.json'))['triangles']; parts = [f"\t{p} = {{ size = {v3((b['size'][0], b['size'][2], b['size'][1]))}, at = {v3((-b['centre'][0], b['centre'][2], b['centre'][1]))} }}," for p, b in B.items()]; top = max(b['centre'][2] + b['size'][2] / 2 for b in B.values()); low = min(b['centre'][2] - b['size'][2] / 2 for b in B.values())
    names = [b[0] for b in C.R.BONES]; bones = [f"\t{n} = {{ {f'parent = {chr(34)}{C.P.PARENT[n]}{chr(34)}, ' if C.P.PARENT[n] else ''}at = {v3(AX @ C.P.REST[n][:3, 3] / STUD)} }}," for n in names]; clips = []
    for n in C.SECONDS:
        c, _ = C.clip(n); L = []
        for f in MOMENTS[n]:
            fr = C.P.frames(*c[f]); t = {b: AX @ rotvec(fr[b][:3, :3] @ C.P.REST[b][:3, :3].T) for b in names if b != 'Root'}; mv = AX @ (fr['LowerTorso'][:3, 3] - C.P.REST['LowerTorso'][:3, 3]) / STUD; L.append(f"\t\t\t{{ t = {f / C.FPS:.4f}, move = {v3(mv)}, turn = {{ {', '.join(f'{b} = {v3(x, 2)}' for b, x in t.items())} }} }},")
        clips += [f'\t{{', f'\t\tname = "{n}", seconds = {C.SECONDS[n]:g}, loop = {str(C.LOOP[n]).lower()}, priority = "{PRIORITY[n]}",', '\t\tmoments = {'] + L + ['\t\t},', '\t},']
    # what the tests need: every bone's standing place and its posed place at the moments above, straight from the clips
    from k_mesh import STUD as U; m4 = lambda m: [round(float(x), 6) + 0.0 for x in np.r_[AX @ m[:3, 3] / U, (AX @ m[:3, :3]).ravel()]]
    fx = dict(bones=[dict(name=n, parent=C.P.PARENT[n], rest=m4(C.P.REST[n])) for n in names], clips={n: dict(seconds=C.SECONDS[n], frames=[dict(time=f / C.FPS, P={b: m4(m) for b, m in C.P.frames(*C.clip(n)[0][f]).items() if b in names}) for f in sorted({0, *MOMENTS[n], round(C.SECONDS[n] * C.FPS)})]) for n in C.SECONDS}); json.dump(fx, open(f'{ST}/tests/fixture.json', 'w'), separators=(',', ':'))
    gs = open(f'{REPO}/green_stalker_v17_final/studio/src/GS17Check.luau').read(); a = gs.index('local function ksEvaluator'); b = gs.index('local function posedFrom'); s = open(f'{ST}/src/PM5Check.luau').read()
    for k, x in {'--@PARTS': '\n'.join(parts), '--@HEIGHT': f'{top - low:.3f}, {tris}', '--@ORDER': ', '.join(f'"{n}"' for n in names), '--@BONES': '\n'.join(bones), '--@CLIPS': '\n'.join(clips), '--@READERS\n': gs[a:b]}.items(): assert s.count(k) == 1, k; s = s.replace(k, x)
    t = open(f'{ST}/src/PM5ClipTest.server.luau').read(); assert t.count('--@HIT') == 1; t = t.replace('--@HIT', f'{C.HIT:.2f}'); assert ']]>' not in s + t; item = lambda cls, ref, name, src: [f'\t\t<Item class="{cls}" referent="{ref}">', '\t\t\t<Properties>', f'\t\t\t\t<string name="Name">{name}</string>', f'\t\t\t\t<ProtectedString name="Source"><![CDATA[{src}]]></ProtectedString>', '\t\t\t</Properties>', '\t\t</Item>']
    x = ['<roblox version="4">', '\t<Item class="Folder" referent="RBX0">', '\t\t<Properties>', '\t\t\t<string name="Name">PurpleMonsterV5_Studio</string>', '\t\t</Properties>', *item('ModuleScript', 'RBX1', 'PM5Check', s), *item('Script', 'RBX2', 'PM5ClipTest', t), '\t</Item>', '</roblox>', '']; open(f'{ST}/PurpleMonsterV5_Studio.rbxmx', 'w', newline='\n').write('\n'.join(x)); print('wrote studio/PurpleMonsterV5_Studio.rbxmx;', len(names), 'bones,', len(MOMENTS), 'clips, walking speed', round(C.SPEED / STUD, 2), 'studs/s')
