"""PurpleMonsterV5: turns a small set of readable controls into a pose of his own 20 bones.

Directions: he faces -y, +x is his left, z is up.  Controls speak of `ahead` (= -y), studs are the FBX's own (the game shows him 1.271 times as big).
Angles in degrees: pitch + leans forward, yaw + turns to his left, roll + leans to his left.

Nothing here assumes human proportions: every length, the feet (each one rolls over its own front edge) and both arms come from his rest pose.
"""
import numpy as np

ARM = "PurpleMonsterV5"
SIDES = ("Left", "Right")
SOLE = {"Left": (0.78, 1.00), "Right": (1.27, 0.51)}                     # how far the sole reaches ahead of and behind the ankle
OUT = {"Left": 1, "Right": -1}


def R(ax, deg):
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])


def turn(p):
    """pitch, yaw, roll -> rotation from the rest pose, in the world"""
    return R("z", p[1]) @ R("x", p[0]) @ R("y", p[2])


def slerp(A, B, t):
    """from A towards B"""
    D = A.T @ B
    a = np.arccos(np.clip((np.trace(D) - 1) / 2, -1, 1))
    if a < 1e-6:
        return A
    k = np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]]) / (2 * np.sin(a))
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return A @ (np.eye(3) + np.sin(a * t) * K + (1 - np.cos(a * t)) * K @ K)


def frame_of(d, n):
    """an upright set of axes from a direction and a hinge"""
    d = d / np.linalg.norm(d)
    n = n - d * (n @ d)
    n /= np.linalg.norm(n)
    return np.stack([d, n, np.cross(d, n)], 1)


class Body:
    def __init__(self, ao):
        self.names = [b.name for b in ao.data.bones]
        self.up = {b.name: b.parent.name if b.parent else None for b in ao.data.bones}
        self.rest = {b.name: np.array(b.matrix_local) for b in ao.data.bones}
        self.at = {n: m[:3, 3] for n, m in self.rest.items()}
        self.len = {s: (np.linalg.norm(self.at[s + "LowerLeg"] - self.at[s + "UpperLeg"]), np.linalg.norm(self.at[s + "Foot"] - self.at[s + "LowerLeg"])) for s in SIDES}
        self.ankle = {s: self.at[s + "Foot"][2] for s in SIDES}
        self.tips = {}                                                   # the outline of each hand and claw, for keeping them above the floor
        from scipy.spatial import ConvexHull
        for s in SIDES:
            o = next(x for x in ao.children if x.name.endswith(s + "Arm"))
            for n in ("Hand", "Claw"):
                g = o.vertex_groups[s + n].index
                v = np.array([x.co[:] for x in o.data.vertices if any(q.group == g and q.weight > .6 for q in x.groups)])
                self.tips[s + n] = v[ConvexHull(v).vertices]

    def sole(self, s, x, a, pitch, yaw=0, lift=0.0):
        """ankle, when the foot stands at x / ahead `a` (its ankle when flat) and has rolled by `pitch`: + over its front edge, - over its back edge"""
        front, back = SOLE[s]
        p = np.array([0, -front if pitch > 0 else back, -self.ankle[s]])
        D = R("z", yaw) @ R("x", pitch)
        return np.array([x, -a, self.ankle[s] + lift]) + R("z", yaw) @ p - D @ p

    def arm(self, s, v, D):
        flex, out, inw, elbow, wrist, claw = v
        o = OUT[s]
        D[s + "UpperArm"] = D["UpperTorso"] @ R("z", -o * inw) @ R("x", -flex) @ R("y", -o * out)
        D[s + "LowerArm"] = D[s + "UpperArm"] @ R("x", -elbow)
        D[s + "Hand"] = D[s + "LowerArm"] @ R("x", -wrist)
        D[s + "Claw"] = D[s + "Hand"] @ R("x", claw)

    def clear_floor(self, s, v, D, P, low=.16, soft=.10):
        """bends the elbow just enough that no claw goes through the floor; it eases in, so the arm never hits an invisible wall"""
        S = P["LowerTorso"] + D["LowerTorso"] @ (self.at["UpperTorso"] - self.at["LowerTorso"]) + D["UpperTorso"] @ (self.at[s + "UpperArm"] - self.at["UpperTorso"])

        def lowest(extra):
            E = {"UpperTorso": D["UpperTorso"]}
            self.arm(s, np.asarray(v, float) + [0, 0, 0, extra, 0, 0], E)
            p = S
            for a, b in (("UpperArm", "LowerArm"), ("LowerArm", "Hand")):
                p = p + E[s + a] @ (self.at[s + b] - self.at[s + a])
            tips = [(p + (E[s + "Hand"] @ (self.tips[s + "Hand"] - self.at[s + "Hand"]).T).T)[:, 2].min()] if s + "Hand" in self.tips else []
            c = p + E[s + "Hand"] @ (self.at[s + "Claw"] - self.at[s + "Hand"])
            return min(tips + [(c + (E[s + "Claw"] @ (self.tips[s + "Claw"] - self.at[s + "Claw"]).T).T)[:, 2].min()])
        z = lowest(0)
        if z > low + 6 * soft:
            return v
        goal = low + soft * np.log1p(np.exp((z - low) / soft))
        lo, hi = 0.0, 90.0
        for _ in range(22):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if lowest(m) < goal else (lo, m)
        return np.asarray(v, float) + [0, 0, 0, hi, 0, 0]

    def pose(self, c):
        """controls -> {bone: world matrix}, and how far each leg is stretched (1 = straight)"""
        D, P = {"Root": np.eye(3)}, {"Root": np.zeros(3)}
        x, a, z = c["hips"]
        D["LowerTorso"] = turn(c["pelvis"])
        P["LowerTorso"] = np.array([x, -a, z])
        D["UpperTorso"] = D["LowerTorso"] @ turn(c["chest"])
        head = turn(c["head"])                                           # the head keeps its own direction in the world, the neck goes half way
        D["Neck"] = slerp(D["UpperTorso"], head, c.get("neck", .5))
        D["Head"] = head
        D["Jaw"] = head @ R("x", c["jaw"]) @ R("z", c.get("jaw_side", 0))
        for s in SIDES:
            self.arm(s, self.clear_floor(s, c[s + "Arm"], D, P), D)
        for n in self.names:
            if n not in P and not n.endswith(("Leg", "Foot")):
                u = self.up[n]
                P[n] = P[u] + D[u] @ (self.at[n] - self.at[u])
        stretch = {}
        for s in SIDES:
            H = P["LowerTorso"] + D["LowerTorso"] @ (self.at[s + "UpperLeg"] - self.at["LowerTorso"])
            A, pitch, yaw = c[s + "Foot"]
            l1, l2 = self.len[s]
            d = A - H
            L = np.linalg.norm(d)
            stretch[s] = L / (l1 + l2)
            if L > .9995 * (l1 + l2):
                A = H + d * .9995 * (l1 + l2) / L
                d, L = A - H, .9995 * (l1 + l2)
            k = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
            fwd = R("z", yaw * .6 + c["pelvis"][1] * .4 + OUT[s] * 6) @ np.array([0, -1.0, 0])      # knees point a little outward
            u = d / L
            n = np.cross(u, fwd)
            n /= np.linalg.norm(n)
            f = np.cross(n, u)
            K = H + u * k + f * np.sqrt(max(l1 * l1 - k * k, 0))
            rest_n = np.array([-1.0, 0, 0]) if n[0] < 0 else np.array([1.0, 0, 0])
            for b, p, q, r0, r1 in ((s + "UpperLeg", H, K, self.at[s + "UpperLeg"], self.at[s + "LowerLeg"]), (s + "LowerLeg", K, A, self.at[s + "LowerLeg"], self.at[s + "Foot"])):
                D[b] = frame_of(q - p, n) @ frame_of(r1 - r0, rest_n).T
                P[b] = p
            D[s + "Foot"], P[s + "Foot"] = R("z", yaw) @ R("x", pitch), A
        M = {}
        for n in self.names:
            m = np.eye(4)
            m[:3, :3], m[:3, 3] = D[n] @ self.rest[n][:3, :3], P[n]
            M[n] = m
        return M, stretch

    def basis(self, M):
        """world matrices -> what goes on each bone"""
        out = {}
        for n in self.names:
            u = self.up[n]
            if u is None:
                out[n] = np.linalg.inv(self.rest[n]) @ M[n]
            else:
                out[n] = np.linalg.inv(np.linalg.inv(self.rest[u]) @ self.rest[n]) @ np.linalg.inv(M[u]) @ M[n]
        return out
