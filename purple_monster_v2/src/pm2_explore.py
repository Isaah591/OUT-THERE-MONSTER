"""Three rough clay body plans, tested before the design was chosen.   python pm2_explore.py A|B|C OUT.npz [voxel]"""
import sys
import numpy as np
from pm2_sdf import *


def plan_a():
    """THE SWING: two great arms and one fused hind leg; the head hangs upside down, its mouth above its eyes"""
    c = Clay(); eyes = []
    # trunk: deep rib cage, high withers, falling away to a narrow loin
    c.add(Tube([(0, .98, 1.06, .15), (0, .74, 1.24, .165), (0, .42, 1.44, .235), (0, .10, 1.58, .30), (0, -.16, 1.62, .27)]), .05)
    c.add(Ell((0, .10, 1.40), (.27, .40, .27), rot(x=-16)), .10)
    c.add(Tube([(0, .60, 1.40, .07), (0, .22, 1.78, .09), (0, -.06, 1.90, .10), (0, -.32, 1.78, .09)]), .14)
    c.add(Ell((.19, .02, 1.74), (.15, .27, .13), rot(x=14, y=28)), .07, True)      # shoulder blades
    # neck hangs forward and down
    c.add(Tube([(0, -.10, 1.62, .25), (0, -.36, 1.58, .21), (0, -.56, 1.40, .175), (0, -.60, 1.22, .16)]), .09)
    # head: chin on top, crown at the bottom
    c.add(Ell((0, -.62, .98), (.175, .205, .27), rot(x=-8)), .06)
    c.add(Ell((0, -.76, 1.13), (.165, .17, .10), rot(x=20)), .07)
    c.add(Ell((.13, -.66, 1.10), (.075, .13, .13)), .05, True)
    c.cut(Tube([(-.17, -.74, 1.05, .020), (-.10, -.89, 1.09, .026), (0, -.94, 1.10, .028), (.10, -.89, 1.09, .026), (.17, -.74, 1.05, .020)]), .015)
    for p, r in (((0, -.80, .84), .072), ((.115, -.77, .965), .052), ((-.115, -.77, .965), .052)):
        c.cut(Ell(p, (r * 1.12,) * 3), .03); eyes.append((np.array(p) + (0, .012, 0), r))
    # arms: pillars that carry it
    sh, el, wr, kn = (.40, -.06, 1.56), (.57, .10, .98), (.50, -.10, .34), (.50, -.17, .15)
    c.add(Tube([(*sh, .165), (.50, .02, 1.28, .135), (*el, .105)]), .08, True)
    c.add(Ell((.45, -.05, 1.52), (.15, .17, .22), rot(y=-14)), .05, True)
    c.add(Ell((.53, .12, 1.24), (.095, .10, .24), rot(x=-6, y=-10)), .035, True)
    c.add(Tube([(*el, .10), (.56, .03, .78, .115), (.52, -.05, .55, .085), (*wr, .068), (*kn, .078)]), .05, True)
    for dx, dy, r in ((-.10, -.20, .036), (.0, -.27, .042), (.11, -.20, .036)):
        c.add(Tube([(.50 + dx * .4, -.16, .15, .05), (.50 + dx * .9, -.16 + dy * .5, .12, r * 1.1), (.50 + dx * 1.3, -.16 + dy, .035, r * .7)]), .03, True)
    # one hind limb: two legs grown together
    c.add(Tube([(.075, .92, 1.08, .165), (.095, .74, .84, .150), (.075, .60, .62, .105)]), .05, True)
    c.add(Tube([(.070, .60, .62, .10), (.070, .80, .44, .092), (.065, .98, .26, .062), (.070, .96, .12, .066)]), .04, True)
    for ax, ay in ((.10, -.30), (.24, -.22), (.30, -.04)):
        c.add(Tube([(.07, .94, .10, .062), (.07 + ax * .55, .94 + ay * .55, .085, .05), (.07 + ax, .94 + ay, .03, .028)]), .035, True)
    return c, eyes


def plan_b():
    """THE BOOK: a long, low runner; the head is split upright and opens sideways, the eyes stacked in the split"""
    c = Clay(); eyes = []
    c.add(Tube([(0, 1.15, .82, .15), (0, .80, .98, .19), (0, .35, 1.02, .25), (0, -.10, 1.08, .29), (0, -.42, 1.12, .24)]), .05)
    c.add(Ell((.20, -.10, 1.18), (.16, .27, .15), rot(y=25)), .07, True)
    c.add(Tube([(0, -.35, 1.12, .23), (0, -.66, 1.18, .19), (0, -.90, 1.20, .17)]), .08)
    c.add(Ell((.085, -1.06, 1.18), (.085, .25, .33), rot(x=10, z=9)), .02, True)
    c.add(Ell((.10, -.93, 1.20), (.09, .15, .22)), .05, True)
    c.cut(Ell((0, -1.28, 1.14), (.035, .22, .33)), .02)
    for p, r in (((0, -1.06, 1.36), .060), ((0, -1.10, 1.19), .070), ((0, -1.06, 1.01), .055)):
        eyes.append((np.array(p), r))
    for a in (((.30, -.20, 1.08, .16), (.58, -.02, .92, .115), (.66, .04, .70, .095)), ((.66, .04, .70, .09), (.64, -.12, .42, .085), (.60, -.26, .12, .06)),
              ((.17, 1.05, .82, .17), (.42, .84, .66, .135), (.46, .76, .56, .10)), ((.46, .76, .56, .09), (.42, 1.02, .36, .075), (.40, 1.08, .10, .055))):
        c.add(Tube(a), .06, True)
    for x, y in ((.60, -.26), (.40, 1.08)):
        for dx, dy in ((-.10, -.16), (.02, -.22), (.13, -.15)): c.add(line((x, y, .09), (x + dx, y + dy, .03), .05, .024), .03, True)
    return c, eyes


def plan_c():
    """THE COLLAR: a head that is only a mouth; the eyes have moved into the shoulders and the throat"""
    c = Clay(); eyes = []
    c.add(Tube([(0, .38, 1.02, .19), (0, .28, 1.30, .20), (0, .06, 1.58, .27), (0, -.16, 1.74, .27)]), .06)
    c.add(Ell((.22, -.08, 1.80), (.19, .22, .17), rot(y=22)), .07, True)
    c.add(Tube([(0, -.10, 1.84, .22), (0, -.36, 2.02, .15), (0, -.62, 2.00, .125), (0, -.84, 1.84, .13)]), .08)
    c.cut(Tube([(0, -.72, 1.93, .05), (0, -.86, 1.82, .09), (0, -1.0, 1.72, .12)]), .02)
    for p, r in (((0, -.40, 1.64), .115), ((.30, -.27, 1.80), .095), ((-.30, -.27, 1.80), .095)):
        c.cut(Ell(p, (r * 1.1,) * 3), .04); eyes.append((np.array(p) + (0, .02, 0), r))
    c.add(Tube([(.38, -.04, 1.78, .15), (.56, .04, 1.40, .115), (.60, .06, 1.20, .10)]), .06, True)
    c.add(Tube([(.60, .06, 1.20, .10), (.60, -.08, .96, .10), (.56, -.26, .66, .06)]), .05, True)
    for dx, dy in ((-.09, -.10), (0, -.13), (.09, -.08)): c.add(Tube([(.56, -.26, .66, .05), (.56 + dx, -.28 + dy, .52, .034), (.56 + dx * .7, -.26 + dy * .6, .34, .016)]), .03, True)
    c.add(Tube([(.14, .38, 1.00, .17), (.22, .12, .72, .135), (.24, .02, .58, .10)]), .06, True)
    c.add(Tube([(.24, .02, .58, .095), (.25, .24, .38, .08), (.26, .32, .16, .06)]), .05, True)
    for dx, dy in ((-.08, -.24), (.03, -.30), (.14, -.22)): c.add(line((.26, .30, .11), (.26 + dx, .30 + dy, .03), .06, .026), .03, True)
    return c, eyes


if __name__ == '__main__':
    k, out = sys.argv[1:3]; h = float(sys.argv[3]) if len(sys.argv) > 3 else .010
    c, eyes = dict(A=plan_a, B=plan_b, C=plan_c)[k]()
    D, lo = c.field(h); v, f = mesh(D, lo, h)
    np.savez(out, v=v.astype(np.float32), f=f.astype(np.int32), eyes=np.array([(*p, r) for p, r in eyes], np.float32))
    print(k, D.shape, len(f), v.min(0).round(2), v.max(0).round(2))
