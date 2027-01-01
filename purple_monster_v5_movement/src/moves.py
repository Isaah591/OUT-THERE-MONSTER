"""The three movements of PurpleMonsterV5, as controls over time (seconds).  body.py turns them into poses.

BlindWalk     a loop.  Four steps, no two alike.  He never trusts the ground: the front foot tests it while the weight stays behind, and only then the body follows.
FlashLaunch   once, as the flash hits: two versions, one for each foot he can be standing on.  Starts IN the walk, ends IN the sprint.
Sprint        a loop.  Low, steep, long arms tearing at the ground ahead of him.

The game moves the model; in the clips Root stays put.  `root(t)` is how far the game has moved him, and a planted foot is fixed on the ground against it.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline
from body import SIDES, OUT, R

smooth = lambda x: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(np.clip(x, 0, 1))


def loop(keys, T):
    """a smooth closed curve through (time, value)"""
    t, v = np.array([k[0] for k in keys], float), np.array([k[1:] for k in keys], float)
    f = PchipInterpolator(np.concatenate([t - T, t, t + T]), np.concatenate([v, v, v]))
    return lambda x: f(np.mod(x, T)) if v.shape[1] > 1 else float(f(np.mod(x, T))[0])


def line(keys):
    t, v = np.array([k[0] for k in keys], float), np.array([k[1:] for k in keys], float)
    f = PchipInterpolator(t, v)
    return lambda x: f(np.clip(x, t[0], t[-1])) if v.shape[1] > 1 else float(f(np.clip(x, t[0], t[-1]))[0])


# ---------------------------------------------------------------- 1. BLIND WALK
WALK_T, WALK_D = 6.0, 5.4                                                # seconds and studs for one loop of four steps
WALK_V = WALK_D / WALK_T
# each foot: leaves the ground, stands again, where (ahead, at time 0 Root is at 0), how far out
STEPS = {"Right": [(.35, 1.25, 1.75, -1.02), (3.15, 4.45, 4.35, -1.12)], "Left": [(1.85, 2.70, 3.05, .88), (5.00, 5.80, 5.85, .80)]}
PROBE = (3.85, 4.06)                                                     # in the third step the foot touches, is not happy, and is set down again a little further out


def walk_foot(s, t):
    """ankle and roll of one foot, relative to Root"""
    t = t % WALK_T
    S = STEPS[s]
    plants = [(off - WALK_T, on - WALK_T, a - WALK_D, x) for off, on, a, x in S] + S + [(off + WALK_T, on + WALK_T, a + WALK_D, x) for off, on, a, x in S]
    here = max((p for p in plants if p[1] <= t), key=lambda p: p[1])
    nxt = min((p for p in plants if p[1] > t), key=lambda p: p[1])
    root = WALK_V * t
    roll = 15 if s == "Left" else 11
    if t <= nxt[0]:                                                      # standing; just before it goes the heel peels off
        return here[3], here[2] - root, 0.0, roll * smooth((t - nxt[0] + .28) / .28)
    u = (t - nxt[0]) / (nxt[1] - nxt[0])
    probing = s == "Right" and nxt[0] == 3.15
    if probing:
        go = line([(0, 0), (.12, .03), (.44, .86), (.54, .93), (.62, .93), (.70, .90), (.80, .97), (.93, 1), (1, 1)])(u)
        up = line([(0, 0), (.10, .10), (.26, .36), (.40, .24), (.535, .015), (.60, .015), (.70, .15), (.82, .15), (.95, .02), (1, 0)])(u)
        out = line([(0, 0), (.3, .35), (.54, .25), (.62, .25), (.82, 1.0), (1, 1)])(u)
        tip = line([(0, roll), (.15, 9), (.34, -6), (.50, 5), (.56, 1), (.62, 2), (.72, 7), (.86, -1), (1, 0)])(u)
    else:
        go = line([(0, 0), (.14, .03), (.45, .60), (.68, .93), (.80, .985), (.92, 1), (1, 1)])(u)
        up = line([(0, 0), (.12, .11), (.34, .37), (.55, .27), (.72, .11), (.86, .07), (1, 0)])(u)      # hangs just over the ground before it dares
        out = smooth(u)
        tip = line([(0, roll), (.18, 10), (.45, -5), (.72, 5), (.9, 2), (1, 0)])(u)
    return here[3] + (nxt[3] - here[3]) * out, here[2] + (nxt[2] - here[2]) * go - root, up, tip


# the body: hips ahead are given in the world, so that they stall over the back foot and then shift
_hips_a = loop([(t, a - WALK_V * t) for t, a in ((.35, .02), (.80, .28), (1.20, .46), (1.42, .66), (1.85, 1.42), (2.25, 1.64), (2.66, 1.80), (2.90, 2.06), (3.15, 2.52), (3.60, 2.92), (3.92, 3.02), (4.12, 2.98),
                                                 (4.46, 3.10), (4.68, 3.44), (5.00, 4.02), (5.40, 4.28), (5.78, 4.46))], WALK_T)
_hips_x = loop([(.1, .20), (.45, .33), (1.1, .33), (1.45, .05), (1.85, -.30), (2.55, -.34), (2.85, -.05), (3.2, .31), (3.9, .36), (4.4, .33), (4.75, -.05), (5.1, -.32), (5.7, -.33)], WALK_T)
_hips_z = loop([(.1, 4.02), (.55, 4.13), (1.05, 4.10), (1.36, 3.95), (1.7, 4.02), (2.1, 4.13), (2.55, 4.09), (2.82, 3.96), (3.15, 4.04), (3.55, 4.11), (3.9, 3.97), (4.15, 4.03), (4.55, 3.92), (4.95, 4.04), (5.3, 4.13), (5.65, 4.09), (5.9, 3.96)], WALK_T)
_pelvis = loop([(.0, 6, 2, 1), (.5, 5, 4, -2), (1.15, 6, -3, -3), (1.5, 8, -4, 0), (1.95, 6, -3, 2.5), (2.6, 6, 3, 3), (2.95, 8, 4, 0), (3.4, 6, 2, -2), (3.9, 9, -4, -3.5), (4.15, 8, -3, -3), (4.6, 9, -5, 0), (5.1, 6, -2, 2), (5.75, 7, 4, 2.5)], WALK_T)
# the chest hangs forward over it all, turns late and a little the way he listens, and breathes
_chest = loop([(.1, 15, -3, 1), (.7, 14, -4, 2), (1.2, 15.5, 3, 1.5), (1.6, 17, 7, -1), (2.3, 15, 8, -2), (2.8, 16, 4, -2), (3.25, 16, -2, 1), (3.75, 18, -1, 2), (4.02, 15.5, 0, 2), (4.35, 17, -3, 1), (4.75, 18, -8, 1), (5.4, 15, -9, 0), (5.85, 16, -6, -1)], WALK_T)
# the head: still for a while, then a small, quick, uncertain correction, and still again.  Never a sweep, never looking at anything
_head = loop([(.00, 11, -7, -5), (.42, 11, -7, -5), (.62, 9, -3, -2), (.95, 10, -2, -2), (1.14, 7, 9, 8), (1.55, 7.5, 9, 8), (1.68, 6, 14, 11), (2.38, 6.5, 13.5, 11), (2.62, 10, 6, 5), (3.05, 11, 5, 4), (3.22, 12, 0, 0), (3.84, 13, 0, 0),
              (3.95, 17, -4, 3), (4.30, 16.5, -4, 3), (4.48, 10, -11, -7), (4.86, 10, -11, -7), (4.99, 7, -17, -12), (5.55, 7.5, -16, -12), (5.80, 11, -8, -6)], WALK_T)
_jaw = loop([(0, 2), (.6, 0), (1.2, 4), (1.7, 6.5), (2.4, 6), (2.9, 1), (3.6, 0), (3.95, 5), (4.4, 3), (4.99, 7), (5.5, 6)], WALK_T)
# the arms are not swung and do not feel the air: they hang low and close, a little bent, and only give with the steps
_arm = {"Left": loop([(0, 9, -5, 8, 6, 2, -4), (.9, 7, -5, 8, 5, 1, -4), (1.7, 9, -4, 9, 8, 4, -8), (2.4, 10, -4, 9, 9, 4, -9), (3.1, 7, -5, 8, 5, 0, -3), (3.95, 12, -1, 6, 8, 3, -10), (4.6, 8, -4, 8, 4, 1, -4), (5.3, 6, -5, 9, 6, 2, -5)], WALK_T),
        "Right": loop([(0, 13, -4, 6, 5, -4, -3), (.8, 15, -4, 6, 7, -2, -4), (1.6, 12, -5, 7, 4, -3, -5), (2.3, 11, -5, 7, 4, -4, -3), (3.0, 13, -4, 6, 6, -4, -3), (3.95, 18, 0, 4, 9, 1, -9), (4.5, 14, -3, 6, 6, -3, -4), (5.2, 16, -4, 7, 8, -1, -7)], WALK_T)}


def walk(t, body):
    c = dict(hips=(_hips_x(t), _hips_a(t) , _hips_z(t)), pelvis=_pelvis(t), chest=_chest(t) + [.9 * np.sin(2 * np.pi * t / 3), 0, 0], head=_head(t), neck=.55, jaw=_jaw(t))
    for s in SIDES:
        x, a, lift, tip = walk_foot(s, t)
        c[s + "Arm"] = _arm[s](t)
        c[s + "Foot"] = (body.sole(s, x, a, tip, OUT[s] * 3, lift), tip, OUT[s] * 3)
    return c


# ---------------------------------------------------------------- 2. SPRINT
RUN_V, RUN_T = 16.0, .6                                                  # studs per second, and seconds for two steps; the loop is two such pairs
STAND = .215                                                             # seconds a foot is on the ground
LAND = {"Left": 0.0, "Right": .3}                                        # when each lands
LAND_A = {"Left": .30, "Right": .12}                                     # how far ahead of Root the ankle then is (the right foot is the one with the long front)
WIDE = {"Left": .62, "Right": -.74}
OFF_ROLL = {"Left": 52, "Right": 44}


def run_foot(s, u, body, v=RUN_V, land_a=None, x=None):
    """u: seconds since this foot landed, 0 to RUN_T"""
    a0, x = LAND_A[s] if land_a is None else land_a, WIDE[s] if x is None else x
    roll = lambda w: OFF_ROLL[s] * smooth((w - .075) / (STAND - .075) * .62) / smooth(.62)
    if u <= STAND:
        return body.sole(s, x, a0 - v * u, roll(u), OUT[s] * 2), roll(u)
    p0 = body.sole(s, x, a0 - v * STAND, roll(STAND), OUT[s] * 2)
    e = 1e-3
    d0 = (p0 - body.sole(s, x, a0 - v * (STAND - e), roll(STAND - e), OUT[s] * 2)) / e
    return swing(s, (u - STAND) / (RUN_T - STAND), RUN_T - STAND, p0, d0, body.sole(s, x, a0, 0, OUT[s] * 2), v)


def swing(s, w, T, p0, d0, p1, v):
    """whipped up behind him, driven through high, thrown out in front, and brought down hard"""
    k = [0, .20, .45, .70, .88, 1]
    ya = [-p0[1], -p0[1] - .55, -1.15, 1.10, 1.12, -p1[1]]
    za = [p0[2], 2.45, 2.75, 2.25, 1.62, p1[2]]
    fa = CubicSpline(k, ya, bc_type=((1, -d0[1] * T * .55), (1, -v * T * .55)))
    fz = PchipInterpolator(k, za)
    hz = CubicSpline(k, za, bc_type=((1, max(d0[2], 2) * T * .5), (1, -9 * T)))
    tip = PchipInterpolator([0, .18, .45, .70, .88, 1], [OFF_ROLL[s], 78, 52, 0, -9, 0])(w)
    return np.array([p0[0] + (p1[0] - p0[0]) * smooth(w) + OUT[s] * .12 * np.sin(np.pi * w), -float(fa(w)), float(.5 * fz(w) + .5 * hz(w))]), float(tip)


_P = 2 * RUN_T                                                           # the loop: two pairs of steps that are not quite the same
_run_z = loop([(t + k, z) for k in (0, .3, .6, .9) for t, z in ((.02, 3.66), (.085, 3.50), (.20, 3.72), (.265, 3.80))], _P)
_run_x = loop([(.09, .08), (.24, .01), (.39, -.09), (.54, -.01), (.69, .07), (.84, 0), (.99, -.11), (1.14, 0)], _P)
_run_a = loop([(t + k, a) for k in (0, .3, .6, .9) for t, a in ((.05, -.62), (.20, -.50))], _P)
_run_pelvis = loop([(.05, 31, -8, -3), (.20, 29, -1, -1), (.35, 32, 8, 3), (.50, 29, 1, 1), (.65, 31, -9, -3), (.80, 29.5, -1, 0), (.95, 32.5, 8, 4), (1.10, 29, 0, 1)], _P)
# the head stays on its line: no bobbing and no swinging from side to side, everything below it works
_run_chest = loop([(.00, 28.5, 12, -4), (.10, 28, 14, -6), (.22, 29.5, 1, 0), (.32, 28.5, -12, 4), (.41, 28, -15, 6), (.52, 30, -1, 0), (.62, 28.5, 12, -4), (.71, 28, 14, -6), (.82, 29.5, 1, 0), (.92, 29, -13, 5), (1.01, 29, -16, 7), (1.12, 30.5, -2, 0)], _P)
_run_head = loop([(.03, 2, 1, 2), (.10, 9, 2, 4), (.20, 2, -1, 0), (.33, 1, -1, -3), (.41, 9, -3, -6), (.51, 1, 0, 0), (.63, 2, 1, 3), (.71, 8, 3, 7), (.80, -1, 2, 2), (.93, 0, -2, -5), (1.01, 10, -4, -9), (1.11, 0, 0, -1)], _P)
_run_jaw = loop([(.0, 17), (.12, 23), (.34, 18), (.42, 25), (.60, 21), (.72, 27), (.86, 22), (.93, 4), (.985, 3), (1.06, 24), (1.14, 20)], _P)


def _claws(reach, far, back, el):
    """one arm over one pair of steps: thrown out, claws open -> torn down and back -> dragged past the knee -> ripped forward again"""
    return [(.00, far, 2, 6, el[0], -12, -18), (.07, far - 9, 1, 9, el[0] + 2, -2, -8), (.17, .48 * (far + back), 4, 5, el[0] + 10, 18, 14), (.29, back, 9, -2, el[0] + 30, 26, 16), (.40, back + 8, 8, 0, el[0] + 52, 14, 4), (.50, far - 34, 4, 4, el[0] + 36, -4, -10)]


_run_arm = {"Right": loop([(t + o, *v) for o, far, back, el in ((.0, 86, 10, (2,)), (.6, 92, 7, (0,))) for t, *v in [(k[0] - .035, *k[1:]) for k in _claws(0, far, back, el)]], _P),
            "Left": loop([(t + o, *v) for o, far, back, el in ((.3, 70, -8, (4,)), (.9, 77, -12, (0,))) for t, *v in [(k[0] - .035, *k[1:]) for k in _claws(0, far, back, el)]], _P)}


def sprint(t, body):
    t = t % _P
    c = dict(hips=(_run_x(t), _run_a(t), _run_z(t)), pelvis=_run_pelvis(t), chest=_run_chest(t), head=_run_head(t), neck=.55, jaw=_run_jaw(t))
    for s in SIDES:
        A, tip = run_foot(s, (t - LAND[s]) % RUN_T, body)
        c[s + "Foot"] = (A, tip, OUT[s] * 2)
        c[s + "Arm"] = _run_arm[s](t)
    return c


# ---------------------------------------------------------------- 3. FLASH LAUNCH
# `foot`: the one he stands on.  The clip starts exactly in the walk at ENTRY and ends exactly in the sprint at EXIT.
ENTRY_A = -.35                                                           # where that foot then is, ahead of Root
ENTRY = {"Left": (5.85 - WALK_D - ENTRY_A) / WALK_V, "Right": (1.75 - ENTRY_A) / WALK_V}
LAUNCH_T, GO, FULL = .95, .07, .36                                       # seconds: the clip, the first movement of Root, and full speed
EXIT = {"Left": LAUNCH_T - .06, "Right": LAUNCH_T - .36}                 # the sprint's own clock at the end
TOE_OFF, FIRST, SECOND = .33, .36, .66                                   # he leaves the ground; the other foot lands; the first one lands again


def root(t):
    """how far the game has moved him, studs: standing still for a moment, then straight up to full speed"""
    a = RUN_V / (FULL - GO)
    return .5 * a * max(min(t, FULL) - GO, 0) ** 2 + RUN_V * max(t - FULL, 0)


def launch(t, body, foot):
    other = "Right" if foot == "Left" else "Left"
    E, S = walk(ENTRY[foot], body), sprint(t - LAUNCH_T + EXIT[foot], body)
    g = smooth((t - .05) / .36)                                          # the body goes over into the sprint
    h = smooth(t / .085)                                                 # the head is there first: it snaps up at the door
    k = smooth((t - .09) / .33)
    coil = smooth(t / .09) * (1 - smooth((t - .09) / .17))               # for a tenth of a second he drops and draws in, like a trap being set ...
    burst = smooth((t - .08) / .16) * (1 - smooth((t - .30) / .36))      # ... and is thrown forward, lower than he will run
    mix = lambda n, w: np.asarray(E[n], float) * (1 - w) + np.asarray(S[n], float) * w
    c = dict(hips=mix("hips", g) + [0, .10 * burst, -.42 * coil - .10 * burst], pelvis=mix("pelvis", g) + [5 * coil + 5 * burst, 0, 0], chest=mix("chest", g) + [15 * coil + 9 * burst, 0, 0], neck=.55,
             head=np.asarray(E["head"]) * (1 - h) + (np.array([-13.0, 0, 0]) * (1 - k) + np.asarray(S["head"]) * k) * h, jaw=E["jaw"] * (1 - h) + (30 * (1 - k) + S["jaw"] * k) * h)
    for s in SIDES:
        c[s + "Arm"] = mix(s + "Arm", smooth((t - .09) / .25)) + np.array([-16, 14, -6, 40, 14, 12]) * coil
    for s, lands in ((foot, SECOND), (other, FIRST)):
        yaw = OUT[s] * (3 - g)
        if t >= lands:
            A, tip = run_foot(s, t - lands, body)
        elif s == foot:
            x = walk_foot(s, ENTRY[s])[0]
            roll = lambda q: OFF_ROLL[s] * smooth((q - .10) / (TOE_OFF - .10) * .62) / smooth(.62)
            at = lambda q: body.sole(s, x, ENTRY_A - root(q), roll(q), OUT[s] * 3)
            if t <= TOE_OFF:
                A, tip, yaw = at(t), roll(t), OUT[s] * 3
            else:
                A, tip = swing(s, (t - TOE_OFF) / (SECOND - TOE_OFF), SECOND - TOE_OFF, at(TOE_OFF), (at(TOE_OFF) - at(TOE_OFF - 1e-3)) / 1e-3, body.sole(s, WIDE[s], LAND_A[s], 0, OUT[s] * 2), RUN_V)
        else:                                                            # already in the air: the knee is driven up and the foot stamped down
            p0, tip0, _ = E[s + "Foot"]
            p1 = body.sole(s, WIDE[s], LAND_A[s], 0, OUT[s] * 2)
            q = [0, .09, .18, .27, FIRST]
            fa = CubicSpline(q, [-p0[1], -p0[1] - .12, .25, 1.05, -p1[1]], bc_type=((1, 0), (1, -RUN_V * .55)))
            fz = PchipInterpolator(q, [p0[2], p0[2] + .25, 2.15, 2.05, p1[2]])
            A, tip = np.array([p0[0] + (p1[0] - p0[0]) * smooth(t / FIRST), -float(fa(t)), float(fz(t))]), float(PchipInterpolator(q, [tip0, 14, 16, -6, 0])(t))
        c[s + "Foot"] = (A, tip, yaw)
    return c


launchL = lambda t, body: launch(t, body, "Left")
launchR = lambda t, body: launch(t, body, "Right")


# ---------------------------------------------------------------- 4. WHAT THE GAME DOES WITH THEM
# The flash can come at any moment of the walk.  He takes off from the foot that bears him then; the launch is blended in over FADE, and over CATCH
# the game brings Root to where that foot expects it, so the foot stays where it stands.
FADE, CATCH = .12, .20
# from this moment of the walk: the foot he takes off from, and where it stands (ahead, in the walk's own studs)
TAKE_OFF = [(0.0, "Left", .45), (1.36, "Right", 1.75), (2.78, "Left", 3.05), (4.50, "Right", 4.35), (5.86, "Left", 5.85)]


def take_off(t):
    _, foot, a = [x for x in TAKE_OFF if x[0] <= t % WALK_T][-1]
    return foot, a - WALK_V * (t % WALK_T) - ENTRY_A
