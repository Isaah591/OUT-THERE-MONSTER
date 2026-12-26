"""The original heavy body with a better construction inside its own outline (tools: pm5_refine_base.py).

    python pm5_refine.py          s_dread -> s_x_refine: the same points, the same tears, plates and colours, shifted by a centimetre or two

Study of the original: the chest hide ends in an open rim over a pleated tube; the hips are a square box; the seat is a ball with a hard crease below it; the arms stand like sleeves beside the chest; the legs have no knee and no calf.
Each group below puts one of these right. Lines are drawn as seen: F front, B back as (x, z); R its right, L its left side as (y, z); then half width and height in metres.
"""
import sys
import numpy as np
from scipy.spatial import cKDTree
import pm5_refine_base as R
from pm5_shape import step
bell = lambda x, c, w: np.exp(-((x - c) / w) ** 2)
T, H = (0,), (0, 3, 4)


def fill(rows, w, h): return [(a, b, w * k, h * k) for (a, b), k in zip(rows, (.75, 1, .75) if len(rows) == 3 else np.interp(np.linspace(0, 1, len(rows)), (0, .35, .65, 1), (.75, 1, 1, .75)))]


def torso(s):
    # collar bones run to the shoulder; a hollow under each; breast muscles as thin fans into the arm, the left one wasted
    s.bone('F', [(-.17, 2.075, .015, .012), (-.25, 2.11, .016, .015), (-.34, 2.145, .018, .012)], (0, 1)); s.bone('F', [(.19, 2.04, .014, .011), (.26, 2.08, .015, .014), (.34, 2.11, .017, .011)], (0, 2)); s.rift('F', [(-.19, 2.03, .024, .007), (-.30, 2.075, .024, .010)], (0, 1)); s.rift('F', [(.20, 1.99, .022, .007), (.30, 2.035, .022, .010)], (0, 2))
    s.mass('F', [(-.04, 1.80, .07, .008), (-.15, 1.86, .09, .014), (-.26, 1.93, .072, .015), (-.36, 1.97, .045, .012)], (0, 1)); s.edge('F', [(-.10, 1.725, .018, .003), (-.18, 1.765, .019, .009), (-.26, 1.845, .019, .012), (-.34, 1.935, .017, .010)], (0, 1), side=-1)
    s.mass('F', [(.05, 1.80, .06, .006), (.15, 1.84, .075, .010), (.24, 1.91, .062, .012), (.33, 1.95, .04, .010)], (0, 2)); s.edge('F', [(.12, 1.775, .017, .003), (.17, 1.805, .018, .007), (.235, 1.86, .018, .010), (.31, 1.93, .016, .008)], (0, 2))
    s.bone('F', [(.0, 1.86, .020, .007), (.004, 1.78, .020, .009), (.004, 1.71, .017, .007)], T); s.mass('F', [(.0, 1.70, .05, -.006), (.0, 1.63, .075, -.010), (.0, 1.56, .07, -.004)], T, e=.35)
    # arch of the ribs over the open waist, ribs on both flanks
    s.bone('F', [(-.025, 1.71, .016, .006), (-.085, 1.635, .018, .010), (-.165, 1.575, .018, .011), (-.22, 1.56, .015, .006)], T); s.bone('F', [(.03, 1.70, .015, .005), (.08, 1.625, .017, .009), (.15, 1.565, .017, .010), (.20, 1.55, .014, .005)], T)
    for k, (b, f, h) in enumerate(((1.93, 1.80, .005), (1.86, 1.725, .008), (1.785, 1.655, .008), (1.715, 1.595, .006))): s.bone('R', [(.25, b, .015, h * .4), (.12, b - .045, .016, h * .8), (-.04, f + .025, .015, h), (-.14, f, .013, h * .7)], T)
    for k, (b, f, h) in enumerate(((1.895, 1.765, .004), (1.835, 1.715, .007), (1.755, 1.63, .007), (1.69, 1.58, .005))): s.bone('L', [(.25, b, .015, h * .4), (.12, b - .040, .016, h * .8), (-.04, f + .025, .016, h * .7), (-.14, f, .014, h * .4)], T)
    # waist: no tube. Two flat cords in front, slanting sheets from the ribs to the hip bones on the flanks
    s.rift('F', [(.0, 1.64, .011, .007), (.004, 1.55, .012, .009), (.0, 1.47, .011, .006)], T)
    for x in (-1, 1): s.mass('F', [(x * .055, 1.65, .038, .007), (x * .055, 1.56, .040, .009), (x * .05, 1.46, .036, .006)], T); s.mass('F', [(x * .19, 1.63, .036, .008), (x * .165, 1.55, .038, .011), (x * .13, 1.46, .032, .007)], T); s.rift('F', [(x * .125, 1.64, .011, .006), (x * .11, 1.55, .012, .009), (x * .09, 1.47, .010, .005)], T)
    s.mass('R', [(.03, 1.66, .05, .007), (.03, 1.57, .05, .010), (.03, 1.48, .05, .006)], T); s.mass('L', [(.03, 1.66, .05, .007), (.03, 1.57, .05, .010), (.03, 1.48, .05, .006)], T)


def back(s):
    s.rift('B', [(.0, 2.10, .014, .005), (.004, 1.94, .016, .011), (.006, 1.77, .017, .012), (.0, 1.61, .015, .011), (-.004, 1.47, .013, .006)], T)
    for x in (-1, 1): s.mass('B', [(x * .05, 1.92, .034, .005), (x * .054, 1.76, .042, .011), (x * .054, 1.61, .042, .014), (x * .052, 1.46, .036, .008)], T); s.rift('B', [(x * .105, 1.70, .011, .005), (x * .108, 1.61, .013, .011), (x * .10, 1.50, .011, .006)], T)
    for i, z in enumerate(np.arange(1.52, 2.0, .047)): s.knob('B', (.005 * np.sin(z * 9), z), T, (.017, .03, .017), .009 if z < 1.70 else .006)          # spine
    # shoulder blades with their ridge, and the muscles that run from them into the arm
    s.edge('B', [(-.085, 2.05, .013, .009), (-.10, 1.93, .015, .013), (-.14, 1.825, .014, .010)], T); s.edge('B', [(.09, 2.03, .013, .009), (.105, 1.915, .015, .012), (.14, 1.815, .014, .009)], T, side=-1)
    s.bone('B', [(-.09, 2.015, .014, .010), (-.20, 2.065, .020, .011), (-.33, 2.13, .022, .008)], (0, 1)); s.bone('B', [(.095, 2.0, .014, .009), (.20, 2.045, .020, .010), (.32, 2.10, .022, .007)], (0, 2))
    s.mass('B', [(-.14, 1.94, .05, .008), (-.24, 1.965, .058, .011), (-.33, 1.96, .052, .010), (-.42, 1.92, .036, .007)], (0, 1)); s.mass('B', [(.145, 1.925, .048, .008), (.235, 1.945, .054, .010), (.32, 1.94, .048, .009), (.40, 1.90, .034, .006)], (0, 2))
    s.mass('B', [(-.15, 1.80, .036, .006), (-.24, 1.85, .044, .010), (-.33, 1.875, .038, .007)], (0, 1)); s.mass('B', [(.155, 1.79, .034, .006), (.235, 1.835, .040, .009), (.32, 1.86, .036, .006)], (0, 2)); s.rift('B', [(-.17, 1.865, .014, .004), (-.25, 1.905, .016, .007), (-.32, 1.925, .014, .003)], (0, 1)); s.rift('B', [(.17, 1.85, .014, .003), (.24, 1.89, .015, .006), (.31, 1.91, .014, .003)], (0, 2))
    s.mass('B', [(-.25, 1.80, .046, .008), (-.21, 1.71, .052, .010), (-.14, 1.61, .036, .006)], T); s.mass('B', [(.24, 1.79, .044, .008), (.20, 1.70, .048, .009), (.14, 1.61, .034, .006)], T)


def arm(s, i, sd, X, Y, g):
    """X: x of the arm at heights 2.0, 1.85, 1.7, 1.55, 1.42, 1.3 from the front; Y: the same from the side"""
    zs = (1.30, 1.42, 1.55, 1.70, 1.85, 2.0); x, y = (lambda z: np.interp(z, zs, X[::-1])), (lambda z: np.interp(z, zs, Y[::-1])); side = 'R' if sd < 0 else 'L'; P = (i,); L = lambda rows, w, h, f: fill([(f(z) + o, z) for o, z in rows], w, h * g)
    s.mass(side, L([(0, 2.12), (.005, 1.97), (0, 1.79)], .095, .008, y), P, e=.5); s.rift('F', L([(-sd * .080, 2.03), (-sd * .035, 1.90), (sd * .020, 1.77)], .017, .016, x), P); s.rift('B', L([(-sd * .075, 2.02), (-sd * .030, 1.90), (sd * .020, 1.77)], .017, .016, x), P)          # shoulder: ends in a point halfway down the arm
    s.mass('F', L([(-sd * .02, 1.85), (0, 1.71), (sd * .005, 1.57)], .058, .012, x), P, e=.5); s.mass('B', L([(-sd * .02, 1.88), (0, 1.71), (0, 1.55)], .060, .012, x), P, e=.5); s.rift(side, L([(0, 1.80), (0, 1.67), (.01, 1.54)], .015, .013, y), P)
    s.knob('B', (x(1.47), 1.47), P, .075, .010 * g); s.rift('F', L([(-sd * .05, 1.53), (0, 1.50), (sd * .05, 1.51)], .018, .010, x), P)          # point and bend of the elbow
    s.mass(side, L([(.0, 1.49), (-.01, 1.39), (-.02, 1.25)], .060, .009, y), P, e=.5); s.mass('F', L([(-sd * .02, 1.49), (-sd * .01, 1.39), (0, 1.25)], .054, .008, x), P, e=.5)


def pelvis(s):
    # hip bones: a crest that slopes round to the back instead of a square shelf; the groin runs from it to the middle
    s.bone('F', [(-.245, 1.415, .020, .004), (-.205, 1.390, .020, .009), (-.160, 1.340, .017, .006)], H); s.bone('F', [(.200, 1.405, .019, .004), (.170, 1.375, .019, .008), (.130, 1.325, .016, .005)], H)
    s.bone('R', [(-.02, 1.400, .020, .004), (.08, 1.430, .022, .007), (.19, 1.420, .022, .007), (.28, 1.385, .018, .004)], H); s.bone('L', [(-.02, 1.385, .020, .004), (.08, 1.415, .022, .006), (.19, 1.405, .022, .006), (.28, 1.370, .018, .004)], H)
    s.rift('F', [(-.200, 1.365, .016, .008), (-.140, 1.27, .018, .014), (-.080, 1.17, .015, .010)], H); s.rift('F', [(.165, 1.350, .016, .008), (.120, 1.265, .017, .013), (.070, 1.17, .015, .010)], H); s.mass('F', [(-.005, 1.43, .07, -.005), (-.005, 1.33, .075, -.008), (.0, 1.24, .05, -.005)], H, e=.4); s.rift('F', [(-.075, 1.24, .014, .003), (-.045, 1.17, .015, .008), (-.015, 1.11, .013, .005)], T); s.rift('F', [(.07, 1.24, .014, .003), (.04, 1.17, .015, .007), (.012, 1.11, .013, .005)], T)
    # tail bone: a flat wedge between two bone points
    s.mass('B', [(.0, 1.455, .050, -.007), (.0, 1.35, .036, -.011), (.0, 1.26, .022, -.007)], T); s.knob('B', (-.072, 1.440), T, .032, .011); s.knob('B', (.070, 1.430), T, .032, .010)
    for x, dz, P in ((-1, 0, (0, 3)), (1, -.012, (0, 4))):
        q = lambda rows: [(x * a, z + dz, w, h) for a, z, w, h in rows]
        s.mass('B', q([(.120, 1.34, .040, .001), (.180, 1.25, .056, .005), (.240, 1.15, .062, .012), (.285, 1.03, .044, .009)]), P)          # seat: a slab that slants from the tail bone into the outside of the thigh
        s.rift('B', q([(.045, 1.27, .013, .006), (.105, 1.19, .016, .011), (.185, 1.09, .015, .011), (.245, 1.00, .013, .006)]), P); side = 'R' if x < 0 else 'L'
        s.mass(side, [(.10, 1.42 + dz, .050, .006), (.07, 1.34 + dz, .062, .007), (.05, 1.23 + dz, .042, .005)], P, e=.5); s.rift(side, [(.205, 1.38 + dz, .020, .006), (.165, 1.28 + dz, .024, .013), (.125, 1.17 + dz, .020, .008)], P); s.knob(side, (.045, 1.205 + dz), P, .075, .006)          # upper hip muscle, hollow behind the joint, head of the thigh bone


def leg(s, i, sd, C, Cb, g):
    """C: middle of the leg at heights 1.1, .95, .8, .7, .6, .5, .4, .3, .2 from the front; Cb from the back"""
    zs = (.2, .3, .4, .5, .6, .7, .8, .95, 1.1); c, b = (lambda z: np.interp(z, zs, C[::-1])), (lambda z: np.interp(z, zs, Cb[::-1])); P = (i, 0) ; side = 'R' if sd < 0 else 'L'; L = lambda rows, w, h, f=c: fill([(f(z) + sd * o, z) for o, z in rows], w, h * g)
    # thigh: long muscle in front, a drop above the inside of the knee, furrows either side
    s.mass('F', L([(-.02, 1.24), (.0, 1.04), (.0, .81)], .066, .0115), P, e=.6); s.rift('F', L([(.062, 1.10), (.068, .95), (.062, .81)], .015, .015), P); s.rift('F', L([(-.052, 1.10), (-.062, .97), (-.050, .85)], .015, .015), P); s.mass('F', L([(-.070, .95), (-.068, .82), (-.045, .72)], .050, .015), P, e=.5); s.mass('F', L([(.085, 1.08), (.090, .92), (.080, .77)], .048, .011), P, e=.5)
    s.rift('F', L([(-.050 if sd < 0 else .03, 1.30), (-.010, 1.17), (-.050, 1.02), (-.082, .86)], .017, .012), P)
    # knee: cap, hollows beside it, tendon to the shin bone
    s.knob('F', (c(.705), .705), P, (.074, .12, .080), .0165 * g, bare=.35); s.rift('F', L([(.060, .80), (.076, .71), (.050, .620)], .024, .021), P); s.rift('F', L([(-.060, .785), (-.074, .70), (-.048, .615)], .024, .021), P); s.bone('F', L([(.0, .675), (.0, .61), (.002, .55)], .020, .010), P); s.rift('F', L([(-.050, .635), (.0, .618), (.050, .640)], .018, .012), P); s.bone('F', L([(.0, .57), (.004, .45), (.012, .31)], .019, .014), P, e=.4); s.mass('F', L([(.060, .59), (.062, .48), (.050, .37)], .038, .008), P)
    # back: two tendons frame the hollow of the knee, calf in two unequal heads, heel cord
    s.bone('B', L([(-.045, 1.0), (-.062, .86), (-.074, .73)], .021, .015, b), P); s.bone('B', L([(.050, 1.0), (.064, .86), (.074, .73)], .021, .015, b), P); s.mass('B', L([(.0, .85), (.0, .745), (.0, .665)], .046, -.019, b), P)
    s.mass('B', L([(-.040, .66), (-.052, .55), (-.022, .37)], .076, .017, b), P, e=.5); s.mass('B', L([(.050, .69), (.066, .59), (.050, .47)], .058, .013, b), P, e=.5); s.rift('B', L([(.018, .62), (.024, .53), (.036, .43)], .016, .012, b), P); s.bone('B', L([(.006, .40), (.006, .28), (.006, .16)], .024, .012, b), P); s.rift('B', L([(-.056, .37), (-.052, .275), (-.050, .18)], .018, .010, b), P); s.rift('B', L([(.062, .37), (.058, .275), (.056, .18)], .018, .010, b), P)
    s.rift(side, [(.045, 1.10, .013, .006), (.040, .95, .014, .010), (.030, .80, .013, .007)], P); s.knob(side, (.045, .215), P, .045, .005 * g)


def form(s):
    """the few places where the form itself is put right: small, and each rise has its fall beside it"""
    z, x, y = s.sm[:, 2], s.sm[:, 0], s.sm[:, 1]; t = s.part == 0; hide = 1 - s.core; add = np.zeros(len(z)); out = step(np.abs(s.n[:, 0]), .35, .85)
    add += t * hide * -.016 * bell(z, 1.60, .05) + t * s.core * .010 * bell(z, 1.555, .05)          # the rim of the chest hide draws in to the body, the body comes to meet it
    hip = np.isin(s.part, H); add += hip * hide * -.042 * step(z, 1.33, 1.47) * (1 - step(z, 1.50, 1.545)) * step(np.abs(x + .005), .10, .24) + hip * .015 * bell(z, 1.315, .060) * out          # corners of the box: now one slope from the waist to the outside of the thigh
    lg = np.isin(s.part, (3, 4)); add += lg * (.003 * bell(z, .99, .10) + .007 * bell(z, .745, .035) * step(-s.n[:, 1], -.2, .5) - (.005 + .013 * step(np.abs(s.n[:, 0]), .45, .85)) * bell(z, .635, .040) + .009 * bell(z, .50, .060) * step(s.n[:, 1], -.75, .3) + .007 * bell(z, .745, .04) * step(np.abs(s.n[:, 0]), .45, .85) - .006 * bell(z, .285, .065))
    for a in (1, 2):                    # the gap between chest, shoulder blade and arm
        i, j = np.flatnonzero(t & (z > 1.80)), np.flatnonzero((s.part == a) & (z > 1.80)); w = bell(z, 1.97, .11)
        for p, q in ((i, j), (j, i)): e = cKDTree(s.sm[q]).query(s.sm[p], workers=4, distance_upper_bound=.08)[0]; add[p] += .015 * (1 - step(np.minimum(e, 1), .012, .07)) * w[p]
    s.g += (s.n * add[:, None]); s.grab((.0, .20, 1.545), (.22, .14, .085), (0, .034, 0), T)          # small of the back: comes to meet the pelvis
    s.grab((.0, .08, 1.075), (.13, .24, .075), (0, 0, .034), T)          # the blunt block between the legs becomes a wedge
    Q = (0, 3, 4); s.grab((.0, .33, 1.42), (.36, .20, .14), (0, -.050, -.006), Q); s.grab((.0, .36, 1.275), (.38, .17, .13), (0, -.050, 0), Q)          # the ball of the seat goes flat on top
    for a, dx, P in ((-1, 0, (0, 3)), (1, -.01, (0, 4))): s.grab((a * .18 + dx, .21, 1.085), (.18, .19, .135), (0, .062, 0), P)          # and the crease below it fills, so it runs down into the thigh


def calm(s):
    for v, p, r, h, P in (('F', (-.08, 1.75), .30, .50, T), ('B', (0, 1.86), .34, .55, T), ('B', (0, 1.33), .26, .50, H), ('F', (0, 1.33), .28, .40, H), ('R', (.0, 1.90), .30, .55, (1,)), ('L', (-.03, 1.89), .30, .55, (2,)), ('F', (-.27, .74), .36, .75, (3,)), ('F', (.24, .74), .36, .75, (4,)), ('B', (-.29, .65), .36, .75, (3,)), ('B', (.23, .65), .36, .75, (4,))): s.calm(v, p, P, r, h)


def refine():
    s = R.Body(); torso(s); back(s); pelvis(s); arm(s, 1, -1, (-.45, -.44, -.485, -.56, -.625, -.63), (.0, .0, .0, -.01, -.10, -.22), 1.0); arm(s, 2, 1, (.40, .41, .45, .52, .575, .60), (-.02, -.03, -.07, -.13, -.20, -.30), .92)
    leg(s, 3, -1, (-.215, -.215, -.250, -.285, -.310, -.345, -.370, -.390, -.41), (-.235, -.235, -.255, -.285, -.315, -.335, -.350, -.365, -.375), 1.0); leg(s, 4, 1, (.215, .240, .240, .238, .234, .238, .250, .280, .30), (.225, .240, .240, .238, .234, .236, .245, .270, .285), .92); form(s); calm(s); return s


def write(s, name='s_x_refine', **k):
    v, q = s.finish(**k); o = dict(np.load(f'{R.W}/s_dread.npz')); still = s.free == 0; v[still] = o['v'][still]; sink = ((v - o['v']) * s.n).sum(1) / .030; c = o['c'] * (1 - s.free * (.28 * np.clip(s.cleft, 0, 1) + .16 * np.clip(-sink, 0, 1) - .07 * np.clip(sink, 0, 1)))[:, None]; v = v.astype(np.float32); n = R.normals(v.astype(float), s.f); n[still] = o['n'][still]; o.update(v=v, n=n.astype(np.float32), c=c.astype(np.float32)); np.savez(f'{R.W}/{name}.npz', **o); return v, q


if __name__ == '__main__': s = refine(); v, q = write(s); d = np.linalg.norm(q, axis=1) * 1000; print('moved mm: middle', np.median(d[s.free > 0]).round(1), '95 %', np.quantile(d[s.free > 0], .95).round(1), 'most', d.max().round(1), '; points that did not move', f'{(d == 0).mean():.0%}')
