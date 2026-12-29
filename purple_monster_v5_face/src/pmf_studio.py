"""Purple Monster V5 final: writes the numbers of the exported file into the Studio check and bundles it.

    python pmf_studio.py        needs analysis/part_boxes.json (pmf_check.py file)  -> studio/PurpleMonsterV5_R2_Check.rbxmx
"""
import json, os
import pmf_shape as S
ST = os.path.join(S.ROOT, 'studio')
if __name__ == '__main__':
    B = json.load(open(os.path.join(S.ROOT, 'analysis', 'part_boxes.json'))); tris = json.load(open(os.path.join(S.ROOT, 'analysis', 'game_mesh.json')))['triangles']; v3 = lambda q: 'Vector3.new(%s)' % ', '.join(f'{x + 0.0:.4f}' for x in q); rows = []
    for p, b in B.items(): (a, c, d), (x, y, z) = b['size'], b['centre']; rows.append(f'\t{p} = {{ size = {v3((a, d, c))}, at = {v3((-x, z, y))} }},')          # Blender (left, back, up) -> Roblox (right, up, back)
    top = max(b['centre'][2] + b['size'][2] / 2 for b in B.values()); low = min(b['centre'][2] - b['size'][2] / 2 for b in B.values())
    s = open(os.path.join(ST, 'src', 'PM5Check.luau')).read().replace('--@PARTS', '\n'.join(rows)).replace('--@HEIGHT', f'{top - low:.3f}, {tris}'); assert ']]>' not in s; open(os.path.join(S.WORK, 'PM5Check_filled.luau'), 'w').write(s)
    x = ['<roblox version="4">', '\t<Item class="ModuleScript" referent="RBX0">', '\t\t<Properties>', '\t\t\t<string name="Name">PurpleMonsterV5_R2_Check</string>', f'\t\t\t<ProtectedString name="Source"><![CDATA[{s}]]></ProtectedString>', '\t\t</Properties>', '\t</Item>', '</roblox>', '']
    open(os.path.join(ST, 'PurpleMonsterV5_R2_Check.rbxmx'), 'w', newline='\n').write('\n'.join(x)); print('wrote studio/PurpleMonsterV5_R2_Check.rbxmx, height', round(top - low, 3), 'studs,', tris, 'triangles')
