"""The chosen sculpt as a lossless backup, stored as its difference from the corrected one (which stays whole and untouched in ../purple_monster_v5_face/backup).

    python r3_backup.py save                       model/work/s_r3.npz -> backup/r3_sculpt_*.xz
    python r3_backup.py restore CORRECTED.npz F    puts it together again as F (.npz); CORRECTED.npz comes from pmf_backup.py restore in purple_monster_v5_face/src
Points taken over from the corrected sculpt are stored as their difference from it, new ones as the difference from the point before.
"""
import hashlib, json, lzma, os, sys
from multiprocessing import Pool
import numpy as np
import r3_shape as S
B = os.path.join(S.ROOT, 'backup'); BY_POINT = ('v', 'n', 'c', 'r', 'micro', 'k', 'eye'); sha = lambda a: hashlib.sha256(a.tobytes()).hexdigest()
bits = lambda a: np.frombuffer(np.ascontiguousarray(a).tobytes(), np.uint32).reshape(len(a), -1)


def pack(a): return lzma.compress(np.frombuffer(a.T.tobytes(), np.uint8).reshape(-1, 4).T.tobytes(), preset=6)


def unpack(b, n): raw = np.frombuffer(lzma.decompress(b), np.uint8); return np.frombuffer(raw.reshape(4, -1).T.tobytes(), np.uint32).reshape(-1, n).T


def away(a, base, src):          # differences, both ways
    k = src >= 0; out = np.empty_like(a); out[k] = a[k] ^ base[src[k]]; q = a[~k]; out[~k] = np.diff(q, axis=0, prepend=np.zeros((1, a.shape[1]), np.uint32)); return out


def back(d, base, src): k = src >= 0; out = np.empty_like(d); out[k] = d[k] ^ base[src[k]]; out[~k] = np.cumsum(d[~k], axis=0, dtype=np.uint32); return out


def save():
    d = S.sculpt(); o = np.load(S.CORRECTED); src = d['src'].astype(np.int32); out = {k: away(bits(d[k].astype(np.float32)), bits(o[k].astype(np.float32)), src) for k in BY_POINT}
    for k in ('f', 'src', 'zone', 'tooth'): q = bits(d[k].astype(np.int32)); out[k] = np.diff(q, axis=0, prepend=np.zeros((1, q.shape[1]), np.uint32))
    with Pool(2) as P: packed = dict(zip(out, P.map(pack, list(out.values()), chunksize=1)))
    info = dict(content=S.content(d), corrected_md5=hashlib.md5(open(S.CORRECTED, 'rb').read()).hexdigest(), arrays={})
    for k, b in packed.items(): p = f'r3_sculpt_{k}.xz'; open(os.path.join(B, p), 'wb').write(b); info['arrays'][k] = dict(file=p, shape=list(d[k].shape), dtype=str(d[k].dtype), sha256=sha(d[k]), bytes=len(b)); print(k, round(len(b) / 1e6, 2), 'MB', flush=True)
    json.dump(info, open(os.path.join(B, 'r3_sculpt.json'), 'w'), indent=1)


def restore(corrected, path):
    info = json.load(open(os.path.join(B, 'r3_sculpt.json'))); o = np.load(corrected); A = info['arrays']; get = lambda k: unpack(open(os.path.join(B, A[k]['file']), 'rb').read(), A[k]['shape'][0]); out = {}
    for k in ('src', 'f', 'zone', 'tooth'): out[k] = np.frombuffer(np.cumsum(get(k), axis=0, dtype=np.uint32).tobytes(), np.int32).reshape(A[k]['shape']).astype(A[k]['dtype'])
    for k in BY_POINT: out[k] = np.frombuffer(back(get(k), bits(o[k].astype(np.float32)), out['src']).tobytes(), np.float32).reshape(A[k]['shape']).astype(A[k]['dtype'])
    for k, i in A.items(): assert sha(out[k]) == i['sha256'], k
    np.savez(path, **out); print('restored, every array identical; accepted as the chosen sculpt:', S.content(np.load(path)) == S.CONTENT)


if __name__ == '__main__': save() if sys.argv[1] == 'save' else restore(sys.argv[2], sys.argv[3])
