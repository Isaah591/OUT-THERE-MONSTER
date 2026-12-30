"""Purple Monster V5 R4: closes every MeshPart where it was cut from its neighbour (shoulders, hips, neck, jaw), so that each is watertight like those of ASTRA R08 and Green Stalker V17.

A cap is the smallest skin across one border loop, made of the points that are already there. Where it still comes through the skin, `polish` repairs it with a few points of its own. It lies inside the body, so nothing of it should be seen; `outside` measures that.
"""
import numpy as np


def loops(f):
    """border loops of a triangle mesh, in the direction of its own triangles"""
    own = {}
    for t in f.tolist():
        for i in range(3): own[(t[i], t[(i + 1) % 3])] = t[(i + 2) % 3]
    edge = {e for e in own if (e[1], e[0]) not in own}; out = []
    while edge:
        a, b = start = next(iter(edge)); loop = []
        while True:
            edge.discard((a, b)); loop.append(a); c = own[(a, b)]                       # turn about b, triangle by triangle, to the next open edge
            while (c, b) in own: c = own[(c, b)]                                         # (b, c) is open when nothing owns (c, b)
            a, b = b, c
            if (a, b) == start: break
        out.append(loop)
    return out


def outwards(P, body):
    """for every pair of points of the line P: how much the straight line between them leaves the body (m2)"""
    n = len(P); i, j = np.triu_indices(n, 1); L = np.linalg.norm(P[i] - P[j], axis=1); out = np.zeros(len(i)); tree, pts, nor = body
    for t in (.12, .3, .5, .7, .88): q = P[i] * (1 - t) + P[j] * t; k = tree.query(q, workers=2)[1]; out += np.clip(((q - pts[k]) * nor[k]).sum(1) - .0004, 0, None)
    M = np.zeros((n, n)); M[i, j] = out / 5 * L; return M


def skin(P, taken, body, strict=1):
    """triangles (indices into P) of the smallest skin across the closed line P that keeps inside the body (the stricter, the longer the way round it accepts); `taken`: pairs of points already joined by an edge"""
    X = outwards(P, body) * 60 * strict; n = len(P); C = np.zeros((n, n)); K = np.zeros((n, n), int); no = np.zeros((n, n), bool)
    for a, b in taken: no[a, b] = no[b, a] = True
    for i in range(n): no[i, (i + 1) % n] = no[(i + 1) % n, i] = False
    for g in range(2, n):
        for i in range(n - g):
            j = i + g; k = np.arange(i + 1, j); u, w = P[k] - P[i], P[j] - P[i]; ar = np.linalg.norm(np.cross(u, w), axis=1) / 2; cost = C[i, k] + C[k, j] + ar + np.where(ar < 2e-7, 1., 0) + .002 * (w @ w)
            m = cost.argmin(); C[i, j] = cost[m] + (100. if no[i, j] and g < n - 1 else 0) + (X[i, j] if g < n - 1 else 0); K[i, j] = k[m]
    out, st = [], [(0, n - 1)]
    while st:
        i, j = st.pop()
        if j - i < 2: continue
        k = K[i, j]; out.append((i, k, j)); st += [(i, k), (k, j)]
    return np.array(out, int), C[0, n - 1] < 1


def caps(v, f, body, strict=1):
    """triangles that close the part (v, f), facing outwards from the part; body: tree, points and normals of the sculpt"""
    E = {tuple(sorted(e)) for t in f.tolist() for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}; out = []; info = []
    for L in loops(f):
        at = {p: i for i, p in enumerate(L)}
        if len(at) < len(L): raise SystemExit('a border touches itself')
        t, clean = skin(v[L], [(at[a], at[b]) for a, b in E if a in at and b in at], body, strict); t = np.array(L)[t][:, ::-1]; out.append(t); info.append((len(L), clean))      # against the direction of the part's own border
    return np.concatenate(out), info


def outside(v, f, c, samples=12, seed=0):
    """share of the cap area lying outside the closed body (v, f), and how far out (m)"""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    T = BVHTree.FromPolygons(v.tolist(), f.tolist(), all_triangles=True); rng = np.random.default_rng(seed); A = c; hits = []; ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1) / 2; bad = far = 0.
    for t, s in zip(A, ar):
        for r in rng.dirichlet((1.5, 1.5, 1.5), samples):
            p = Vector(r @ t); vote = 0
            for d in ((.36, .48, .8), (-.6, .64, -.48), (.8, -.6, .02)):
                q, n = p, 0; d = Vector(d).normalized()
                while n < 60:
                    h = T.ray_cast(q, d)
                    if h[0] is None: break
                    n += 1; q = h[0] + d * 1e-6
                vote += n % 2 == 0
            if vote >= 2: bad += s / samples; e = T.find_nearest(p)[3]; far = max(far, e); hits.append((e, s / samples))
    return bad / ar.sum(), far, hits


class Body:
    """depth of points below the skin of the closed body (v, f): positive inside, negative outside (m)"""
    def __init__(self, v, f):
        from mathutils.bvhtree import BVHTree
        self.T = BVHTree.FromPolygons(v.tolist(), f.tolist(), all_triangles=True); a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; self.out = 1 if (np.cross(a, b) * c).sum() > 0 else -1

    def depth(self, p):
        from mathutils import Vector
        p = Vector(p); vote = 0; near, n, _, e = self.T.find_nearest(p)
        if (p - near).dot(n) * self.out < -.999 * e: return e          # straight below a triangle: certainly inside
        for d in ((.36, .48, .8), (-.6, .64, -.48), (.8, -.6, .02)):
            q, n, d = p, 0, Vector(d).normalized()
            while n < 60:
                h = self.T.ray_cast(q, d)
                if h[0] is None: break
                n += 1; q = h[0] + d * 1e-6
            vote += n % 2
        return e if vote >= 2 else -e

    def tuck(self, p, deep=.0025):
        """p itself when it is deep enough, otherwise the point below the nearest skin (never past the middle of a thin wall)"""
        from mathutils import Vector
        q, n, _, _ = self.T.find_nearest(Vector(p)); n = n * self.out; h = self.T.ray_cast(q - n * 2e-5, -n); t = min(deep, .45 * h[3]) if h[0] is not None else deep; return np.array(p) if self.depth(p) >= t else np.array(q - n * t)


def bury(v, c, body, room, rounds=6, shortest=.006):
    """cap triangles c over the part's points v that come through the skin are divided, and the new points sunk into the body. Returns the points added and the new triangles; the border itself stays as it is."""
    P = [*map(np.array, v)]; C = [tuple(t) for t in c.tolist()]; B = np.array([(.8, .1, .1), (.1, .8, .1), (.1, .1, .8), (.45, .45, .1), (.45, .1, .45), (.1, .45, .45), (1 / 3, 1 / 3, 1 / 3), (.6, .3, .1), (.1, .6, .3), (.3, .1, .6)]); seen = {}; n0 = len(P)
    def shallow(t):
        if t not in seen:
            X = np.array([P[i] for i in t]); w = 0.
            for q, b in zip(B @ X, B): w = max(w, -body.depth(q) - .0001)
            seen[t] = w
        return seen[t]
    for r in range(rounds):
        own = {}
        for k, t in enumerate(C):
            for i in range(3): own.setdefault(tuple(sorted((t[i], t[(i + 1) % 3]))), []).append(k)
        bad = sorted((k for k in range(len(C)) if shallow(C[k]) > 0), key=lambda k: -shallow(C[k])); busy = set(); add = []
        if not bad: break
        for k in bad:
            if k in busy or len(C) + len(add) + 4 > room: continue
            t = C[k]; E = [(np.linalg.norm(P[t[i]] - P[t[(i + 1) % 3]]), i) for i in range(3)]; E = [(l, i) for l, i in sorted(E, reverse=True) if len(own[tuple(sorted((t[i], t[(i + 1) % 3])))]) == 2 and l > shortest]; done = False
            for l, i in E:
                a, b, o = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; j = next(x for x in own[tuple(sorted((a, b)))] if x != k)
                if j in busy: continue
                u = C[j]; z = next(x for x in u if x not in (a, b)); m = len(P); P.append(body.tuck((P[a] + P[b]) / 2)); busy |= {k, j}; add += [(a, m, o), (m, b, o), (b, m, z), (m, a, z)]; done = True; break
            if not done and np.linalg.norm(np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]])) > 4e-6: m = len(P); P.append(body.tuck(sum(P[i] for i in t) / 3)); busy.add(k); add += [(t[0], t[1], m), (t[1], t[2], m), (t[2], t[0], m)]
        C = [t for k, t in enumerate(C) if k not in busy] + add
        if not busy: break
    show = np.full(len(C), -1.); at = np.zeros((len(C), 3))                             # what still shows: how far out, and where
    n = 9; fine = np.array([(i + 1 / 3, j + 1 / 3, n - i - j - 2 / 3) for i in range(n) for j in range(n - i)]) / n
    for k, t in enumerate(C):
        X = np.array([P[i] for i in t])
        for q in fine @ X:
            e = -body.depth(q)
            if e > show[k]: show[k], at[k] = e, q
    return np.array(P[n0:]).reshape(-1, 3), np.array(C, int), show, at


def polish(v, f, c, x, body, room, seconds=150):
    """Lets less of a cap c (over the part's points v and its own points x) come through the skin, by small changes round the places where it does: an edge turned, an edge or a triangle divided with the new point sunk into the body, a point moved.
    A change is kept only when it makes less come out; the border and the part (v, f) stay as they are. room: triangles the cap may have. Returns the cap's points and triangles."""
    import heapq, time
    P = [*map(np.array, np.concatenate([v, x]).astype(float))]; n0 = len(v); T = {k: tuple(map(int, t)) for k, t in enumerate(c)}; top = len(T); B = np.array([(1 / 3, 1 / 3, 1 / 3), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8), (.46, .46, .08), (.46, .08, .46), (.08, .46, .46), (.55, .33, .12), (.12, .55, .33), (.33, .12, .55)])
    key = lambda a, b: (a, b) if a < b else (b, a); part = {key(t[i], t[(i + 1) % 3]) for t in f.tolist() for i in range(3)}; own = {}; know = {}; at = {}
    def join(k, t):
        T[k] = t
        for i in range(3): own.setdefault(key(t[i], t[(i + 1) % 3]), set()).add(k); at.setdefault(t[i], set()).add(k)
    def part_with(k):
        t = T.pop(k)
        for i in range(3): own[key(t[i], t[(i + 1) % 3])].discard(k); at[t[i]].discard(k)
    for k, t in list(T.items()): join(k, t)
    def cost(X):
        h = X.tobytes()
        if h not in know:
            u, w = X[1] - X[0], X[2] - X[0]; a = np.linalg.norm(np.cross(u, w)) / 2 * 1e6
            if a < .02: r = 50.          # nothing collapsed
            else:          # a large piece is felt all over, every 3 mm: with ten points a bulge between them went unnoticed
                e = np.array([-body.depth(q) for q in (B if a < 40 else grid(int(np.clip((a / 5) ** .5, 4, 24)))) @ X]) * 1000; r = a * float(np.where(e > -.05, 1 + np.clip(e, 0, None), 0).mean())          # lying exactly on the skin counts too: two surfaces in one place flicker
            know[h] = r
        return know[h]
    grids = {}
    def grid(k):
        if k not in grids: grids[k] = np.array([(i + 1 / 3, j + 1 / 3, k - i - j - 2 / 3) for i in range(k) for j in range(k - i)] + [(i + 2 / 3, j + 2 / 3, k - i - j - 4 / 3) for i in range(k - 1) for j in range(k - 1 - i)]) / k
        return grids[k]
    of = lambda t, move=None: cost(np.array([move[1] if move and i == move[0] else P[i] for i in t])); sunk = lambda p: [p] + [body.tuck(p, d) for d in (.0015, .004, .008)]; end = time.time() + seconds; heap = [(-of(t), k) for k, t in T.items()]; heapq.heapify(heap); tired = {}
    while heap and time.time() < end:
        c0, k = heapq.heappop(heap)
        if k not in T or c0 > -.05 or tired.get(k) == T[k]: continue
        t = T[k]; best = (-.01, None)
        for i in range(3):
            a, b, o = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; two = own[key(a, b)]
            if len(two) == 2:
                j = next(q for q in two if q != k); z = next(q for q in T[j] if q not in (a, b)); now = of(t) + of(T[j]); e = key(o, z)
                if e not in part and not own.get(e):
                    new = [(a, z, o), (z, b, o)]; g = sum(map(of, new)) - now
                    if g < best[0]: best = (g, ((k, j), new, None))
                if len(T) + 2 <= room:
                    m = len(P)
                    for q in sunk((P[a] + P[b]) / 2):
                        new = [(a, m, o), (m, b, o), (b, m, z), (m, a, z)]; g = sum(cost(np.array([q if y == m else P[y] for y in n])) for n in new) - now + .02
                        if g < best[0]: best = (g, ((k, j), new, q))
            if a >= n0:          # one of the cap's own points
                ring = at[a]; now = sum(of(T[q]) for q in ring); mid = np.mean([P[y] for q in ring for y in T[q] if y != a], 0)
                for q in sunk(P[a]) + sunk(mid) + sunk((P[a] + mid) / 2):
                    g = sum(of(T[y], (a, q)) for y in ring) - now
                    if g < best[0]: best = (g, (a, q))
        if len(T) + 2 <= room:
            m = len(P)
            for q in sunk(sum(P[y] for y in t) / 3):
                new = [(t[0], t[1], m), (t[1], t[2], m), (t[2], t[0], m)]; g = sum(cost(np.array([q if y == m else P[y] for y in n])) for n in new) - of(t) + .02
                if g < best[0]: best = (g, ((k,), new, q))
        if best[1] is None: tired[k] = t; continue
        tired.clear() if len(tired) > 400 else None
        if len(best[1]) == 2: a, P[best[1][0]] = best[1]; again = list(at[best[1][0]])
        else:
            old, new, q = best[1]
            if q is not None: P.append(np.array(q))
            for y in old: part_with(y)
            again = list(range(top, top + len(new))); [join(y, n) for y, n in zip(again, new)]; top += len(new)
        near = set(again) | {y for g in again for p in T[g] for y in at[p]}
        for y in near: tired.pop(y, None); heapq.heappush(heap, (-of(T[y]), y))
    C = np.array(list(T.values()), int); used = np.unique(C[C >= n0]); new = np.full(len(P), -1); new[:n0] = np.arange(n0); new[used] = n0 + np.arange(len(used)); return np.array([P[i] for i in used]).reshape(-1, 3), new[C]
