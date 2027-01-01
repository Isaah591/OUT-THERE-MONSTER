"""ASTRA R08, feral rework, second round: the head of the monster in the game, taken apart into what it was built from (experimental_02/src/head.py, only read).
    python g_orig.py      -> work/orig_head.pkl: blocks, slabs, strands, gums, all 67 teeth, throat, eye places.  Coordinates are the original's; fitcam.head brings them to their place and size in the game."""
import os, pickle, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT); sys.path[:0] = [HERE, f'{REPO}/experimental_02/src']; sys.dont_write_bytecode = True
import body, head as HD  # noqa: E402,E401
sys.path.append(f'{REPO}/astra_r08_r3/src'); from f_form import original, wounds  # noqa: E402


if __name__ == '__main__':
    m = original(); P = {}
    for p in m.parts:
        if p['group'] != 'head': continue
        co = p['coarse']; V, F, kind = co.arrays(), [list(f) for f in co.F], list(co.kind)
        if hasattr(co, 'src') and p['name'] not in ('skull', 'jaw'): k = len(co.src[1]); F += [[i + k for i in f][::-1] for f in F[:len(co.src[0])]]      # the slabs have no underside of their own
        P[p['name']] = dict(V=np.array(V, float), F=F, kind=kind, wounds=wounds(p))
    r = P.pop('socket_rims'); s = P['skull']; k = len(s['V']); s['V'] = np.concatenate([s['V'], r['V']]); s['F'] += [[i + k for i in f] for f in r['F']]
    gum, mus = m.bucket('head_gums', 'gum', smooth=True), None; C = []
    for c in HD.CORDS: C.append(dict(P=np.array(c['P'], float), R=np.broadcast_to(np.array(c['R'], float), (len(c['P']),)).copy(), flat=c['flat'], hint=c['hint'], gum=c['bucket'] is gum))
    T = [{a: t[a] for a in ('root', 'dir', 'L', 'r', 'bd', 'bend', 'jaw', 'tip')} for t in m.info['teeth']]; E = [dict(c=HD.Hw(x, HD.PUPIL_DEPTH, h)) for x, h in HD.PUPILS]
    rods = [dict(a=np.array(q['base'], float), d=np.array(q['dir'], float), L=q['L'], r=q['r']) for q in m.info['rods'] if q['host'] == 'skull']; u = np.linspace(0, 1, 60)
    pickle.dump(dict(parts=P, cords=C, teeth=T, eyes=E, rods=rods, throat=np.array(m.info['throat_sheet'], float), rim=np.array([HD.rim_point(x)[0] for x in u]), colx=HD.COLX, lip=HD.LIP, origin=HD.HEAD['origin'], frame=np.array(HD.frame()) / HD.HEAD['scale'] ** 2, neck_end=m.info['neck_end']), open(ROOT + '/work/orig_head.pkl', 'wb'))
    print('parts', len(P), 'cords', len(C), 'gum', sum(c['gum'] for c in C), 'teeth', len(T)); [print(n, len(q['V']), [(w['c'].round(2).tolist(), round(w['L'], 3), round(w['W'], 3)) for w in q['wounds']]) for n, q in P.items()]; print([e['c'].round(3) for e in E], [(r['a'].round(3), r['L']) for r in rods]); [print('gum' if c['gum'] else 'mus', len(c['P']), c['R'].mean().round(4), c['flat'], c['P'][0].round(2), c['P'][-1].round(2)) for c in C]
