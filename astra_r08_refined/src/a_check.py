"""ASTRA R08, refinement: what has been preserved, measured against the original high-detail model.    python a_check.py -> analysis/checks.json"""
import json, os, pickle, subprocess, sys
import numpy as np
from scipy import sparse as SP
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); W = ROOT + '/work/'; sys.path[:0] = [HERE, f'{REPO}/experimental_02/src']; sys.dont_write_bytecode = True


def outline(who):
    import a_view as A, bpy
    sc = A.load(who); L = {}
    for v in ('front', 'q34', 'side', 'back', 'q34r', 'back34'):
        A.shoot_mask = True; az, el, at, size, asp = A.V[v]; import math; from mathutils import Vector
        a, e = math.radians(az), math.radians(el); dr = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); at = Vector(at); eye = at + dr * 14; c = bpy.data.cameras.new('c'); c.sensor_fit = 'VERTICAL'; c.angle = 2 * math.atan(size / 28); cam = bpy.data.objects.new('cam', c); sc.collection.objects.link(cam); cam.location = eye; cam.rotation_euler = (eye - at).to_track_quat('Z', 'Y').to_euler(); sc.camera = cam; sc.render.engine = 'CYCLES'; sc.cycles.samples = 4; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 700; sc.render.resolution_percentage = 100; sc.render.use_persistent_data = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; f = f'{W}mask.{os.getpid()}.png'; sc.render.filepath = f; bpy.ops.render.render(write_still=True); from PIL import Image; L[v] = np.asarray(Image.open(f))[..., 3] > 127; os.remove(f)
    return L


def pieces(V, Q): i = np.r_[Q[:, 0], Q[:, 1], Q[:, 2]]; j = np.r_[Q[:, 1], Q[:, 2], Q[:, 3]]; return SP.csgraph.connected_components(SP.coo_matrix((np.ones(len(i), np.int8), (i, j)), shape=(len(V),) * 2), directed=False)


def edges_open(Q): E = np.sort(np.stack([Q, np.roll(Q, -1, 1)], -1).reshape(-1, 2), 1); _, n = np.unique(E[:, 0].astype(np.int64) << 32 | E[:, 1], return_counts=True); return int((n == 1).sum())


if __name__ == '__main__':
    if len(sys.argv) > 1: np.savez(f'{W}mask_{sys.argv[1]}.npz', **outline('high' if sys.argv[1] == 'high' else W + 'astra_r08_refined.blend')); sys.exit()
    P = [subprocess.Popen([sys.executable, __file__, w], stdout=subprocess.DEVNULL) for w in ('high', 'new')]; I = pickle.load(open(W + 'info.pkl', 'rb')); o = {}; [p.wait() for p in P]; a, b = np.load(W + 'mask_high.npz'), np.load(W + 'mask_new.npz'); o['outline shared with the original'] = {v: round(float((a[v] & b[v]).sum() / (a[v] | b[v]).sum()), 3) for v in a.files}
    z = np.load(W + 'teeth.npz'); n, l = pieces(z['V'], z['Q']); d = []; ln = []
    for k, s in enumerate(I['teeth']): v = z['V'][l == k]; tip = s['tip']; d.append(np.linalg.norm(v - tip, axis=1).min()); ln.append(((v - s['root']) @ s['dir']).max() / ((tip - s['root']) @ s['dir']))
    o['teeth'] = dict(number=int(n), original=len(I['teeth']), tips_moved_at_most_mm=round(max(d) * 1000, 2), length_against_original=[round(min(ln), 4), round(max(ln), 4)])
    z = np.load(W + 'rods.npz'); n, l = pieces(z['V'], z['Q']); L, th = [], []
    for k, r in enumerate(I['rods']): v = z['V'][l == k]; x = (v - r['base']) @ (r['dir'] / np.linalg.norm(r['dir'])); L.append(x.max() / r['L']); q = v[(x > .02) & (x < r['L'] - .02)] - r['base']; u = r['dir'] / np.linalg.norm(r['dir']); th.append(np.median(np.linalg.norm(q - np.outer(q @ u, u), axis=1)) / r['r'])
    o['rods'] = dict(number=int(n), original=len(I['rods']), thickness_against_original=[round(min(th), 2), round(max(th), 2)]); S = {k: np.load(f'{W}skin_{k}.npz') for k in ('body', 'head')}; G = np.load(W + 'gums.npz'); H = np.load(W + 'spine.npz'); T = cKDTree(np.concatenate([S['body']['V'], S['head']['V'], G['V'], H['V']])); far = {}; P_ = []
    for f in ('teeth', 'rods', 'spine', 'shards', 'sinew', 'cable'): z = np.load(f'{W}{f}.npz'); n, l = pieces(z['V'], z['Q']); e = T.query(z['V'], workers=-1)[0]; m = np.full(n, 9.); np.minimum.at(m, l, e); P_.append([f, z['V'], l, m]); far[f] = dict(pieces=int(n), held_by_the_body=int((m <= .007).sum()))
    for _ in range(4):                                       # a fibre may also hold on to a sinew that is itself held
        ok = cKDTree(np.concatenate([v[(m <= .007)[l]] for _, v, l, m in P_]))
        for q in P_:
            bad = (q[3] > .007)[q[2]]
            if bad.any(): e = ok.query(q[1][bad], workers=-1)[0]; m = np.full(len(q[3]), 9.); np.minimum.at(m, q[2][bad], e); q[3] = np.where(m <= .005, .007, q[3])
    for f, v, l, m in P_: far[f]['loose'] = int((m > .007).sum()); [print('loose', f, v[l == i].mean(0).round(3), (l == i).sum()) for i in np.flatnonzero(m > .007)[:12]]
    o['attached'] = far; o['open edges in the skin'] = {k: edges_open(s['Q']) for k, s in S.items()}; o['skin pieces'] = {k: int(pieces(s['V'], s['Q'])[0]) for k, s in S.items()}; o['original folder unchanged'] = subprocess.run(['git', '-C', REPO, 'diff', '--quiet', '8c4dab3', '--', 'experimental_02']).returncode == 0 and not subprocess.run(['git', '-C', REPO, 'status', '--porcelain', 'experimental_02'], capture_output=True, text=True).stdout.strip(); os.makedirs(ROOT + '/analysis', exist_ok=True); json.dump(o, open(ROOT + '/analysis/checks.json', 'w'), indent=1); print(json.dumps(o, indent=1))
