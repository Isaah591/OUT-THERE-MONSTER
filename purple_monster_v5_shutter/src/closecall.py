"""Purple Monster V5: the shutter close call, as controls over time.  Two endings, 179 frames each, 60 a second.

The shutter is NOT animated here: its height on every frame is read from the approved Green Stalker close call (ShutterHeights.lua), so the door does
exactly the same thing at exactly the same moments.  Only the monster is new.

safe (A, the player wins)    his claw is torn off the edge and the shutter slams shut
fail (B, the monster wins)   the second claw hooks on and he throws it open

Both are the same, frame by frame, up to SPLIT.  Times are frames of 1/60 s.  Lengths are the FBX's own studs (the game shows him 1.271 times as big);
the shutter's measurements are in the game's studs and are divided by 1.271 once, here.  He faces -y, +x is his left (the player's right), z is up.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../purple_monster_v5_movement/src"))
import numpy as np
from moves import smooth, line
from body import SIDES, OUT, R, turn, slerp, frame_of

S = 1.271                                                                # his size in the game
FPS, LAST = 60, 178
STRIKE, HIT, LOW, SPLIT = 28, 31, 36, 100                                # his first movement; claw meets shutter; it is stopped; up to here both endings are the same
SLIP, SHUT = 127, 139                                                    # A
REACH, GRIP, RELEASE, OPEN = 109, 130, 144, 148                          # B
ENDS = ("safe", "fail")
W, H, T, AHEAD, OPENING, WALL = (v / S for v in (9.25, 10.3, 1.1, 3.0, 8.1, 2.0))      # the shutter and the doorway, as in the Green Stalker's brief
BACK, FRONT = -(AHEAD - T / 2), -(AHEAD + T / 2)                         # the monster's face of the shutter, the player's
CAM = np.array([0, -8.0 / S, 4.5 / S])                                   # the player: 5 studs from the shutter, eyes 4.5 up


def _heights():
    lua = open(os.path.join(HERE, "../../green_stalker_v17_shutter/scripts/ShutterHeights.lua")).read()
    part = {n: [float(x) for x in re.search(r"local %s = \{(.*?)\n\}" % n, lua, re.S)[1].replace("\n", " ").split(",") if x.strip()] for n in ("shared", "playerWinsRest", "monsterWinsRest")}
    return {"safe": np.array(part["shared"] + part["playerWinsRest"]), "fail": np.array(part["shared"] + part["monsterWinsRest"])}


HEIGHT = _heights()                                                      # the game's studs
assert all(len(v) == LAST + 1 for v in HEIGHT.values())
edge = lambda f, e: float(np.interp(f, np.arange(LAST + 1), HEIGHT[e])) / S


def table(shared, safe, fail):
    a, b = line(shared + safe), line(shared + fail)
    return lambda f, e: (a if e == "safe" else b)(f)


# ---------------------------------------------------------------- the body
# hips: sideways (+ his left), ahead, height
hips = table([(0, -.02, -1.80, 4.08), (STRIKE, -.02, -1.80, 4.08), (30, -.28, -2.38, 3.74), (HIT, -.42, -2.40, 3.56), (LOW, -.55, -2.37, 3.42), (44, -.55, -2.35, 3.45), (60, -.40, -2.35, 3.46), (80, -.10, -2.28, 3.43), (SPLIT, .20, -2.16, 3.47)],
             [(114, .38, -2.08, 3.48), (SLIP, .52, -2.02, 3.55), (132, .50, -2.10, 3.66), (SHUT, .36, -2.48, 3.74), (148, .18, -2.66, 3.94), (162, .10, -2.46, 4.05), (LAST, .08, -2.42, 4.04)],
             [(114, .42, -2.08, 3.49), (GRIP, .62, -2.10, 3.42), (136, .62, -2.08, 3.66), (140, .58, -1.93, 3.94), (RELEASE, .50, -1.72, 4.24), (149, .36, -1.74, 4.34), (157, .18, -2.22, 4.20), (166, .08, -2.12, 3.90), (173, .05, -1.72, 3.86), (LAST, .02, -1.22, 3.78)])
# pitch (+ forward), yaw (+ to his left), roll (+ leans to his left)
pelvis = table([(0, 7, 0, 0), (STRIKE, 7, 0, 0), (HIT, 37, 9, -6), (LOW, 36, 12, -8), (44, 36, 12, -7.5), (60, 38, 13.5, -5), (80, 36, 14.5, -2), (SPLIT, 33.5, 15, 1)],
               [(SLIP, 31, 13.5, 4), (132, 30, 11, 3), (SHUT, 22, 5, 1), (149, 11, 2, 0), (LAST, 9, 1, 0)],
               [(GRIP, 37, 8, 4), (136, 31, 7, 3), (RELEASE, 11, 4, 1), (149, 5, 2, 0), (156, 8, 1, 0), (165, 25, 0, 0), (LAST, 30, 0, 0)])
chest = table([(0, 20, -3, 1), (STRIKE, 20, -3, 1), (HIT, 33.5, 23, -16), (LOW, 34, 22, -17), (44, 36.5, 25, -17.5), (56, 39, 27, -16), (80, 38, 29, -9.5), (SPLIT, 36, 29, -5)],
              [(114, 35.5, 29, 0), (SLIP, 36.5, 30, 3), (132, 30, 22, 2), (SHUT, 20, 2, -4), (149, 16, -5, -2), (LAST, 19, -3, 1)],
              [(114, 35, 27, 0), (GRIP, 38, 15, 9), (136, 30, 12, 7), (RELEASE, 9, 5, 2), (149, 3, 2, 0), (156, 10, 1, 0), (165, 31, 0, 0), (LAST, 34, 0, 0)])
# the head, in the world: he is blind, so it does not look; an ear goes to the metal and follows the scraping
head = table([(0, 8, -6, -4), (STRIKE, 8, -6, -4), (HIT, 41, -28, -6.5), (LOW, 42, -30, -8), (60, 41, -29, -9), (80, 41.5, -12.5, -2.5), (SPLIT, 39.5, 8, 3)],
             [(SLIP, 38, 24, 8), (132, 30, 18, 6), (SHUT, 14, 6, 0), (149, 8, -3, -4), (LAST, 9, -8, -6)],
             [(GRIP, 49, 18, 5), (136, 48, 14, 4), (142, 52, 8, 2), (146, 24, 3, 0), (151, -6, 0, 0), (157, 4, 0, 0), (165, 10, -4, 3), (LAST, -4, -10, 4)])
jaw = table([(0, 4), (STRIKE, 4), (HIT, 20), (LOW, 26), (60, 22), (80, 25), (SPLIT, 24)], [(SLIP, 29), (132, 40), (SHUT, 22), (155, 12), (LAST, 9)], [(GRIP, 32), (RELEASE, 46), (156, 40), (168, 44), (LAST, 52)])
# flex, out, in, elbow, wrist, thumb claw: when an arm is not on the shutter
REST = dict(Left=(4, -4, 8, 8, 3, -6), Right=(6, -4, 7, 7, -3, -4))
free = {"Right": table([(0, *REST["Right"]), (STRIKE, *REST["Right"]), (29, 10, 10, 0, 10, -3, -4), (HIT, 10, 16, 0, 12, 0, 0)], [(SLIP, 30, 8, 2, 30, 4, 10), (133, 26, 12, 0, 40, 6, 12), (SHUT, 20, 13, 0, 34, 2, 4), (155, 8, 1, 5, 16, -2, -3), (LAST, 6, -3, 7, 9, -3, -4)],
                       [(RELEASE, 120, 14, 0, 40, -6, -10), (151, 158, 18, 4, 40, -14, -22), (159, 140, 20, 2, 56, -12, -20), (168, 78, 22, 0, 62, -2, -14), (LAST, 62, 18, 2, 58, 2, -14)]),
        "Left": table([(0, *REST["Left"]), (STRIKE, *REST["Left"]), (HIT, 30, 8, 2, 22, 6, 4), (LOW, 38, 12, 0, 30, 10, 10), (60, 34, 12, 0, 34, 12, 10), (SPLIT, 30, 10, 2, 38, 12, 8)],
                      [(SLIP, 28, 10, 2, 40, 12, 8), (134, 8, 14, 0, 44, 10, 10), (SHUT, 0, 12, 2, 34, 8, 4), (155, 2, 2, 6, 16, 3, -4), (LAST, 4, -3, 8, 10, 3, -6)],
                      [(REACH, 30, 10, 2, 42, 12, 8), (GRIP, 40, 12, 0, 40, 4, 0), (RELEASE, 112, 16, 0, 40, -6, -10), (151, 150, 20, 4, 42, -14, -22), (159, 132, 22, 2, 58, -12, -20), (168, 74, 24, 0, 62, -2, -14), (LAST, 58, 20, 2, 58, 2, -14)])}

# ---------------------------------------------------------------- the claws on the shutter
# the way a garage door is grabbed: palm up, the whole hand under the edge, and the long claw rises in front of it on the player's side.
# where its point is (+ = his left, the player's right); how far the fingers point below level, how far they point to his left, how far the palm is turned up (90 = all the way);
# and how far the wrist stays behind the shutter's back
hook = {"Right": table([(HIT, -2.75, -12, -4, 84, .05), (LOW, -2.66, -18, 2, 85, .00), (46, -2.30, -33, 13, 88, -.13), (56, -1.88, -38, 18, 90, -.20), (80, -.66, -43, 21, 90, -.31), (SPLIT, .38, -46, 21, 90, -.34)],
                       [(114, 1.14, -46, 23, 90, -.36), (SLIP, 1.80, -46, 25, 90, -.36)],
                       [(114, .88, -46, 22, 90, -.36), (GRIP, 1.25, -46, 20, 90, -.36), (136, 1.05, -38, 14, 89, -.28), (RELEASE, .40, -4, 2, 88, .02)]),
        "Left": table([(0, 2.75, -40, -8, 88, -.3)], [(LAST, 2.75, -40, -8, 88, -.3)], [(GRIP, 2.75, -40, -8, 88, -.3), (136, 2.72, -34, -6, 88, -.24), (RELEASE, 2.40, -4, -2, 88, .02)])}
# the hands through the air: wrist sideways, ahead, height (None: as it was on the shutter), fingers below level, fingers to his left, palm
AIR = {("Right", "safe"): [(SLIP,), (129, 1.29, 2.07, 1.62, -13, 24, 87), (131, 1.14, 1.45, 1.57, 15, 13, 70), (133, .77, .84, 1.74, 39, -6, 53), (135, .95, .77, 2.43, 69, -10, 39), (137, -.13, 1.43, 3.13, 98, 16, 64), (SHUT, -1.34, .88, 3.22, 84, -33, -3), (143, -1.80, .01, 3.24, 79, -12, -31)],      # between his knees, then out over the right one
       ("Right", "fail"): [(RELEASE,), (146, -.45, 1.45, 5.02, -9, 2, 87), (148, -1.00, .75, 5.10, -12, 2, 86), (150, -1.75, -.12, 5.20, -18, 2, 82), (152, -2.45, -.80, 5.80, -42, 2, 74), (155, -2.95, -.85, 7.25, -70, 0, 62), (158, -3.00, -.85, 7.50, -74, -2, 45), (162, -3.10, -.90, 6.75, -58, -2, 12), (166, -3.00, -.68, 5.40, -24, 2, -22), (171, -2.45, .95, 4.60, -2, 8, -48), (LAST, -1.86, 3.50, 4.38, 2, 10, -62)],
       ("Left", "fail"): [(RELEASE,), (146, 2.15, 1.45, 5.02, -9, -2, 87), (148, 2.30, .75, 5.10, -12, -2, 86), (150, 2.55, .00, 5.25, -20, -2, 82), (152, 2.85, -.62, 5.90, -44, -2, 74), (155, 3.10, -.85, 7.15, -70, 0, 62), (158, 3.12, -.85, 7.40, -74, 2, 45), (162, 3.18, -.90, 6.65, -58, 2, 12), (166, 3.05, -.50, 5.40, -24, -2, -22), (171, 2.50, .95, 4.50, 0, -8, -48), (LAST, 1.90, 3.40, 4.34, 3, -10, -62)]}
COME = [(REACH, None), (115, 2.20, .05, 2.05, 60, -4, -50), (121, 2.40, .85, 1.55, 30, -6, 30), (127, 2.45, 1.75, 1.50, -12, -8, 76)]      # the second claw: from his side, low behind the shutter, up under the edge


class Hook:
    """finds the height of the wrist at which the claw touches the edge, from the real outline of hand and claws"""

    def __init__(self, V, w_hand, w_claw, wrist, claw, body, W):
        near = (w_hand + w_claw > 0) | (W[:, body.names.index([n for n in body.names if np.allclose(body.at[n], wrist)][0].replace("Hand", "LowerArm"))] > .3)
        self.skin = np.einsum("vb,bij,vj->bvi", W[near], np.stack([np.linalg.inv(body.rest[n]) for n in body.names]), np.c_[V[near], np.ones(near.sum())])
        self.names = body.names
        use = w_hand + w_claw > .6
        self.v, self.w = V[use] - wrist, (w_claw / np.maximum(w_hand + w_claw, 1e-9))[use][:, None]
        self.c0 = claw - wrist
        self.main = self.w[:, 0] < .3
        self.tip = self.v[self.main][np.argmin(self.v[self.main][:, 2])]
        f = self.tip / np.linalg.norm(self.tip)
        u = self.c0 - f * (self.c0 @ f)
        u /= np.linalg.norm(u)
        self.base = np.stack([f, u, np.cross(f, u)], 1)

    def turned(self, s, down, yaw, lean):
        a, l = np.radians(down), np.radians(lean * -OUT[s])
        F, U = np.array([0, -np.cos(a), -np.sin(a)]), np.array([0, -np.sin(a), np.cos(a)])
        c, n = np.cos(l), np.sin(l)
        return R("z", yaw) @ np.stack([F, U, np.cross(F, U)], 1) @ np.array([[1, 0, 0], [0, c, -n], [0, n, c]]) @ self.base.T

    def gap(self, M, z):
        """how far the finished arm, skin and all, is from the edge above it (+ = it does not touch)"""
        v = np.einsum("bij,bvj->vi", np.stack([M[n] for n in self.names]), self.skin)
        under = (v[:, 1] < BACK) & (v[:, 1] > FRONT)
        return z - v[under, 2].max() if under.any() else 0.0

    def wrist(self, D, Dc, x, behind, z):
        """the wrist, when the claw's point is at x, the wrist `behind` the shutter and the edge at z"""
        p = (self.v @ D.T) * (1 - self.w) + ((self.v - self.c0) @ Dc.T + D @ self.c0) * self.w
        y = p[:, 1] + behind
        under = (y > -T - .01) & (y < .01)
        return np.array([x - (D @ self.tip)[0], BACK + behind, z - p[under, 2].max()])


# ---------------------------------------------------------------- the feet: ankle sideways, ahead, yaw.  The right one stands all the time, the left one is thrown back by the blow
def feet(f, e, body):
    c = {"Right": (body.sole("Right", -1.12, -.95, 0, -8), 0, -8)}
    x0, a0, x1, a1 = .92, -1.55, 1.22, -3.05
    u = np.clip((f - HIT) / 13, 0, 1)
    g = u * (2 - u)
    x, a, lift, tip = x0 + (x1 - x0) * g, a0 + (a1 - a0) * g, .16 * np.sin(np.pi * u), 16 * smooth(u)
    if e == "fail":
        t0, t1, x2, a2 = 137, 153, .98, -1.75
    else:
        t0, t1, x2, a2 = 143, 164, 1.0, -2.25
    u = np.clip((f - t0) / (t1 - t0), 0, 1)
    if u > 0:
        g = smooth(u)
        x, a, lift, tip = x1 + (x2 - x1) * g, a1 + (a2 - a1) * g, .34 * np.sin(np.pi * u) ** 1.2, 16 + (0 - 16) * smooth(u * 1.1)
    c["Left"] = (body.sole("Left", x, a, tip, 10, lift), tip, 10)
    return c


# ---------------------------------------------------------------- the fight
at = lambda t: STRIKE + 60 * t
from scipy.interpolate import PchipInterpolator
HEAVE = PchipInterpolator([HIT, at(.13), at(.32), at(.52), at(.68), at(.88), at(1.04), at(1.24), at(1.38), at(1.54), GRIP, LAST], [0, 0, -1, 1, -1, 1, -1, 1, -.7, .7, 0, 0])


def fight(f, e):
    x = (GRIP - f) / 10 if e == "fail" else (SLIP + 4 - f) / 6
    return float(np.clip((f - HIT) / 5, 0, 1) * np.clip(x, 0, 1))


def tremble(f, k):
    t = f / 60
    return (np.sin(2 * np.pi * 6.7 * t + 1.7 * k) + .7 * np.sin(2 * np.pi * 10.3 * t + 2.9 * k) + .4 * np.sin(2 * np.pi * 14.9 * t + 4.1 * k)) / 1.5


def held(s, f, e):
    """how much the arm is led by its hand: 1 while the claw is on the shutter and on its way through the air"""
    if s == "Right":
        on = np.clip((f - STRIKE) / (HIT - STRIKE), 0, 1) ** 1.3
        return float(on * (1 - smooth((f - 137) / 13))) if e == "safe" else float(on)
    return float(smooth((f - REACH) / 9)) if e == "fail" else 0.0


def controls(f, e, body):
    a = fight(f, e)
    legs, back, arm = (.6 * a * float(HEAVE(np.clip(f + d, HIT, LAST))) for d in (2.4, .6, -1.2))      # legs first, then the back, then the shoulder
    c = dict(hips=np.array(hips(f, e), float) + [0, .03 * legs, .05 * legs], pelvis=np.array(pelvis(f, e), float) + [-1.6 * legs, 0, 0],
             chest=np.array(chest(f, e), float) + [-2.0 * back, 1.2 * arm, .8 * back], head=np.array(head(f, e), float) + [-2.0 * arm, 1.0 * arm, 0], neck=.55, jaw=jaw(f, e) + 2.5 * arm)
    for k, i, x, n in (("chest", 0, .22, 1), ("chest", 2, .25, 2), ("pelvis", 2, .15, 3), ("head", 0, .5, 4), ("head", 1, .5, 5), ("head", 2, .6, 6)):
        c[k][i] += x * a * tremble(f, n)
    c["jaw"] += .8 * a * tremble(f, 7)
    for s in SIDES:
        c[s + "Arm"] = np.array(free[s](f, e), float)
    c["LeftArm"][:4] += a * np.array([.8 * tremble(f, 8) + 2 * back, .5 * tremble(f, 9), 0, .8 * tremble(f, 10) - 3 * arm])
    c.update({s + "Foot": v for s, v in feet(f, e, body).items()})
    return c


def on_edge(s, f, e, hooks):
    x, down, yaw, lean, behind = hook[s](f, e)
    D = hooks[s].turned(s, down, yaw, lean)
    return hooks[s].wrist(D, thumb(s, D), x, behind, edge(f, e)), (down, yaw, lean)


def thumb(s, D):
    return D @ R("y", -OUT[s] * 12)                                      # the short claw stands a little open


_air = {}


def goal(s, f, e, hooks, M):
    """where the wrist is and how the hand is turned"""
    off = SLIP if e == "safe" else RELEASE
    if s == "Left" and f < GRIP:
        if "come" not in _air:
            p, a = on_edge(s, GRIP, e, hooks)
            w0 = M["at reach"]
            k = [(REACH, *w0, 70, 0, -80)] + COME[1:] + [(GRIP, p[0], -p[1], p[2], *a)]
            _air["come"] = line(k)
        v = _air["come"](f)
    elif f <= off:
        p, a = on_edge(s, max(f, HIT), e, hooks)
        return p, hooks[s].turned(s, *a)
    else:
        if (s, e) not in _air:
            keys = []
            for j in (2, 1, 0):                                          # it leaves the edge with the speed it had
                p, a = on_edge(s, off - j, e, hooks)
                keys.append((off - j, p[0], -p[1], p[2], *a))
            _air[s, e] = line(keys + AIR[s, e][1:])
        v = _air[s, e](f)
    return np.array([v[0], -v[1], v[2]]), hooks[s].turned(s, *v[3:])


def pose(f, e, body, hooks):
    """-> {bone: world matrix}, how stretched the legs are, how stretched the arms are"""
    c = controls(f, e, body)
    M, legs = body.pose(c)
    arms = {}
    for s in SIDES:
        w = held(s, f, e)
        if w <= 0:
            continue
        at0 = {}
        if s == "Left" and "come" not in _air:
            q = body.pose(controls(REACH, e, body))[0][s + "Hand"][:3, 3]
            at0["at reach"] = (q[0], -q[1], q[2])
        to, D2 = goal(s, f, e, hooks, at0)
        free = {s + b: M[s + b] for b in ("UpperArm", "LowerArm", "Hand", "Claw")}
        on = (HIT if s == "Right" else GRIP) <= f <= (SLIP if e == "safe" else RELEASE)
        for _ in range(5 if on else 1):                                  # on the shutter: until the skin itself touches the edge
            M.update(free)
            arms[s] = reach(s, f, e, body, M, to, D2, w)
            if on:
                to = to + [0, 0, hooks[s].gap(M, edge(f, e))]
    return M, legs, arms


def reach(s, f, e, body, M, to, D2, w):
    """two bones and a hinge: brings the wrist to `to` with the hand turned by D2, and blends from the free arm by w.  Returns how stretched the arm is"""
    names = [s + b for b in ("UpperArm", "LowerArm", "Hand", "Claw")]
    o = OUT[s]
    sh, el, wr = (body.at[n] for n in names[:3])
    l1, l2 = np.linalg.norm(el - sh), np.linalg.norm(wr - el)
    P = M[names[0]][:3, 3]
    v = to - P
    L = np.clip(np.linalg.norm(v), 1.15, .985 * (l1 + l2))
    u = v / np.linalg.norm(v)
    k = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    g = float(smooth((f - RELEASE + 6) / 12)) if e == "fail" else 0.0    # the elbows: behind him at the shutter, out to the sides over his head
    pole = np.array([o * .5, 1.0, -.1]) * (1 - g) + np.array([o * .45, .5, -1.0]) * g
    pole = pole - u * (pole @ u)
    E = P + u * k + pole / np.linalg.norm(pole) * np.sqrt(max(l1 * l1 - k * k, 0))
    Wr = P + u * L
    n, n0 = np.cross(E - P, Wr - E), np.cross(el - sh, wr - el)
    D = [frame_of(E - P, n) @ frame_of(el - sh, n0).T, frame_of(Wr - E, n) @ frame_of(wr - el, n0).T, D2, thumb(s, D2)]
    up = M["UpperTorso"][:3, :3] @ body.rest["UpperTorso"][:3, :3].T
    old = [M[n][:3, :3] @ body.rest[n][:3, :3].T for n in names]
    q, pos, pa, pb = up, P, up, up
    for i, nme in enumerate(names):                                      # every joint goes by the shortest way
        loc = slerp(pa.T @ old[i], pb.T @ D[i], w)
        pa, pb = old[i], D[i]
        if i:
            pos = M[names[i - 1]][:3, 3] + q @ (body.at[nme] - body.at[names[i - 1]])
        q = q @ loc
        m = np.eye(4)
        m[:3, :3], m[:3, 3] = q @ body.rest[nme][:3, :3], pos
        M[nme] = m
    return float(np.linalg.norm(v) / (l1 + l2))


def make_hooks(body, skin):
    """skin: {part: (vertices, weights, triangles)}, weights in the order of body.names"""
    i = body.names.index
    return {s: Hook(skin[s + "Arm"][0], skin[s + "Arm"][1][:, i(s + "Hand")], skin[s + "Arm"][1][:, i(s + "Claw")], body.at[s + "Hand"], body.at[s + "Claw"], body, skin[s + "Arm"][1]) for s in SIDES}
