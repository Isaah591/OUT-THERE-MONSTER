"""The approved sculpt as a lossless, compressed backup.

    python pmf_backup.py save       model/work of V5 -> backup/approved_sculpt_part*.xz
    python pmf_backup.py restore F  puts the file back together as F (.npz) and checks it array by array

Every array is stored byte for byte (bytes of equal rank side by side, differences between neighbours for the triangles; this only makes it smaller).
"""
import hashlib, json, lzma, os, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, '..', 'backup'); SRC = os.path.join(HERE, '..', '..', 'purple_monster_v5', 'model', 'work', 's_x_arms.npz')
FILTERS = [dict(id=lzma.FILTER_LZMA2, preset=6)]
sha = lambda a: hashlib.sha256(a.tobytes()).hexdigest()


def pack(a):
    x = a.reshape(len(a), -1); x = np.frombuffer(x.tobytes(), np.uint32).reshape(x.shape)
    x = np.diff(x, axis=0, prepend=np.zeros((1, x.shape[1]), np.uint32))          # wraps round, so nothing is lost
    return lzma.compress(np.frombuffer(x.T.tobytes(), np.uint8).reshape(-1, 4).T.tobytes(), lzma.FORMAT_XZ, filters=FILTERS)


def unpack(b, shape, dtype):
    raw = np.frombuffer(lzma.decompress(b), np.uint8); n = shape[0]; c = int(np.prod(shape)) // n; x = np.frombuffer(raw.reshape(4, -1).T.tobytes(), np.uint32).reshape(c, n).T
    return np.frombuffer(np.cumsum(x, axis=0, dtype=np.uint32).tobytes(), dtype).reshape(shape)


def save():
    d = np.load(SRC); info = dict(source=dict(file='purple_monster_v5/model/work/s_x_arms.npz', md5=hashlib.md5(open(SRC, 'rb').read()).hexdigest()), arrays={})
    with ThreadPoolExecutor(4) as ex: out = dict(zip(d.files, ex.map(lambda k: pack(d[k]), d.files)))
    for k in d.files:
        p = f'approved_sculpt_{k}.xz'; open(os.path.join(B, p), 'wb').write(out[k]); info['arrays'][k] = dict(file=p, shape=list(d[k].shape), dtype=str(d[k].dtype), sha256=sha(d[k]), bytes=len(out[k])); print(k, round(len(out[k]) / 1e6, 1), 'MB', flush=True)
    json.dump(info, open(os.path.join(B, 'approved_sculpt.json'), 'w'), indent=1)


def restore(path):
    info = json.load(open(os.path.join(B, 'approved_sculpt.json'))); out = {}
    for k, i in info['arrays'].items():
        a = unpack(open(os.path.join(B, i['file']), 'rb').read(), tuple(i['shape']), i['dtype']); assert sha(a) == i['sha256'], k; out[k] = a
    np.savez(path, **out); print('restored, every array identical;', 'whole file identical:', hashlib.md5(open(path, 'rb').read()).hexdigest() == info['source']['md5'])


if __name__ == '__main__': save() if sys.argv[1] == 'save' else restore(sys.argv[2])
