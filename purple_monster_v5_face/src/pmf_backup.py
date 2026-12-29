"""The corrected sculpt as a lossless backup, stored as its difference from the approved one (which stays whole and untouched in ../purple_monster_v5_final/backup).

    python pmf_backup.py save                      model/work/s_x_face.npz -> backup/corrected_sculpt_*.xz
    python pmf_backup.py restore APPROVED.npz F    puts the corrected sculpt together again as F (.npz); APPROVED.npz comes from pmf_backup.py restore in purple_monster_v5_final/src
"""
import hashlib, json, lzma, os, sys
import numpy as np
import pmf_shape as S
B = os.path.join(S.ROOT, 'backup'); BY_POINT = ('v', 'n', 'c', 'r', 'micro', 'k', 'eye'); sha = lambda a: hashlib.sha256(a.tobytes()).hexdigest()
pack = lambda x: lzma.compress(np.frombuffer(x.T.tobytes(), np.uint8).reshape(-1, 4).T.tobytes(), preset=6)
bits = lambda a: np.frombuffer(a.tobytes(), np.uint32).reshape(len(a), -1)


def unpack(b, n): raw = np.frombuffer(lzma.decompress(b), np.uint8); return np.frombuffer(raw.reshape(4, -1).T.tobytes(), np.uint32).reshape(-1, n).T


def base(o, k, src): b = bits(o[k].astype(np.float32))[np.maximum(src, 0)].copy(); b[src < 0] = 0; return b


def save():
    d = S.sculpt(); o = np.load(S.APPROVED); src = d['src'].astype(np.int32); info = dict(content=S.content(d), approved_md5=hashlib.md5(open(S.APPROVED, 'rb').read()).hexdigest(), arrays={}); out = {k: bits(d[k].astype(np.float32)) ^ base(o, k, src) for k in BY_POINT}
    out['f'] = np.diff(bits(d['f'].astype(np.int32)), axis=0, prepend=np.zeros((1, 3), np.uint32)); out['src'] = np.diff(bits(src), axis=0, prepend=np.zeros((1, 1), np.uint32)); out['zone'] = bits(d['zone'].astype(np.int32))
    for k, x in out.items(): b = pack(x); p = f'corrected_sculpt_{k}.xz'; open(os.path.join(B, p), 'wb').write(b); info['arrays'][k] = dict(file=p, shape=list(d[k].shape), dtype=str(d[k].dtype), sha256=sha(d[k]), bytes=len(b)); print(k, round(len(b) / 1e6, 2), 'MB', flush=True)
    json.dump(info, open(os.path.join(B, 'corrected_sculpt.json'), 'w'), indent=1)


def restore(approved, path):
    info = json.load(open(os.path.join(B, 'corrected_sculpt.json'))); assert hashlib.md5(open(approved, 'rb').read()).hexdigest() == info['approved_md5'], 'not the approved sculpt'; o = np.load(approved); A = info['arrays']; get = lambda k: unpack(open(os.path.join(B, A[k]['file']), 'rb').read(), A[k]['shape'][0]); out = {}
    src = np.cumsum(get('src'), axis=0, dtype=np.uint32).astype(np.uint32).view(np.int32).ravel(); out['src'] = src.astype(A['src']['dtype']); out['f'] = np.frombuffer(np.cumsum(get('f'), axis=0, dtype=np.uint32).tobytes(), np.int32).reshape(-1, 3); out['zone'] = np.frombuffer(get('zone').tobytes(), np.int32).astype(A['zone']['dtype'])
    for k in BY_POINT: out[k] = np.frombuffer((get(k) ^ base(o, k, src)).tobytes(), np.float32).reshape(A[k]['shape'])
    for k, i in A.items(): assert sha(out[k].astype(i['dtype'])) == i['sha256'], k
    np.savez(path, **{k: out[k].astype(i['dtype']) for k, i in A.items()}); print('restored, every array identical; accepted as the corrected sculpt:', S.content(np.load(path)) == S.CONTENT)


if __name__ == '__main__': save() if sys.argv[1] == 'save' else restore(sys.argv[2], sys.argv[3])
