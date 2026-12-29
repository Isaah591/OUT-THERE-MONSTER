"""Purple Monster V5 final: the ZIP for Roblox Studio, byte for byte the files of the repository.    python pmf_zip.py"""
import hashlib, os, zipfile
import pmf_shape as S
if __name__ == '__main__':
    R = os.path.abspath(S.ROOT); L = ['docs/ROBLOX_IMPORT.md', 'export/PurpleMonsterV5_R2_Static.fbx', 'studio/PurpleMonsterV5_R2_Check.rbxmx'] + sorted('renders/' + f for f in os.listdir(R + '/renders') if f.endswith('.png')) + sorted('textures/' + f for f in os.listdir(R + '/textures') if f.endswith('.png')); os.makedirs(R + '/download', exist_ok=True); out = R + '/download/PurpleMonsterV5_R2_Roblox_ImportTest.zip'; sums = ''
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for f in L: b = open(f'{R}/{f}', 'rb').read(); sums += f'{hashlib.md5(b).hexdigest()}  {f}\n'; z.writestr(zipfile.ZipInfo('PurpleMonsterV5_R2/' + f, (2026, 12, 29, 20, 0, 0)), b, zipfile.ZIP_DEFLATED)
        z.writestr(zipfile.ZipInfo('PurpleMonsterV5_R2/CHECKSUMS.md5', (2026, 12, 29, 20, 0, 0)), sums, zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        for f in L: assert z.read('PurpleMonsterV5_R2/' + f) == open(f'{R}/{f}', 'rb').read()
    print('wrote', out, round(os.path.getsize(out) / 1e6, 1), 'MB,', len(L), 'files, all read back identical')
