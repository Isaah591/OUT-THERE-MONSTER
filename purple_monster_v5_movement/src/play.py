"""The whole scene as the game plays it: walk, flash at any moment, launch, sprint.  Roblox blends every bone's own movement, so this does too."""
import numpy as np
import moves as Mv
from body import slerp


def blend(a, b, w):
    out = {}
    for n in a:
        m = np.eye(4)
        m[:3, :3] = slerp(a[n][:3, :3], b[n][:3, :3], w)
        m[:3, 3] = a[n][:3, 3] * (1 - w) + b[n][:3, 3] * w
        out[n] = m
    return out


def scene(body, t, flash, start=0.0):
    """-> what is on each bone, how far Root has come (studs), at t seconds; `start` is where in the walk he is at 0"""
    at = lambda f, x: body.basis(body.pose(f(x, body))[0])
    if t < flash:
        return at(Mv.walk, start + t), Mv.WALK_V * t
    u = t - flash
    foot, catch = Mv.take_off(start + flash)
    came = Mv.WALK_V * flash + catch * float(Mv.smooth(u / Mv.CATCH)) + Mv.root(u)
    if u >= Mv.LAUNCH_T:
        return at(Mv.sprint, Mv.EXIT[foot] + u - Mv.LAUNCH_T), came
    now = at(Mv.launchL if foot == "Left" else Mv.launchR, u)
    return (blend(at(Mv.walk, start + flash), now, u / Mv.FADE) if u < Mv.FADE else now), came


def world(body, basis):
    M = {}
    for n in body.names:
        u = body.up[n]
        M[n] = body.rest[n] @ basis[n] if u is None else M[u] @ np.linalg.inv(body.rest[u]) @ body.rest[n] @ basis[n]
    return M
