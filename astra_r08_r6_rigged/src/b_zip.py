"""ASTRA R08, rigged for Roblox: the ZIP for Roblox Studio, byte for byte the files of the repository (the textures come from the approved model's folder).    python b_zip.py"""
import hashlib, os, zipfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G = os.path.dirname(R) + '/astra_r08_r6_game/textures'
if __name__ == '__main__':
    L = {f: f'{R}/{f}' for f in ['docs/ROBLOX_IMPORT.md', 'export/AstraR08_R6_Rigged.fbx', 'studio/AstraR08_R6_Studio.rbxmx'] + sorted('renders/' + x for x in os.listdir(R + '/renders') if x.endswith('.jpg'))}; L.update({'textures/' + x: f'{G}/{x}' for x in sorted(os.listdir(G)) if x.endswith('.png')}); os.makedirs(R + '/download', exist_ok=True); out = R + '/download/AstraR08_R6_Rigged_Roblox.zip'; sums = ''; when = (2027, 1, 2, 12, 0, 0)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for f, p in L.items(): b = open(p, 'rb').read(); sums += f'{hashlib.md5(b).hexdigest()}  {f}\n'; z.writestr(zipfile.ZipInfo('AstraR08_R6_Rigged/' + f, when), b, zipfile.ZIP_DEFLATED)
        z.writestr(zipfile.ZipInfo('AstraR08_R6_Rigged/CHECKSUMS.md5', when), sums, zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        for f, p in L.items(): assert z.read('AstraR08_R6_Rigged/' + f) == open(p, 'rb').read()
    print('wrote', out, round(os.path.getsize(out) / 1e6, 1), 'MB,', len(L), 'files, all read back identical')
