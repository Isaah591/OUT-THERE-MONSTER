"""Purple Monster V5: the jumpscare, as controls over time (seconds).  One shot, 1.5 s, 60 frames a second.

It starts IN his sprint (frame 0 is the sprint at CLOCK), so it reads as the end of the charge.  Then one straight lunge:
both long arms go past the player's head together, one on each side, and the face is driven in between them.

The game moves the model (`travel`) until IMPACT; everything after that is in the clip.  The camera stands START studs in front of Root at the
beginning, CAM_Z above the floor, and looks straight ahead.  All studs are the FBX's own; in the game they are 1.271 times as long.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../purple_monster_v5_movement/src"))
import numpy as np
from scipy.interpolate import PchipInterpolator
import moves as Mv
from moves import smooth, line
from body import SIDES, OUT, R, turn, slerp, frame_of

NAME, FPS, T = "PurpleJumpscare", 60, 1.5
CLOCK = 4 / 60                                                              # where in the sprint it starts
RUSH, IMPACT, FASTER = .08, .26, 120.0                                   # he speeds up from RUSH to IMPACT, by so many studs/s each second
CAM_Z, CAM_END = 4.6, 6.0                                                # the camera's height; how far it is from Root once he has arrived
FOV = (70.0, 60.0)
FACE = np.array([.10, -1.90, 7.30])                                      # the front of the upper teeth, in his rest pose


def travel(t):
    """how far the game has moved him"""
    u = np.clip(t - RUSH, 0, IMPACT - RUSH)
    return Mv.RUN_V * min(max(t, 0), RUSH) + Mv.RUN_V * u + .5 * FASTER * u * u


TRAVEL = float(travel(9))
START = CAM_END + TRAVEL
share = lambda t: travel(t) / TRAVEL
camera = lambda t: np.array([0, -(START - travel(t)), CAM_Z])            # seen from Root

JOLT = dict(time=.30, length=.24, up=5.0, side=1.0, roll=-3.0, rate=24)  # the camera jolt of the game script: one hit, as the face arrives


def jolt(t):
    """degrees the camera is thrown: up, side, roll"""
    since = t - JOLT["time"]
    if not 0 <= since < JOLT["length"]:
        return 0.0, 0.0, 0.0

    def one(n, seed):
        v = np.sin(n * 12.9898 + seed * 78.233) * 43758.5453
        size = 1 if n == 0 else .55 + .45 * (v - np.floor(v))
        return size if n % 2 == 0 else -size
    fade, step = (1 - since / JOLT["length"]) ** 1.5, since * JOLT["rate"]
    n = np.floor(step)
    swing = lambda seed: fade * (one(n, seed) * (1 - step + n) + one(n + 1, seed) * (step - n))
    return JOLT["up"] * swing(1), JOLT["side"] * swing(1.37), JOLT["roll"] * swing(1.71)


# the upper teeth: how far from the camera, and how far below it
gap = line([(0, 9), (.20, 4.45), (.26, 2.30), (.30, 1.30), (.34, .94), (.38, 1.01), (.42, .96), (.48, .98), (.52, .93), (.60, .95), (.64, .89), (.72, .92), (.80, .88), (.86, .90), (.94, .86), (1.04, .87), (1.10, .83), (1.20, .85), (1.28, .82), (1.34, .83), (1.38, .82), (1.42, .75), (1.46, .66), (1.5, .60)])
below = line([(0, .2), (.20, .12), (.27, .01), (.34, -.04), (.60, -.05), (.94, -.05), (1.34, -.05), (1.43, -.12), (1.5, -.17)])
pelvis = line([(0, 29, 0, 0), (.14, 32, 0, 0), (.30, 27, 0, 0), (1.5, 27, 0, 0)])
chest = line([(0, 28, 0, 0), (.14, 26, 0, 0), (.27, 20, 0, 0), (.34, 27, 0, 0), (.40, 24, 0, 0), (.50, 25.5, 0, 0), (.54, 23.5, 0, 0), (.64, 25.5, 0, 0), (.74, 24, 0, 0), (.95, 25, 0, 0), (1.10, 24, 0, 0), (1.20, 25.2, 0, 0), (1.35, 25, 0, 0), (1.44, 22, 0, 0), (1.5, 21, 0, 0)])
# he is blind: the face does not look at anyone, it is simply pushed in.  One hard tick of the head, like an animal that listens, and it stays there
head = line([(0, 2, -10, 0), (.14, -8, -14, 0), (.26, -12, -14, 0), (.34, -4, -14, 0), (.42, -6, -14, 0), (.575, -5.5, -14, 0), (.615, -4, -16, 9.5), (.66, -5, -15.5, 8), (.80, -4.5, -15.5, 8.6), (.95, -5, -15.5, 8), (1.015, -5, -15.5, 8), (1.05, -6, -14.5, 1.5), (1.35, -5.5, -14.5, 2.5), (1.43, -10, -14, 4), (1.5, -12, -14, 3)])
jaw = line([(0, 20), (.12, 26), (.22, 40), (.28, 54), (.34, 56), (.383, 55), (13 / 30, 38), (.467, 54), (.50, 51), (.567, 54), (18 / 30, 34), (19 / 30, 53), (.667, 52), (21 / 30, 47), (.733, 55), (.767, 52), (24 / 30, 38), (25 / 30, 54), (.90, 55), (28 / 30, 52), (.967, 54), (31 / 30, 37), (32 / 30, 55), (33 / 30, 52), (1.15, 55), (36 / 30, 41), (37 / 30, 56), (38 / 30, 50), (1.3, 56), (40 / 30, 53), (41 / 30, 37), (42 / 30, 56), (43 / 30, 61), (44 / 30, 60), (1.5, 64)])
# the hands, seen from the camera: to the side, in front of it, above it.  They close in once, together, and stay at the edges of the picture
hand = {"Left": line([(0, 1.7, 1.3, -.3), (.18, 1.60, 1.5, -.25), (.26, 1.85, 1.75, -.25), (.33, 1.90, 1.90, -.30), (.60, 1.88, 1.88, -.30), (.63, 1.80, 1.82, -.28), (.95, 1.80, 1.80, -.28), (1.35, 1.78, 1.77, -.28), (1.44, 1.93, 1.72, -.30), (1.5, 1.95, 1.70, -.30)]),
        "Right": line([(0, 1.8, 1.3, -.3), (.18, 1.80, 1.5, -.25), (.26, 2.10, 1.75, -.25), (.33, 2.16, 1.90, -.32), (.60, 2.14, 1.88, -.32), (.63, 2.05, 1.82, -.30), (.95, 2.05, 1.80, -.30), (1.35, 2.03, 1.77, -.30), (1.44, 2.20, 1.72, -.32), (1.5, 2.22, 1.70, -.32)])}
grip = line([(0, 0), (.24, 0), (.33, 1), (.40, .88), (.60, .92), (.63, 1.12), (.80, 1.05), (.95, 1.08), (1.05, 1.0), (1.09, 1.14), (1.35, 1.1), (1.44, 1.25), (1.5, 1.28)])


# the head, violently: jerks that hit within one frame and ring out, at uneven moments and never the same way twice, with a fast tremble between them.
# when (in 1/30 s, so that an import at 30 frames a second keeps every one): nod (+ = down), turn, tilt in degrees, and how far he is thrown at the
# camera in studs.  The bites of `jaw` fall on the forward ones
JERKS = [(10, -7, 1, -3, .00), (13, 8, 0, 4, .10), (15, -5, -2, -5, -.02), (18, 9, 1, 6, .12), (21, 4, 2, -7, .05), (24, 8, -1, 5, .11), (27, -5, -2, -6, .00), (31, 8, 2, -4, .10), (33, -5, 1, 6, .00), (36, 7, -2, -5, .08), (38, -4, -1, 6, .00), (41, 9, 0, 3, .10), (43, -6, 1, -4, .03)]
RING, FADE = 12.0, .055                                                  # swings a second, seconds to die away
JERK, TREMBLE = np.array([.14, .40, .50, .18]), np.array([.28, .28, .85, .004])  # how much of it he gets: about the head movement of the Green Stalker V6
tremble = line([(0, 0), (.25, 0), (.30, 1), (.40, .8), (.53, .45), (.60, 1), (.68, .6), (.76, .5), (.82, 1), (.90, .7), (1.0, .9), (1.15, .5), (1.25, .9), (1.4, 1.1), (1.5, 1.2)])
_noise = np.random.default_rng(11).uniform(-1, 1, (64, 4))


def shake(t):
    """nod, turn, tilt, throw: added to the head (and the throw to the body)"""
    out = np.zeros(4)
    for at, *size in JERKS:
        u = t - at / 30 + 1 / FPS
        if u > 0:
            v = max(u - 1 / FPS, 0)
            out += np.array(size) * min(u * FPS, 1) * np.exp(-v / FADE) * np.cos(2 * np.pi * RING * v)
    k = max(t, 0) * 30                                                   # a new direction thirty times a second
    i = int(k + 1e-6)
    return JERK * out + tremble(t) * TREMBLE * (_noise[i] * (1 - k + i) + _noise[i + 1] * (k - i))


ROLLED = {"Left": 40, "Right": -20}                                     # his hands are not mirror images: each one shows its long hooked claw this way


def hand_turn(s, g):
    """fingers point forward and curl in around the player's head as he grips"""
    o = OUT[s]
    return R("z", -o * (8 + 26 * g)) @ R("y", o * (ROLLED[s] + 10 * g)) @ R("x", -52 + 8 * g)


def controls(t, body):
    S = Mv.sprint(CLOCK + t, body)
    w = float(smooth((t - .02) / .22))
    mix = lambda n, v: np.asarray(S[n], float) * (1 - w) + v * w
    c = dict(S, hips=np.array(S["hips"], float), pelvis=mix("pelvis", pelvis(t)), chest=mix("chest", chest(t)), head=mix("head", head(t)), neck=.55, jaw=S["jaw"] * (1 - w) + jaw(t) * w)
    # the feet: the left one drives him off, the right one is stamped down as he arrives, the left one is dragged after
    go = travel(t)
    for s in SIDES:
        a0, x = Mv.LAND_A[s], Mv.WIDE[s]
        if s == "Left":
            off, on, x1, a1, tip1 = Mv.STAND - CLOCK, .40, .95, -1.05, 24.0
            at = lambda q: (lambda p: body.sole(s, x, a0 - Mv.RUN_V * CLOCK - travel(q), p, OUT[s] * 2))(OFF(s, q + CLOCK))
            p0, r0 = at(min(t, off)), OFF(s, min(t, off) + CLOCK)
        else:
            off, on, x1, a1, tip1 = 0.0, .285, -1.0, .75, 0.0
            p0, r0 = np.array(S[s + "Foot"][0]), S[s + "Foot"][1]
            first = Mv.sprint(CLOCK, body)[s + "Foot"]
            p0, r0 = first[0], first[1]
        p1 = body.sole(s, x1, a1, tip1, OUT[s] * 5)
        if t <= off:
            A, tip = p0, r0
        elif t >= on:
            A, tip = p1, tip1
        else:
            u = (t - off) / (on - off)
            z = PchipInterpolator([0, .3, .6, .85, 1], [p0[2], max(p0[2], 1.7), 1.75 if s == "Right" else 1.45, 1.35, p1[2]])(u)
            A = np.array([p0[0] + (p1[0] - p0[0]) * smooth(u), p0[1] + (p1[1] - p0[1]) * (.35 * u + .65 * smooth(u)), float(z)])
            tip = float(PchipInterpolator([0, .35, .8, 1], [r0, r0 * .7 + 5, -4 if s == "Right" else 20, tip1])(u))
        c[s + "Foot"] = (A, tip, OUT[s] * (2 + 3 * smooth(t / .3)))
    c["_reach"] = w
    return c


def OFF(s, u):
    return Mv.OFF_ROLL[s] * smooth((u - .075) / (Mv.STAND - .075) * .62) / smooth(.62)


def pose(t, body):
    """-> {bone: world matrix}, how stretched the legs are, how stretched the arms are"""
    c = controls(t, body)
    M, _ = body.pose(c)
    w = c["_reach"]
    cam = camera(t)
    # the hips are moved so that the face is where it belongs
    f = (M["Head"] @ np.linalg.inv(body.rest["Head"]) @ np.append(FACE, 1))[:3]
    want = np.array([0, cam[1] + gap(t), cam[2] - below(t)])
    d = (want - f) * smooth((t - .06) / .19)
    c["hips"] = c["hips"] + np.array([d[0], -d[1], d[2]])
    # the jerks come on top: the head is thrown about on its neck, the body only a little
    nod, yaw, tilt, throw = shake(t)
    c["head"] = c["head"] + np.array([nod, yaw, tilt])
    c["chest"] = c["chest"] + np.array([.12 * nod, 0, 0])
    c["hips"] = c["hips"] + np.array([0, throw, 0])
    M, legs = body.pose(c)
    arms = {}
    for s in SIDES:
        o = OUT[s]
        h = hand[s](t)
        goal = np.array([o * h[0], cam[1] + h[1], cam[2] + h[2]])
        names = [s + b for b in ("UpperArm", "LowerArm", "Hand", "Claw")]
        sh, el, wr = (body.at[n] for n in names[:3])
        l1, l2 = np.linalg.norm(el - sh), np.linalg.norm(wr - el)
        P = M[names[0]][:3, 3]
        v = goal - P
        L = min(np.linalg.norm(v), .975 * (l1 + l2))
        arms[s] = np.linalg.norm(v) / (l1 + l2)
        u = v / np.linalg.norm(v)
        k = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
        pole = np.array([o * 1.0, .1, -.35])
        pole = pole - u * (pole @ u)
        E = P + u * k + pole / np.linalg.norm(pole) * np.sqrt(max(l1 * l1 - k * k, 0))
        W = P + u * L
        n, n0 = np.cross(E - P, W - E), np.cross(el - sh, wr - el)
        D = [frame_of(E - P, n) @ frame_of(el - sh, n0).T, frame_of(W - E, n) @ frame_of(wr - el, n0).T, hand_turn(s, grip(t))]
        D.append(D[2] @ R("x", 14 * grip(t) - 16))
        # every joint goes from the sprint to this by the shortest way
        up = M["UpperTorso"][:3, :3] @ body.rest["UpperTorso"][:3, :3].T
        old = [M[n][:3, :3] @ body.rest[n][:3, :3].T for n in names]
        q, pos = up, P
        pa, pb = up, up
        for i, nme in enumerate(names):
            loc = slerp(pa.T @ old[i], pb.T @ D[i], w)
            pa, pb = old[i], D[i]
            if i:
                src = names[i - 1]
                pos = M[src][:3, 3] + q @ (body.at[nme] - body.at[src])
            q = q @ loc
            M[nme] = np.eye(4)
            M[nme][:3, :3], M[nme][:3, 3] = q @ body.rest[nme][:3, :3], pos
    return M, legs, arms
