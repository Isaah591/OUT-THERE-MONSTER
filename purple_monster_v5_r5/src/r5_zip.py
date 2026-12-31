"""Purple Monster V5 R5: the ZIP for Roblox Studio, byte for byte the files of the repository.    python r5_zip.py"""
import hashlib, os, zipfile
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); T = (2026, 12, 31, 12, 0, 0); TOP = 'PurpleMonsterV5_R5/'
if __name__ == '__main__':
    L = ['docs/ROBLOX_IMPORT.md', 'export/PurpleMonsterV5_R5_Static.fbx', 'studio/PurpleMonsterV5_R5_Check.rbxmx'] + [f'{d}/{f}' for d in ('renders', 'textures') for f in sorted(os.listdir(f'{R}/{d}')) if f.endswith('.png')]; out = R + '/download/PurpleMonsterV5_R5_Roblox.zip'; sums = ''
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for f in L: b = open(f'{R}/{f}', 'rb').read(); sums += f'{hashlib.md5(b).hexdigest()}  {f}\n'; z.writestr(zipfile.ZipInfo(TOP + f, T), b, zipfile.ZIP_DEFLATED)
        z.writestr(zipfile.ZipInfo(TOP + 'CHECKSUMS.md5', T), sums, zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        for f in L: assert z.read(TOP + f) == open(f'{R}/{f}', 'rb').read()
    print('wrote', os.path.basename(out), round(os.path.getsize(out) / 1e6, 1), 'MB,', len(L), 'files, all read back identical')
