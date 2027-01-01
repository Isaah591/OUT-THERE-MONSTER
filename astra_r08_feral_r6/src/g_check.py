"""ASTRA R08, feral rework, sixth round: what had to stay, measured against round 5 and the monster in the game (its head at the size it has there).  The jaw has its own test: g_jaw.py.
    python g_check.py size|teeth|rods|seen|whole|body|eye|jaw      -> analysis/PART.json     (the parts are independent)"""
import json, os, pickle, subprocess, sys
import numpy as np
import scipy  # noqa: F401
from scipy import sparse as SP
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); W = ROOT + '/work/'; R3 = REPO + '/astra_r08_r3'; R2 = REPO + '/astra_r08_feral_r5/work/'; R4 = REPO + '/astra_r08_feral_r4/work/'; HEADS = 'C'; sys.path[:0] = [HERE]; sys.dont_write_bytecode = True
import fitcam as FC  # noqa: E402
import g_plan as G  # noqa: E402


def join():
    """skull, jaw and muscles as one list of points, for the measures that look at the whole head"""
    Z = [np.load(f'{W}skin_head_{k}.npz') for k in 'ULS']; n = np.cumsum([0] + [len(z['V']) for z in Z]); np.savez(W + 'skin_head_C.npz', V=np.concatenate([z['V'] for z in Z]), Q=np.concatenate([z['Q'] + i for z, i in zip(Z, n)]))


def old(mod): sys.path.append(R3 + '/src'); return __import__(mod)


def game():
    """points all over the in-game model, head already in its place and size in the game"""
    z = np.load(R3 + '/work/game_points.npz'); n = list(z['names']); P = z['P'].astype(float); h = np.isin(z['b'], [n.index('Head'), n.index('Jaw')]); P[h] = FC.head(P[h]); return P, z['b'], n, z['ends'], h


def pieces(V, Q): i = np.r_[Q[:, 0], Q[:, 1], Q[:, 2]]; j = np.r_[Q[:, 1], Q[:, 2], Q[:, 3]]; return SP.csgraph.connected_components(SP.coo_matrix((np.ones(len(i), np.int8), (i, j)), shape=(len(V),) * 2), directed=False)


def opened(Q): E = np.sort(np.stack([Q, np.roll(Q, -1, 1)], -1).reshape(-1, 2), 1); E = E[E[:, 0] != E[:, 1]]; _, n = np.unique(E[:, 0].astype(np.int64) << 32 | E[:, 1], return_counts=True); return int((n == 1).sum())


def span(P, q=.3): return np.percentile(P, 100 - q, axis=0) - np.percentile(P, q, axis=0)


def size():
    """head against body, frame, arms"""
    P, b, n, ends, h = game(); S = dict(body=np.load(W + 'skin_body.npz')['V'].astype(float), **{k: np.load(f'{W}skin_head_{k}.npz')['V'].astype(float) for k in HEADS}); a = span(P[h]); S['head'] = S['C']; o = {}; l = span(np.load(R2 + 'skin_head_C.npz')['V'].astype(float))
    o['head, metres across / front to back / high'] = dict(game=a.round(3).tolist(), last_version=l.round(3).tolist(), **{k: dict(size=span(S[k]).round(3).tolist(), share_of_the_games=(span(S[k]) / a).round(3).tolist()) for k in HEADS}); whole = lambda X: float(np.percentile(X[:, 2], 99.9) - X[:, 2].min())
    B = P[~h]; o['height without the head, metres'] = dict(game=round(whole(B), 3), new=round(whole(S['body']), 3))
    import a_limbs_ as AL
    g = dict(names=np.array(n), P=P[~h], b=b[~h], ends=ends); d, j = cKDTree(P[~h]).query(S['body'][::5], workers=-1); far = d < .22; out = AL.sizes(S['body'][::5][far], g['b'][j][far], g); o['parts, share of the game (across, front to back), middle of seven places'] = {k: [round(float(np.nanmedian(r[:, 2 + i] / r[:, i])), 2) for i in (0, 1)] for k, r in out.items() if k not in ('skull', 'neck')}
    sh = {}                                                             # widest measure over both shoulders, and the volume the outline fills in front view
    for z0, z1, nm in ((2.0, 2.45, 'shoulders'), (1.2, 1.7, 'trunk and arms'), (.0, 1.0, 'legs and arm ends')): f = lambda X: float(np.ptp(np.percentile(X[(X[:, 2] > z0) & (X[:, 2] < z1), 0], [.2, 99.8]))); sh[nm] = [round(f(B), 2), round(f(S['body']), 2)]
    o['width in metres (game, new)'] = sh; C = np.load(W + 'claws.npz')['V']; C0 = np.load(R2 + 'claws.npz')['V']; arm = {}; ST = np.load(W + 'skin_stump.npz')['V'].astype(float)
    F_ = np.load(R2 + 'skin_body.npz')['V'].astype(float)
    for s, sd, pick in (('long', 'Right', lambda X: (X[:, 0] < -.75) & (X[:, 1] < -.5)), ('short', 'Left', lambda X: (X[:, 0] > .62) & (X[:, 2] > .7))):
        j0 = ends[n.index(sd + 'UpperArm'), :3]; far = lambda X: round(float(np.linalg.norm(X - j0, axis=1).max()), 2); arm[s] = dict(game=far(P[np.isin(b, [n.index(sd + x) for x in ('LowerArm', 'Wrist', 'Hand')])]), last_version=far(C0[pick(C0)]) if pick(C0).any() else far(F_[pick(F_)]), new=far(C[pick(C)]) if pick(C).any() else far(np.concatenate([S['body'][pick(S['body'])], ST])), claw_points=int(pick(C).sum()))
    arm['long against short'] = dict(game=round(arm['long']['game'] / arm['short']['game'], 2), last_version=round(arm['long']['last_version'] / arm['short']['last_version'], 2), new=round(arm['long']['new'] / arm['short']['new'], 2))
    o['arm, shoulder joint to its farthest point, metres'] = arm; X = np.concatenate([S['body'], S['head'], C, np.load(W + 'skin_stump.npz')['V'].astype(float), *(np.load(W + f)['V'].astype(float) for f in ('rods.npz', 'hrods_C.npz', 'teeth_C.npz'))]); F = np.load(R2 + 'skin_body.npz')['V']; box = lambda P: dict(wide=round(float(np.ptp(P[:, 0])), 2), deep=round(float(np.ptp(P[:, 1])), 2), high=round(float(P[:, 2].max()), 2)); R_ = np.load(R3 + '/work/orig_skin.npz'); import glob
    o['space he needs with claws, teeth and rods, metres'] = dict(new=box(X), last_version=box(np.concatenate([np.load(f'{R2}{f}.npz')['V'].astype(float) for f in ('skin_body', 'skin_head_C', 'claws', 'rods', 'teeth_C', 'hrods_C')]))); o['space the body needs, metres'] = dict(game=box(P), new=box(np.concatenate([S['body'], S['head']])), last_version=box(F)); return o


def teeth():
    I = pickle.load(open(R3 + '/work/info.pkl', 'rb')); g = np.sort([q['L'] * FC.HEAD['scale'] for q in I['teeth']])[::-1]; o = dict(game=dict(number=len(g), middle_mm=round(np.median(g) * 1000), longest_mm=round(g[0] * 1000), over_20_cm=int((g > .2).sum()), over_25_cm=int((g > .25).sum()), over_30_cm=int((g > .3).sum())))
    for nm, W_ in (('last_version', R2), ('new', W)): T = pickle.load(open(f'{W_}teeth_C.pkl', 'rb')); n = np.sort([q['L'] for q in T])[::-1]; z = np.load(f'{W_}teeth_C.npz'); k, l = pieces(z['V'], z['Q']); E = np.load(f'{W_}eyes_C.npz')['V']; d = cKDTree(E).query(z['V'])[0]; o[nm] = dict(number=int(k), middle_mm=round(np.median(n) * 1000), shortest_mm=round(n[-1] * 1000), longest_mm=round(n[0] * 1000), over_20_cm=int((n > .2).sum()), over_25_cm=int((n > .25).sum()), over_30_cm=int((n > .3).sum()), closest_tooth_to_an_eye_mm=round(float(d.min()) * 1000, 1))
    return o


def rods():
    """free length of every rod, from its tip back to the first surface"""
    from embreex import rtcore_scene as S; from embreex.mesh_construction import TriangleMesh
    tris = lambda V, Q: V[np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])].astype(np.float32); I = pickle.load(open(R3 + '/work/info.pkl', 'rb'))['rods']; T = np.load(R3 + '/work/orig_skin.npz')['T'].astype(np.float32); body = np.load(W + 'skin_body.npz'); body = tris(body['V'], body['Q'])

    def free(T, rs):
        sc = S.EmbreeScene(); TriangleMesh(sc, T); out = []
        for a, b, r in rs:
            d = b - a; L = np.linalg.norm(d); d = d / L; x = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); x /= np.linalg.norm(x); y = np.cross(d, x); w = np.linspace(0, 2 * np.pi, 16, endpoint=False); h = np.min([np.minimum(sc.run((b + (np.cos(w)[:, None] * x + np.sin(w)[:, None] * y) * q).astype(np.float32), np.tile(-d, (16, 1)).astype(np.float32), query='DISTANCE'), L * 1.4) for q in (r * 1.25, r + .012, r + .024, r + .036)], 0); out.append(float(np.median(h)))
        return np.array(out)
    o = free(T, [(r['base'], r['base'] + r['dir'] / np.linalg.norm(r['dir']) * r['L'], r['r']) for r in I]); hd = np.array(['head' in str(r['host']).lower() or 'skull' in str(r['host']).lower() for r in I]); o = np.where(hd, o * FC.HEAD['scale'], o); at = lambda i: FC.head(I[i]['base'])[0] if hd[i] else I[i]['base']; A = np.array([at(i) for i in range(len(I))]); r = {}
    for nm in HEADS:
        z = np.load(f'{W}skin_head_{nm}.npz'); new = np.concatenate([body, tris(z['V'], z['Q'])]); i_ = pickle.load(open(f'{W}info_head_{nm}.pkl', 'rb')); c, M = i_['place']; w = lambda p: c + M @ np.array(p, float); HR = [dict(a=w(q['a']), b=w(q['b']), r=q['r']) for q in i_['rods']]; N = [*(G.RODS), *HR]; n = free(new, [(q['a'], q['b'], q['r']) for q in N]); nb = len(N) - len(HR); pair = []
        for j, (q, m) in enumerate(zip(N, n)):
            if j < nb: i = int(np.where(hd, 9, np.linalg.norm(A - q['a'], axis=1)).argmin()); pair.append(dict(rod=i, where='body', out_game_mm=round(1000 * o[i]), out_new_mm=round(1000 * m), share=round(float(m / max(o[i], 1e-6)), 2)))
            else: pair.append(dict(where='head', out_new_mm=round(1000 * m)))
        k = sum(pieces(z['V'], z['Q'])[0] for z in (np.load(W + 'rods.npz'), np.load(f'{W}hrods_{nm}.npz'))); r[nm] = dict(number=int(k), rods=pair)
    return dict(game=dict(number=len(I), in_the_head_out_mm=[round(1000 * x) for x in o[hd]]), **r, each_body_rod_has_one=len({p['rod'] for p in r['C']['rods'] if 'rod' in p}) == int((~hd).sum()))


def seen():
    """how much of what one sees of the body is open flesh: parallel rays from twelve sides, this round and the last"""
    from embreex import rtcore_scene as S; from embreex.mesh_construction import TriangleMesh; o = {}
    for nm, w in (('last_version', R2), ('new', W)):
        z = np.load(w + 'skin_body.npz'); Q = z['Q']; T = z['V'][np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])].astype(np.float32); fl = z['mat'][Q, 0].mean(1) > .5; fl = np.r_[fl, fl]; sc = S.EmbreeScene(); TriangleMesh(sc, T); hit = open_ = 0
        for a in np.arange(12) * np.pi / 6:
            d = np.array([np.sin(a), -np.cos(a), .15]); d /= np.linalg.norm(d); x = np.array([np.cos(a), np.sin(a), 0]); y = np.cross(d, x); u, v = np.meshgrid(np.arange(-1.9, 1.9, .010), np.arange(-1.9, 1.9, .010)); P = np.array([-.15, -.5, 1.4]) + d * 5 + u.reshape(-1, 1) * x + v.reshape(-1, 1) * y; i = sc.run(P.astype(np.float32), np.tile(-d, (len(P), 1)).astype(np.float32)); i = i[i >= 0]; hit += len(i); open_ += int(fl[i].sum())
        o[nm] = round(open_ / hit, 3)
    return dict(share_of_the_visible_body_that_is_open_flesh=o)


def whole():
    """nothing loose, nothing open, nothing older changed"""
    B = np.load(W + 'skin_body.npz'); tb = cKDTree(B['V']); o = dict(open_edges=dict(body=opened(B['Q'])), pieces=dict(body=int(pieces(B['V'], B['Q'])[0])), head_to_body_mm={}, attached={})
    def held(f, T):
        z = np.load(f'{W}{f}.npz'); k, l = pieces(z['V'], z['Q']); e = np.min([t.query(z['V'], workers=-1)[0] for t in T], 0); m = np.full(k, 9.); np.minimum.at(m, l, e); far_ = np.flatnonzero(m > .008); ok = ~np.isin(l, far_)
        for i in far_: m[i] = min(m[i], cKDTree(z['V'][ok]).query(z['V'][l == i])[0].min() * 4)          # a second point that grows out of a tooth is held by that tooth (2 mm at most)
        [print('loose', f, i, z['V'][l == i].mean(0).round(3), (m[i] * 1000).round(1), 'mm') for i in np.flatnonzero(m > .008)[:12]]; return dict(pieces=int(k), not_held=int((m > .008).sum()))
    z = np.load(W + 'skin_stump.npz'); o['open_edges']['stump'] = opened(z['Q']); o['pieces']['stump'] = int(pieces(z['V'], z['Q'])[0])
    for f in ('rods', 'claws', 'sinew', 'skin_stump'): o['attached'][f] = held(f, [tb, cKDTree(np.load(W + 'skin_head_C.npz')['V'])])
    for k in HEADS: z = np.load(f'{W}skin_head_{k}.npz'); t = cKDTree(z['V']); o['open_edges'][k] = opened(z['Q']); o['pieces'][k] = int(pieces(z['V'], z['Q'])[0]); d = tb.query(z['V'], workers=-1)[0]; o['head_to_body_mm'][k] = round(1000 * float(d.min()), 1); o['attached'].update({f'{f}_{k}': held(f'{f}_{k}', [tb, t]) for f in ('teeth', 'hrods')})
    for k in 'ULS': z = np.load(f'{W}skin_head_{k}.npz'); o['open_edges']['head ' + k] = opened(z['Q']); o['pieces']['head ' + k] = int(pieces(z['V'], z['Q'])[0])
    [o[x].pop('C') for x in ('open_edges', 'pieces')]
    o['lowest_point_mm'] = {f: round(1000 * float(np.load(f'{W}{f}.npz')['V'][:, 2].min()), 1) for f in ('skin_body', 'claws')}; same = lambda c, f: subprocess.run(['git', '-C', REPO, 'diff', '--quiet', c, '--', f]).returncode == 0; o['older versions unchanged'] = {f: same(c, f) for f, c in (('experimental_02', '8c4dab3'), ('experimental_01', '487f64a'), ('astra_r08_refined', '709a143'), ('astra_r08_r3', '89711e5'), ('astra_r08_feral', '5d4754b'), ('astra_r08_feral_r2', 'c134d5a'), ('astra_r08_feral_r3', '88dad44'), ('astra_r08_feral_r4', '35183e8'), ('astra_r08_feral_r5', '28aad92'))}; return o


def body():
    """the body is the file of round 5; only the stub of the neck that was hidden in the mouth is moved.  Was any of it to be seen before?"""
    from embreex import rtcore_scene as S; from embreex.mesh_construction import TriangleMesh
    o = {f: bool(np.array_equal(np.load(f'{W}{f}.npz')['V'], np.load(f'{R2}{f}.npz')['V'])) for f in ('skin_body', 'skin_stump', 'claws', 'rods', 'sinew')}; V = np.load(R2 + 'skin_body.npz')['V']; nk = np.load(W + 'neck.npz'); mv = 1000 * np.linalg.norm(nk['V'] - V[nk['i']], axis=1); m = mv > .1; P = V[nk['i'][m]].astype(np.float32); mv = mv[m]; tris = lambda z: z['V'][np.concatenate([z['Q'][:, [0, 1, 2]], z['Q'][:, [0, 2, 3]]])].astype(np.float32)
    def visible(w, heads, P):                                                     # from how many of 200 directions all round each point is in the open
        sc = S.EmbreeScene(); [TriangleMesh(sc, tris(np.load(f'{w}{f}.npz'))) for f in ('skin_body', 'teeth_C', 'hrods_C', 'rods', *heads)]; k = np.arange(200) + .5; z = 1 - 2 * k / 200; t = np.pi * (1 + 5 ** .5) * k; D = np.stack([np.cos(t) * np.sqrt(1 - z * z), np.sin(t) * np.sqrt(1 - z * z), z], 1).astype(np.float32); return np.sum([sc.run(P + d * .004, np.tile(d, (len(P), 1))) < 0 for d in D], 0)
    s = visible(R2, ('skin_head_C',), P); far = P[:, 1] < -1.02; return dict(same_file_as_round_5=o, neck_points_moved=int(m.sum()), of=len(V), moved_mm=dict(middle=round(float(np.median(mv)), 1), most=round(float(mv.max()), 1)), box=[P.min(0).round(2).tolist(), P.max(0).round(2).tolist()], seen_in_round_5_from_more_than_a_tenth_of_all_directions=int((s > 20).sum()), seen_from_none=int((s == 0).sum()))


def eye():
    """the eye against round 4's"""
    a, b = np.load(W + 'eyes_C.npz'), np.load(R4 + 'eyes_C.npz'); f = lambda p: (lambda t: t[t.index('def eye():'):].split('\ndef ')[0].split('\nPARTS')[0])(open(p).read()); E = b['V'].astype(float); n, l = pieces(b['V'], b['Q']); U = cKDTree(np.load(W + 'skin_head_U.npz')['V']); O = np.load(R4 + 'skin_head_C.npz')['V'].astype(float); so = []
    for i in range(n): c = E[l == i].mean(0); d = 1000 * U.query(O[np.linalg.norm(O - c, axis=1) < .075])[0]; so.append(dict(middle_mm=round(float(np.median(d)), 1), nineteen_of_twenty_within_mm=round(float(np.percentile(d, 95)), 1)))
    return dict(eyeballs=int(n), every_point_and_mark_identical={k: bool(np.array_equal(a[k], b[k])) for k in b.files}, material_same_code=f(HERE + '/g_build.py').strip() == f(REPO + '/astra_r08_feral_r4/src/g_build.py').strip(), skull_within_7_cm_of_the_eye_from_round_4s=so)


def jaw():
    """the sweep of g_jaw.py (work/sw_*.json) in short"""
    import glob; R = sorted(sum((json.load(open(f)) for f in glob.glob(W + 'sw_?.json')), []), key=lambda q: q['angle']); P = [k for k in R[0] if '|' in k and k.count('|') == 1 or k in ('upper_lower', 'upper_upper', 'lower_lower')]; f = lambda g, h: [h(g(q) for q in R), ]
    o = dict(angles=[q['angle'] for q in R], triangles_that_cut_at_any_angle={k: int(sum(q[k] for q in R)) for k in P}); low = lambda k: dict(mm=min(q[k] for q in R), at=min(R, key=lambda q: q[k])['angle']); o['narrowest'] = dict(upper_to_lower_teeth=low('gap_teeth_mm'), upper_teeth_to_jaw=low('gap_upper_teeth_jaw_mm'), lower_teeth_to_skull=low('gap_lower_teeth_skull_mm')); o['joint_gap_mm_right_left'] = [[min(q['joint_gap_mm'][i] for q in R), max(q['joint_gap_mm'][i] for q in R)] for i in (0, 1)]
    o['rigid_parts_change_mm_at_most'] = max(max(q['rigid_mm'].values()) for q in R); o['upper_teeth_move_mm'] = max(q['upper_moved_mm'] for q in R); o['muscle_edges_98_of_100_between'] = [min(q['muscle_edges'][2] for q in R), max(q['muscle_edges'][4] for q in R)]; o['muscle_triangles_folded_at_most'] = max(q['muscle_turned_over'] for q in R); o['neck_edges_98_of_100_between'] = [min(q['neck_edges'][2] for q in R), max(q['neck_edges'][4] for q in R)]
    o['table'] = [{k: q[k] for k in ('angle', 'upper_lower', 'gap_teeth_mm', 'gap_upper_teeth_jaw_mm', 'gap_lower_teeth_skull_mm', 'joint_gap_mm', 'muscle_edges', 'muscle_turned_over', 'neck_edges')} for q in R]; return o


if __name__ == '__main__':
    os.makedirs(ROOT + '/analysis', exist_ok=True); k = sys.argv[1]; join() if not os.path.exists(W + 'skin_head_C.npz') else None
    if k == 'size':                                                                   # the station-by-station measure of the last round, read from there, nothing written there
        import types; src = open(R3 + '/src/a_limbs.py').read(); m = types.ModuleType('a_limbs_'); m.__file__ = R3 + '/src/a_limbs.py'; exec(compile(src, m.__file__, 'exec'), m.__dict__); [m.PARTS.pop(x) for x in ('neck', 'skull')]; sys.modules['a_limbs_'] = m
    r = globals()[k](); json.dump(r, open(f'{ROOT}/analysis/{k}.json', 'w'), indent=1); print(json.dumps(r, indent=1))
