"""The approved sculpt (../astra_r08_feral_r6, which stays as it is) as a lossless backup of its very points: the repository otherwise holds only the programs that build it.

    python a_backup.py save           ../astra_r08_feral_r6/work/*.npz -> backup/*.xz, backup/sculpt.json
    python a_backup.py check          unpacks everything again in memory and compares it, number by number, with the working files
    python a_backup.py restore DIR    writes the .npz files into DIR"""
import hashlib, json, lzma, os, sys
from multiprocessing import get_context
import numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a_plan import SC, ROOT          # noqa
B = ROOT + '/backup/'; FILES = ('skin_body', 'skin_stump', 'skin_head_U', 'skin_head_L', 'skin_head_S', 'teeth_C', 'eyes_C', 'hrods_C', 'claws', 'rods', 'sinew', 'neck'); DATA = {}; sha = lambda a: hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def pack(a):
    """differences from the point before, byte planes apart, then LZMA"""
    w = a.dtype.itemsize; q = np.frombuffer(np.ascontiguousarray(a).tobytes(), f'u{w}').reshape(len(a), -1).T; d = np.diff(q, axis=1, prepend=np.zeros((len(q), 1), q.dtype)); return lzma.compress(np.frombuffer(d.tobytes(), np.uint8).reshape(-1, w).T.tobytes(), preset=4)


def unpack(b, shape, dtype): w = np.dtype(dtype).itemsize; raw = np.frombuffer(lzma.decompress(b), np.uint8).reshape(w, -1).T.tobytes(); d = np.frombuffer(raw, f'u{w}').reshape(-1, shape[0]); return np.frombuffer(np.ascontiguousarray(np.cumsum(d, axis=1, dtype=f'u{w}').T).tobytes(), dtype).reshape(shape)


def job(k): f, a = k; x = DATA[k]; b = pack(x); p = f'{f}_{a}.xz'; open(B + p, 'wb').write(b); return f'{f}/{a}', dict(file=p, shape=list(x.shape), dtype=str(x.dtype), sha256=sha(x), bytes=len(b))


def same(k): info = INFO[k]; return k, sha(unpack(open(B + info['file'], 'rb').read(), info['shape'], info['dtype'])) == info['sha256'] == sha(DATA[tuple(k.split('/'))])


def read():
    for f in FILES: z = np.load(SC + f + '.npz'); DATA.update({(f, a): z[a] for a in z.files})


if __name__ == '__main__':
    os.makedirs(B, exist_ok=True); what = sys.argv[1]
    if what == 'save':
        read()
        with get_context('fork').Pool(3) as P: info = dict(P.imap_unordered(job, sorted(DATA, key=lambda k: -DATA[k].nbytes)))
        json.dump(info, open(B + 'sculpt.json', 'w'), indent=1); print(len(info), 'arrays,', round(sum(i['bytes'] for i in info.values()) / 1e6, 1), 'MB, largest', max(i['bytes'] for i in info.values()) / 1e6)
    INFO = json.load(open(B + 'sculpt.json'))
    if what == 'check':
        read(); assert {'/'.join(k) for k in DATA} == set(INFO)
        with get_context('fork').Pool(3) as P: r = dict(P.imap_unordered(same, INFO))
        print('identical:', all(r.values()), len(r), 'arrays')
    if what == 'restore':
        for f in FILES: np.savez_compressed(os.path.join(sys.argv[2], f + '.npz'), **{k.split('/')[1]: unpack(open(B + i['file'], 'rb').read(), i['shape'], i['dtype']) for k, i in INFO.items() if k.split('/')[0] == f})
