"""ASTRA R08, Roblox model from the approved sixth round: the ZIP for Roblox Studio, byte for byte the files of the repository.    python a_zip.py"""
import hashlib, os, sys, zipfile
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a_plan import *          # noqa
if __name__ == '__main__':
    R = os.path.abspath(ROOT); L = ['docs/ROBLOX_IMPORT.md', 'export/AstraR08_R6_Static.fbx', 'studio/AstraR08_R6_Check.rbxmx'] + sorted('renders/' + f for f in os.listdir(R + '/renders') if f.endswith('.jpg')) + sorted('textures/' + f for f in os.listdir(R + '/textures') if f.endswith('.png')); os.makedirs(R + '/download', exist_ok=True); out = R + '/download/AstraR08_R6_Roblox_ImportTest.zip'; sums = ''; when = (2027, 1, 2, 12, 0, 0)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for f in L: b = open(f'{R}/{f}', 'rb').read(); sums += f'{hashlib.md5(b).hexdigest()}  {f}\n'; z.writestr(zipfile.ZipInfo('AstraR08_R6/' + f, when), b, zipfile.ZIP_DEFLATED)
        z.writestr(zipfile.ZipInfo('AstraR08_R6/CHECKSUMS.md5', when), sums, zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        for f in L: assert z.read('AstraR08_R6/' + f) == open(f'{R}/{f}', 'rb').read()
    print('wrote', out, round(os.path.getsize(out) / 1e6, 1), 'MB,', len(L), 'files, all read back identical')
