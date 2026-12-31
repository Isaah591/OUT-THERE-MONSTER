"""Purple Monster V5, rigged: the ZIP for Roblox Studio, byte for byte the files of the repository.    python m_zip.py"""
import hashlib, os, zipfile
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); T = (2026, 12, 31, 12, 0, 0); TEX = R + '/../purple_monster_v5_r5/textures'; TOP = 'PurpleMonsterV5_Rigged/'
at = lambda f: f'{TEX}/{f[9:]}' if f.startswith('textures/') else f'{R}/{f}'          # the approved textures of R5, used unchanged
if __name__ == '__main__':
    L = ['docs/ROBLOX_IMPORT.md', 'export/PurpleMonsterV5.fbx', *(f'export/animations/PurpleMonsterV5_{c}.fbx' for c in ('Idle', 'Walk', 'Attack')), 'studio/PurpleMonsterV5_Studio.rbxmx'] + [f'renders/{f}' for f in sorted(os.listdir(f'{R}/renders'))] + [f'textures/{f}' for f in sorted(os.listdir(TEX)) if f.endswith('.png')]; out = R + '/download/PurpleMonsterV5_Rigged_Roblox.zip'; sums = ''
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for f in L: b = open(at(f), 'rb').read(); sums += f'{hashlib.md5(b).hexdigest()}  {f}\n'; z.writestr(zipfile.ZipInfo(TOP + f, T), b, zipfile.ZIP_DEFLATED)
        z.writestr(zipfile.ZipInfo(TOP + 'CHECKSUMS.md5', T), sums, zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        for f in L: assert z.read(TOP + f) == open(at(f), 'rb').read()
    print('wrote', os.path.basename(out), round(os.path.getsize(out) / 1e6, 1), 'MB,', len(L), 'files, all read back identical')
