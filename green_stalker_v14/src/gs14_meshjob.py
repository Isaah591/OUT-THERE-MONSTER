"""Green Stalker V14 - mesh head pieces from gs14_head and save them (a worker for gs14_build.py; V11's, which
was V10's).  The exploration is gs14_head's (env GS14_EXPLORATION, passed on by gs14_build).

    bvenv/bin/python green_stalker_v14/src/gs14_meshjob.py PIECES VOXEL OUT.npz

PIECES is a comma list of gs14_head pieces (skull, gum_upper, teeth_upper, eyes, pupils, mandible,
gum_lower, teeth_lower, tongue, cheeks).  Only numpy is used (no Blender).  V10: the skull's field and
its tags are evaluated in NPROC forked worker processes (env GS14_NPROC, default 4) - the same values,
point for point, as one process gives, in about a quarter of the time.  The npz holds, per piece k: k:V
(world metres, rest pose = the jaw closed), k:F and k:at:<name> for each vertex attribute (the cheeks
carry 'jaw', 0 = head, 1 = jaw).
"""
import os, sys, time, resource
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import multiprocessing as mp
import gs14_head as H
import gs3_body as B
import gs3_sdf as S

NPROC = int(os.environ.get("GS14_NPROC", "4"))
POOL = None


def _field(P):
    return H.skull_field(P, 1.0)


def _tags(a):
    return H.skull_tags(a[0], a[1])


def skull(h):
    """The skull as gs14_head.build makes it (its field meshed, cleaned, its largest part, its tags), the
    field and the tags evaluated in the pool."""
    V, F = S.mesh_field(lambda P: np.concatenate(POOL.map(_field, np.array_split(P, NPROC * 2))), *H.SKULL_BOX, h, verbose=False)
    V, F = H.largest(*S.clean(V, F))
    N = S.vertex_normals(V, F)
    idx = np.array_split(np.arange(len(V)), NPROC * 4)
    parts = POOL.map(_tags, [(V[i], N[i]) for i in idx])
    return V, F, {k: np.concatenate([q[k] for q in parts]) for k in parts[0]}


def main(pieces, h, out):
    global POOL
    t0 = time.time()
    pieces = set(pieces.split(","))
    res = {}
    if "skull" in pieces and NPROC > 1:
        H.cavities()                              # (cached before the fork)
        POOL = mp.get_context("fork").Pool(NPROC)
        res["skull"] = skull(h)
        POOL.close()
        pieces.discard("skull")
    if pieces:
        res.update(H.build(h=h, verbose=False, only=pieces))
    arrays = {}
    for k, (V, F, at) in res.items():
        arrays[k + ":V"] = np.asarray(B.head_to_world(V), np.float64)
        arrays[k + ":F"] = np.asarray(F, np.int32)
        for a, v in at.items():
            arrays[k + ":at:" + a] = np.asarray(v)
    tmp = out + ".part.npz"
    np.savez(tmp, **arrays)
    os.replace(tmp, out)
    print(f"[gs14_meshjob] {pieces}: " + ", ".join(f"{k} {len(r[1]):,} triangles" for k, r in res.items())
          + f" ({time.time() - t0:.0f} s, peak memory {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.0f} MB)", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]), sys.argv[3])
