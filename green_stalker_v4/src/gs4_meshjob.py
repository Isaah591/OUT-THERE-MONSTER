"""Green Stalker V4 - mesh head pieces from gs4_head and save them (a worker for gs4_build.py).

    bvenv/bin/python green_stalker_v4/src/gs4_meshjob.py PIECES VOXEL OUT.npz

PIECES is a comma list of gs4_head pieces (skull, gum_upper, teeth_upper, eyes, pupils, mandible,
gum_lower, teeth_lower, tongue, cheeks).  Only numpy is used (no Blender), so several jobs can run at
once in separate processes.  The npz holds, per piece k: k:V (world metres, rest pose = the jaw
closed), k:F and k:at:<name> for each vertex attribute (the cheeks carry 'jaw', 0 = head, 1 = jaw).
"""
import os, sys, time, resource
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import gs4_head as H
import gs3_body as B


def main(pieces, h, out):
    t0 = time.time()
    res = H.build(h=h, verbose=False, only=set(pieces.split(",")))
    arrays = {}
    for k, (V, F, at) in res.items():
        arrays[k + ":V"] = np.asarray(B.head_to_world(V), np.float64)
        arrays[k + ":F"] = np.asarray(F, np.int32)
        for a, v in at.items():
            arrays[k + ":at:" + a] = np.asarray(v)
    tmp = out + ".part.npz"
    np.savez(tmp, **arrays)
    os.replace(tmp, out)
    print(f"[gs4_meshjob] {pieces}: " + ", ".join(f"{k} {len(r[1]):,} triangles" for k, r in res.items())
          + f" ({time.time() - t0:.0f} s, peak memory {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.0f} MB)", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]), sys.argv[3])
