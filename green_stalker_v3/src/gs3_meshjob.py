"""Green Stalker V3 - mesh one piece from its field and save it (a worker for gs3_highdetail.py).

    bvenv/bin/python green_stalker_v3/src/gs3_meshjob.py PIECE VOXEL OUT.npz

PIECE is a body piece (Torso, LeftArm, RightArm, LeftLeg, RightLeg) or a comma list of head parts
(skull, mandible, cheeks, teeth_upper, teeth_lower, pupils).  Only numpy is used (no Blender), so
several pieces can be meshed at once in separate processes.  The npz holds, per piece k: k:V (world
metres, bind pose), k:F and k:at:<name> for each vertex attribute.
"""
import os, sys, time, resource
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import gs3_body as B
import gs3_head as H


def main(piece, h, out):
    t0 = time.time()
    res = {}
    body = {n: pc for n, b, pc in B.pieces()}
    if piece in body:
        V, F, at = B.build_piece(body[piece], h=h, verbose=False)
        res[piece] = (V, F, at)
    else:
        for k, (V, F, at) in H.build(h=h, verbose=False, only=set(piece.split(","))).items():
            res[k] = (B.head_to_world(V), F, at)
    arrays = {}
    for k, (V, F, at) in res.items():
        arrays[k + ":V"] = np.asarray(V, np.float64)
        arrays[k + ":F"] = np.asarray(F, np.int32)
        for a, v in at.items():
            arrays[k + ":at:" + a] = np.asarray(v)
    tmp = out + ".part.npz"
    np.savez(tmp, **arrays)
    os.replace(tmp, out)
    print(f"[gs3_meshjob] {piece}: " + ", ".join(f"{k} {len(r[1]):,} triangles" for k, r in res.items()) + f" ({time.time() - t0:.0f} s, peak memory {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.0f} MB)", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]), sys.argv[3])
