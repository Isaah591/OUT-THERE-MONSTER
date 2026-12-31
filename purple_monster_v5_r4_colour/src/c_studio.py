"""Bundles the Studio comparison kit.    python c_studio.py  -> studio/PurpleMonsterV5_Colour.rbxmx"""
import os
ST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'studio')
if __name__ == '__main__':
    s = open(os.path.join(ST, 'src', 'PM5Colour.luau')).read(); assert ']]>' not in s
    x = ['<roblox version="4">', '\t<Item class="ModuleScript" referent="RBX0">', '\t\t<Properties>', '\t\t\t<string name="Name">PurpleMonsterV5_Colour</string>', f'\t\t\t<ProtectedString name="Source"><![CDATA[{s}]]></ProtectedString>', '\t\t</Properties>', '\t</Item>', '</roblox>', '']; open(os.path.join(ST, 'PurpleMonsterV5_Colour.rbxmx'), 'w', newline='\n').write('\n'.join(x)); print('wrote studio/PurpleMonsterV5_Colour.rbxmx')
