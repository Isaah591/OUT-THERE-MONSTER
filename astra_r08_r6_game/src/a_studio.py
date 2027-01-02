"""ASTRA R08, Roblox model from the approved sixth round: writes the numbers of the exported file into the Studio check and bundles it.

    python a_studio.py        needs analysis/part_boxes.json (a_check.py) -> studio/AstraR08_R6_Check.rbxmx"""
import json, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a_plan import *          # noqa
ST = ROOT + '/studio'
if __name__ == '__main__':
    B = json.load(open(ROOT + '/analysis/part_boxes.json')); tris = json.load(open(ROOT + '/analysis/game_mesh.json'))['triangles']; v3 = lambda q: 'Vector3.new(%s)' % ', '.join(f'{x + 0.0:.4f}' for x in q); rows = []
    for p, b in B.items(): (a, c, d), (x, y, z) = b['size'], b['centre']; rows.append(f'\t{p} = {{ size = {v3((a, d, c))}, at = {v3((-x, z, y))} }},')          # Blender (left, back, up) -> Roblox (right, up, back)
    top = max(b['centre'][2] + b['size'][2] / 2 for b in B.values()); low = min(b['centre'][2] - b['size'][2] / 2 for b in B.values()); s = open(ST + '/src/AstraCheck.luau').read().replace('--@PARTS', '\n'.join(rows)).replace('--@HEIGHT', f'{top - low:.3f}, {tris}'); assert ']]>' not in s
    x = ['<roblox version="4">', '\t<Item class="ModuleScript" referent="RBX0">', '\t\t<Properties>', '\t\t\t<string name="Name">AstraR08_R6_Check</string>', f'\t\t\t<ProtectedString name="Source"><![CDATA[{s}]]></ProtectedString>', '\t\t</Properties>', '\t</Item>', '</roblox>', '']
    open(ST + '/AstraR08_R6_Check.rbxmx', 'w', newline='\n').write('\n'.join(x)); print('wrote studio/AstraR08_R6_Check.rbxmx, height', round(top - low, 3), 'studs,', tris, 'triangles')
