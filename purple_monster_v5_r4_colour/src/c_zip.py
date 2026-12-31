"""The download for Studio: the three test files, the comparison kit and the guide.    python c_zip.py  -> download/PurpleMonsterV5_R4_ColourTests.zip"""
import hashlib, os, zipfile
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); T = (2026, 12, 31, 12, 0, 0); TOP = 'PurpleMonsterV5_R4_ColourTests/'
if __name__ == '__main__':
    L = [('docs/COLOUR_TESTS.md', 'COLOUR_TESTS.md')] + [(f'export/PurpleMonsterV5_R4_Test_{t}.fbx',) * 2 for t in 'CDE'] + [('studio/PurpleMonsterV5_Colour.rbxmx',) * 2]; L = [(a, b.split('/')[-1]) for a, b in L]; os.makedirs(R + '/download', exist_ok=True); out = R + '/download/PurpleMonsterV5_R4_ColourTests.zip'; sums = ''
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for a, b in L: d = open(f'{R}/{a}', 'rb').read(); sums += f'{hashlib.md5(d).hexdigest()}  {b}\n'; z.writestr(zipfile.ZipInfo(TOP + b, T), d, zipfile.ZIP_DEFLATED)
        z.writestr(zipfile.ZipInfo(TOP + 'CHECKSUMS.md5', T), sums, zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        for a, b in L: assert z.read(TOP + b) == open(f'{R}/{a}', 'rb').read()
    n = os.path.getsize(out); assert n < 100 * 1024 * 1024 - 2e6, n; print('wrote', os.path.basename(out), round(n / 1e6, 1), 'MB,', len(L), 'files, all read back identical')
