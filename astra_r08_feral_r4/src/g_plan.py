"""ASTRA R08, feral rework, fourth round: the plan of the body.  Round 2's body and round 3's neck, unchanged; new is only the end of the short arm: no hand and no claws, the forearm has been hacked through.
Metres, Z up, he faces -Y; his long arm is his right (-X)."""
import importlib.util as U, os
import numpy as np
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'astra_r08_feral_r2', 'src', 'g_plan.py')
def _load(): s = U.spec_from_file_location('plan_r2', _p); q = U.module_from_spec(s); s.loader.exec_module(q); return q
OLD = _load(); _n = _load(); A = lambda *p: np.array(p, float)
M, C, T, B, SNAP, SPINE, RODS, HRODS = _n.M, _n.C, _n.T, _n.B, _n.SNAP, _n.SPINE, _n.RODS, _n.HRODS
def _m(n, part, *pr, fas=0, tw=0.): return dict(n=n, part=part, P=A(*[q[:3] for q in pr]), R=A(*[q[3] for q in pr]), fas=fas, tw=tw)
# ---- the neck: the hump does not stop at the shoulders, it runs on into the skull.  High and swollen on his left, torn down and twisted on his right.  fas = bundles the muscle is made of, tw = how far they wind round it
NECK = [_m('neck', 'neck', (.02, -.48, 2.20, .165), (-.01, -.76, 2.27, .165), (-.04, -1.06, 2.36, .140)),
    _m('throat', 'neck', (.01, -.62, 2.00, .145), (-.02, -.88, 2.05, .145), (-.055, -1.10, 2.13, .112), (-.045, -1.19, 2.06, .064)),
    _m('trapL', 'neck', (.20, -.40, 2.43, .120), (.165, -.68, 2.50, .128), (.075, -.98, 2.535, .108), fas=7, tw=.5),
    _m('trapR', 'neck', (-.23, -.50, 2.25, .100), (-.190, -.76, 2.37, .095), (-.135, -1.00, 2.47, .085), fas=6, tw=-.6)]
MORE = [_m('mastoidL', 'neck', (.120, -.58, 1.90, .050), (.175, -.72, 2.00, .078), (.205, -.88, 2.22, .080), (.125, -1.08, 2.44, .060), fas=6, tw=.55),
    _m('scaleneL', 'neck', (.270, -.66, 2.22, .070), (.225, -.86, 2.35, .064), (.115, -1.05, 2.45, .050), fas=5, tw=-.4),
    _m('gularL', 'neck', (.060, -.62, 1.80, .045), (.095, -.76, 1.90, .064), (.125, -.94, 2.01, .062), (.100, -1.19, 2.09, .046), fas=5, tw=.3),
    _m('mastoidR', 'neck', (-.140, -.60, 1.88, .050), (-.190, -.74, 1.99, .076), (-.270, -.90, 2.17, .070), (-.235, -1.10, 2.36, .055), fas=5, tw=-.9),
    _m('scaleneR', 'neck', (-.310, -.64, 2.20, .070), (-.275, -.88, 2.24, .050), (-.190, -1.10, 2.20, .045), fas=5, tw=.8),
    _m('gularR', 'neck', (-.060, -.62, 1.80, .045), (-.095, -.77, 1.90, .062), (-.135, -.96, 1.99, .056), (-.165, -1.18, 2.08, .046), fas=5, tw=-.4)]
_i = [k for k, q in enumerate(M) if q['part'] == 'neck']; assert len(_i) == len(NECK) == 4
for k, q in zip(_i, NECK): M[k] = q
M += MORE
# strands that have come away from it: thin, slack or tight, none parallel
def _c(r, *p): return dict(P=A(*p), r=r)
STR = [_c(.011, (.185, -1.10, 2.30), (.255, -.96, 2.20), (.285, -.76, 2.17)), _c(.008, (.165, -1.12, 2.22), (.215, -.98, 2.07), (.170, -.80, 1.95)), _c(.013, (.10, -1.17, 2.07), (.120, -1.00, 1.945), (.060, -.80, 1.865)), _c(.007, (.05, -1.20, 2.03), (.060, -1.02, 1.900), (.110, -.82, 1.90)), _c(.014, (-.255, -1.12, 2.28), (-.330, -.96, 2.26), (-.360, -.74, 2.14)), _c(.008, (-.250, -1.12, 2.20), (-.315, -.98, 2.10), (-.250, -.80, 1.96)),
    _c(.011, (-.16, -1.18, 2.07), (-.170, -1.00, 1.935), (-.100, -.82, 1.870)), _c(.007, (-.265, -1.08, 2.38), (-.335, -.90, 2.33), (-.330, -.72, 2.26)), _c(.009, (-.06, -1.22, 2.02), (-.030, -1.03, 1.895), (-.060, -.82, 1.87))]
C[:21] = STR + [_c(.004, (0, -.8, 2.2), (0, -.85, 2.2), (0, -.9, 2.2))] * (21 - len(STR))               # (the same number of entries, so that every later one keeps its place)
# tears: along the nape (vertebrae have come through), and the long diagonal muscle on each side, which has burst its cover
def _t(n, d, *pr, peel=.034): return dict(n=n, d=d, P=A(*[q[:3] for q in pr]), W=A(*[q[3] for q in pr]), ribs=0, peel=peel)
T += [_t('nape', .012, (-.020, -.560, 2.540, .020), (-.045, -.740, 2.535, .040), (-.055, -.900, 2.565, .038), (-.050, -1.020, 2.600, .024)),
    _t('neckL', -.016, (.290, -.700, 2.060, .030), (.300, -.860, 2.220, .068), (.250, -1.000, 2.380, .062), (.200, -1.100, 2.440, .040), peel=.045),
    _t('throatL', -.010, (.120, -.800, 1.880, .040), (.160, -.960, 1.980, .075), (.170, -1.120, 2.120, .060), peel=.040),
    _t('neckR', .020, (-.330, -.700, 2.160, .050), (-.340, -.880, 2.240, .095), (-.290, -1.040, 2.330, .085), (-.240, -1.120, 2.300, .05), peel=.050),
    _t('throatR', .010, (-.100, -.820, 1.870, .045), (-.170, -.960, 1.980, .085), (-.190, -1.120, 2.120, .070), peel=.040)]
# vertebrae of the neck, continuing the broken row of his back: place on the nape, length, lean to the side
NAPE = [(.010, -.600, 2.520, .100, .30), (-.030, -.700, 2.505, .135, -.35), (-.045, -.795, 2.515, .115, .20), (-.055, -.885, 2.530, .145, -.15), (-.050, -.970, 2.555, .100, .40)]
# the windpipe: corrugated, half iron, pushed out to his left under the jaw
PIPE = dict(P=A((.020, -.700, 1.800), (.040, -.800, 1.835), (.050, -.940, 1.885), (.030, -1.080, 1.955), (.000, -1.210, 2.020)), R=A(.040, .044, .046, .044, .040))
# which plates of iron are left on the neck: a broken collar that climbs up from the shoulders, tiles over the left of the nape, a few shards in the bare right side
def keep(p, u):
    """p place, u a random number 0..1 per plate"""
    x, y, z = p; top = z > 2.36 + .25 * (x < -.05); collar = y > -.80
    return u < (.96 if collar and top else .80 if collar else .88 if top and x > .03 else .45 if top else .16)

# ---- the short arm: chopped off at the wrist.  c = middle of the cut, axis = where the forearm was going, face = where the cut looks: forwards, so that it is seen from the front; the underside is longer, as a blow from above leaves it
_u = lambda *v: np.array(v, float) / np.linalg.norm(v)
_k = [q['n'] for q in M].index('fistL'); M[_k] = dict(M[_k], P=A((.690, -.91, 1.31), (.687, -1.09, 1.10)), R=A(.088, .092))
STUMP = dict(c=A(.687, -1.040, 1.150), axis=_u(0, -.665, -.747), face=_u(.06, -.90, -.43))
_x = _u(*np.cross(STUMP['axis'], (0, 0, 1.))); _y = np.cross(_x, STUMP['axis'])                      # across the arm: _x to one side, _y up and forwards
STUMP['x'], STUMP['y'] = _x, _y
# the two bones of the forearm: place in the cut, thickness, how far they stand out, lean
STUMP['bones'] = [dict(at=(-.030, .018), r=(.027, .026), out=.100, lean=(-.06, .04), side=(2.4, -.6), spl=(.055, .026)), dict(at=(.032, -.028), r=(.023, .022), out=.068, lean=(.08, -.03), side=(-1.2, 1.5), spl=(.042, .020))]
# muscles round them, as in a cut through meat: angle round the arm, distance from its middle, thickness, how far its end stands out (+) or has drawn back (-)
STUMP['mus'] = [(6, .066, .030, .006), (44, .062, .032, -.008), (84, .066, .031, .012), (126, .072, .027, -.010), (166, .068, .031, .010), (208, .068, .031, -.006), (250, .066, .031, .014), (290, .068, .029, -.010), (328, .072, .026, .004), (64, .022, .026, -.016), (236, .022, .028, -.014)]
# edge of the iron round the cut: angle (0 his right, 90 up and forwards, 180 his left, 270 underneath), how far it reaches past the cut (+) or is torn back (-)
STUMP['rim'] = [(0, -.020), (20, .022), (36, -.060), (62, -.052), (80, -.098), (104, -.046), (122, -.088), (150, -.044), (170, .026), (188, -.034), (222, -.010), (246, .034), (264, -.026), (298, -.020), (320, .030), (342, -.044)]
# sinews that have been pulled out of it and hang down: angle, distance, thickness, length
STUMP['cords'] = [(232, .078, .0062, .13), (262, .060, .0045, .21), (335, .084, .0052, .10)]
for q in T:
    if q['n'] == 'endL': _c0 = STUMP['c'] + STUMP['axis'] * .078; q.update(n='cutL', d=.012, P=np.array([_c0 - STUMP['axis'] * .01, _c0, _c0 + STUMP['axis'] * .06]), W=np.array([.142, .145, .15]), peel=.052)
