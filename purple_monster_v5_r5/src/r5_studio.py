"""Purple Monster V5 R5: writes the numbers of the exported file into the Studio check and bundles it.

    python r5_studio.py        needs analysis/part_boxes.json (r5_check.py file)  -> studio/PurpleMonsterV5_R5_Check.rbxmx
"""
import json, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); ST = os.path.join(ROOT, 'studio'); R4 = os.path.join(ROOT, '..', 'purple_monster_v5_r4')
if __name__ == '__main__':
    B = json.load(open(os.path.join(ROOT, 'analysis', 'part_boxes.json'))); tris = json.load(open(os.path.join(R4, 'analysis', 'game_mesh.json')))['triangles']; v3 = lambda q: 'Vector3.new(%s)' % ', '.join(f'{x + 0.0:.4f}' for x in q); rows = []
    for p, b in B.items(): (a, c, d), (x, y, z) = b['size'], b['centre']; rows.append(f'\t{p} = {{ size = {v3((a, d, c))}, at = {v3((-x, z, y))} }},')          # Blender (left, back, up) -> Roblox (right, up, back)
    top = max(b['centre'][2] + b['size'][2] / 2 for b in B.values()); low = min(b['centre'][2] - b['size'][2] / 2 for b in B.values())
    s = open(os.path.join(ST, 'src', 'PM5Check.luau')).read().replace('--@PARTS', '\n'.join(rows)).replace('--@HEIGHT', f'{top - low:.3f}, {tris}'); assert ']]>' not in s
    x = ['<roblox version="4">', '\t<Item class="ModuleScript" referent="RBX0">', '\t\t<Properties>', '\t\t\t<string name="Name">PurpleMonsterV5_R5_Check</string>', f'\t\t\t<ProtectedString name="Source"><![CDATA[{s}]]></ProtectedString>', '\t\t</Properties>', '\t</Item>', '</roblox>', '']
    open(os.path.join(ST, 'PurpleMonsterV5_R5_Check.rbxmx'), 'w', newline='\n').write('\n'.join(x)); print('wrote studio/PurpleMonsterV5_R5_Check.rbxmx, height', round(top - low, 3), 'studs,', tris, 'triangles')
