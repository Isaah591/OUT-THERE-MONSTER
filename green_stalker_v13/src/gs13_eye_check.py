"""Green Stalker V13 - the eyes measured: the concept, V10 and V13 in the same frames (gs13_render's renders).

    bvenv/bin/python green_stalker_v13/src/gs13_eye_check.py      -> analysis/eye_check.json

Light is measured from the green and blue only (so the red pupils do not count), relative to the bone round
the eyes (the brighter quarter of the eye cameras' band: its 75th percentile).

* the dark round each pupil (within 6.8 cm of it), at the concept's own detail (the renders taken down to the
  concept's pixel size and back - its front view is small, its head detail less so - so its blur is not
  mistaken for a soft socket): how much is black (under 2 % of the bone's light), how much dim (2 to 10 %),
  against the concept's; and the fade - how far (cm) the light takes to climb from 2 % to 10 % going out
  from the black, averaged over up, down, in and out;
* the dark as rendered (V10 against V13, the full renders): each opening's dark - under 10 % of the bone,
  joined to its pupil - V13's share of V10's, and how much of V10's it covers;
* the ring round each pupil (0.4 to 1.5 cm from it, as seen: the eye's dark middle, the pupil left out): its mean light and its brightest tenth's (the
  pupils' surround - it must stay dark, so the pupils show without standing out more than V10's; the renders
  are 8-bit, so a black ring reads about 1 % of the bone's light, its floor), and each pupil: its peak red and
  where it is (the middle of its red);
* at the game distances (3 m and 4 m, a 1080p screen): the same dark and pupils, in screen pixels.
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
import gs13_render as G                     # the frames, the concept laid out, the renders' paths
R12 = G.R12

ROOT = G.ROOT
OUT = os.path.join(ROOT, "analysis", "eye_check.json")
SIDES = ("right", "left")                   # the creature's right (the picture's left) first


def lum(im):
    a = np.asarray(im.convert("RGB")).astype(float) / 255.0
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    return (0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]) / 0.7874


def red(im):
    a = np.asarray(im.convert("RGB")).astype(float)
    return a[..., 0] - 0.5 * (a[..., 1] + a[..., 2])


def bone_level(L, pp, k=1.0):
    ys = int(min(p[1] for p in pp) - 180 * k), int(max(p[1] for p in pp) + 160 * k)
    xs = int(pp[0][0] - 220 * k), int(pp[1][0] + 220 * k)
    return float(np.percentile(L[max(ys[0], 0):ys[1], max(xs[0], 0):xs[1]], 75))


def flood(mask, seed):
    """The part of mask joined to the seed pixel (4-neighbours)."""
    h, w = mask.shape
    out = np.zeros_like(mask)
    x, y = int(round(seed[0])), int(round(seed[1]))
    # the seed may sit on the red pupil (bright): start from the darkest point within 12 px of it
    best = None
    for dy in range(-12, 13):
        for dx in range(-12, 13):
            yy, xx = y + dy, x + dx
            if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and (best is None or dx * dx + dy * dy < best[0]):
                best = (dx * dx + dy * dy, yy, xx)
    if best is None:
        return out
    stack = [(best[1], best[2])]
    out[best[1], best[2]] = True
    while stack:
        yy, xx = stack.pop()
        for ny, nx in ((yy - 1, xx), (yy + 1, xx), (yy, xx - 1), (yy, xx + 1)):
            if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not out[ny, nx]:
                out[ny, nx] = True
                stack.append((ny, nx))
    return out


def dark_at_detail(im, pp, mm):
    """Black and dim (cm2) within 200 px of each pupil, and the fade (cm) - as the V13 review measured."""
    L = lum(im)
    h, w = L.shape
    bone = bone_level(L, pp)
    yy, xx = np.mgrid[0:h, 0:w]
    out = {}
    for side, (px, py) in zip(SIDES, pp):
        near = np.hypot(xx - px, yy - py) < 200
        rel = L / bone
        a02, a10 = int((rel < 0.02)[near].sum()), int((rel < 0.10)[near].sum())
        fades = []
        x0, y0 = int(round(px)), int(round(py))
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            r = {}
            for t in (0.02, 0.10):
                r[t] = None
                for s in range(26, 400):
                    x, y = x0 + dx * s, y0 + dy * s
                    if not (2 <= x < w - 2 and 2 <= y < h - 2):
                        break
                    if np.median(rel[y - 2:y + 3, x - 2:x + 3]) >= t:
                        r[t] = s * mm / 10.0
                        break
            if r[0.02] is not None and r[0.10] is not None and r[0.02] > 0.9:
                fades.append(r[0.10] - r[0.02])
        px2 = (mm / 10.0) ** 2
        out[side] = dict(black_cm2=round(a02 * px2, 1), dim_cm2=round((a10 - a02) * px2, 1),
                         fade_cm=round(float(np.mean(fades)), 2) if fades else None)
    return out


def dark_as_rendered(im, pp, mm, ring=(0.4, 1.5)):
    """Each opening's dark (under 10 % of the bone, joined to its pupil: cm2), the ring round each pupil
    (its median light, % of the bone) and the pupil's peak red."""
    L = lum(im)
    h, w = L.shape
    bone = bone_level(L, pp, im.width / 1000.0)
    rd = red(im)
    yy, xx = np.mgrid[0:h, 0:w]
    out, masks = {}, {}
    for side, (px, py) in zip(SIDES, pp):
        reg = flood(L / bone < 0.10, (px, py))
        r = np.hypot(xx - px, yy - py) * mm / 10.0                   # cm
        rg = (r >= ring[0]) & (r < ring[1])
        out[side] = dict(dark_cm2=round(float(reg.sum()) * (mm / 10.0) ** 2, 1),
                         ring_light_pct=round(100.0 * float(L[rg].mean()) / bone, 2),
                         ring_p90_pct=round(100.0 * float(np.percentile(L[rg], 90)) / bone, 2),
                         pupil_red=round(float(rd[r < 0.4].max()), 1))
        masks[side] = reg
    return out, masks


def compare(m10, m13):
    out = {}
    for s in SIDES:
        a, b = m10[s], m13[s]
        out[s] = dict(v13_share_of_v10=round(float(b.sum()) / max(1, a.sum()), 3),
                      v10_covered_pct=round(100.0 * float((a & b).sum()) / max(1, a.sum()), 1))
    return out


def main():
    res = {}
    lines = {"eyes": [], "sockets": [], "game": []}
    # 1. the eye cameras: the concept, V10 and V13
    for view, turned, name in (("front", False, "from the front"), ("off_front", True, "14 deg round")):
        cam = G.EYES[view]
        pp = R12.pupils_px("V10", cam, 1000)
        mm = cam[4] * 1000.0 / 1000                                  # mm a pixel at 1000 px
        f = G.DETAIL[view]
        con = G.concept_like(cam, 1000, turned)
        v10, v13 = G.ld(G.path_of("V10", "eyes", view)), G.ld(G.path_of("V13", "eyes", view))
        det = {"concept": dark_at_detail(con, pp, mm), "V10": dark_at_detail(G.degrade(v10, f), pp, mm),
               "V13": dark_at_detail(G.degrade(v13, f), pp, mm)}
        a10, k10 = dark_as_rendered(v10, pp, mm)
        a13, k13 = dark_as_rendered(v13, pp, mm)
        res[name] = dict(at_the_concepts_detail=det, as_rendered={"V10": a10, "V13": a13}, v13_dark_against_v10=compare(k10, k13))
        c = det["concept"]
        for s, sn in zip(SIDES, ("right eye", "left eye")):
            q = {v: det[v][s] for v in ("V10", "V13")}
            lines["eyes"].append(
                f"{name}, the {sn} (at the concept's detail, within 6.8 cm of the pupil): black {c[s]['black_cm2']} cm2 in the concept - V10 "
                f"{q['V10']['black_cm2'] / c[s]['black_cm2']:.2f}x, V13 {q['V13']['black_cm2'] / c[s]['black_cm2']:.2f}x; dim (2-10 % of the bone) {c[s]['dim_cm2']} cm2 - "
                f"V10 {q['V10']['dim_cm2'] / c[s]['dim_cm2']:.2f}x, V13 {q['V13']['dim_cm2'] / c[s]['dim_cm2']:.2f}x; the fade from bone to black: the concept "
                f"{c[s]['fade_cm']} cm, V10 {q['V10']['fade_cm']} cm, V13 {q['V13']['fade_cm']} cm.  As rendered, V13's dark {a13[s]['dark_cm2']} cm2 "
                f"({res[name]['v13_dark_against_v10'][s]['v13_share_of_v10']:.2f}x V10's)")
    # 2. the sockets closer: the ring round each pupil, and the pupils
    for side in ("right_eye", "left_eye"):
        for view, group in ((side, "eyes"), (side + "_14", "sockets")):
            cam = G.EYES[view] if group == "eyes" else G.SOCKETS[view]
            pp = R12.pupils_px("V10", cam, 1000)
            k = 0 if side == "right_eye" else 1
            mm = cam[4]
            out = {}
            for v in ("V10", "V13"):
                im = G.ld(G.path_of(v, group, view))
                L = lum(im)
                h, w = L.shape
                yy, xx = np.mgrid[0:h, 0:w]
                px, py = pp[k]
                r = np.hypot(xx - px, yy - py) * mm / 10.0
                # the bone: the brighter quarter of the frame (the rim and the face round it)
                bone = float(np.percentile(L, 75))
                rg = (r >= 0.4) & (r < 1.5)
                rd = red(im)
                near = r < 0.5
                pk = float(rd[near].max())
                sel = near & (rd > 0.5 * pk)                                 # the pupil: the middle of its red
                out[v] = dict(ring_light_pct=round(100.0 * float(L[rg].mean()) / bone, 2),
                              ring_p90_pct=round(100.0 * float(np.percentile(L[rg], 90)) / bone, 2),
                              ring_dark_share=round(float((L[rg] / bone < 0.02).mean()), 3),
                              pupil_px=[round(float(xx[sel].mean()), 1), round(float(yy[sel].mean()), 1)],
                              pupil_red=round(float(rd[r < 0.4].max()), 1))
            res[view] = out
            lines["sockets"].append(f"{G.VNAME[view]}: the ring 0.4-1.5 cm round the pupil - mean light V10 {out['V10']['ring_light_pct']} %, V13 "
                                    f"{out['V13']['ring_light_pct']} % of the bone's (its brightest tenth: V10 {out['V10']['ring_p90_pct']} %, V13 "
                                    f"{out['V13']['ring_p90_pct']} %); the pupil's peak red V10 {out['V10']['pupil_red']}, V13 {out['V13']['pupil_red']}, "
                                    f"at {out['V10']['pupil_px']} px in V10, {out['V13']['pupil_px']} in V13")
    # 3. the game distances
    for nm, (view, n) in G.GAME.items():
        pp = R12.pupils_px("V10", view, n)
        mm = view[4] * 1000.0 / n
        out = {}
        for v in ("V10", "V13"):
            im = G.ld(G.path_of(v, "game", nm))
            L = lum(im)
            bone = bone_level(L, pp, 0.34 / mm)              # (bone_level's box is in the eye cameras' 0.34 mm pixels)
            rd = red(im)
            yy, xx = np.mgrid[0:n, 0:n]
            o = {}
            for s, (px, py) in zip(SIDES, pp):
                r = np.hypot(xx - px, yy - py) * mm / 10.0
                near = r < 5.0
                o[s] = dict(black_px=int(((L / bone) < 0.02)[near].sum()), dim_px=int((((L / bone) >= 0.02) & ((L / bone) < 0.10))[near].sum()),
                            pupil_red=round(float(rd[r < 0.8].max()), 1))
            out[v] = o
        res[nm] = out
        lines["game"].append(f"{G.VNAME[nm]} ({mm:.1f} mm a pixel), within 5 cm of each pupil: black V10 {out['V10']['right']['black_px']} / "
                             f"{out['V10']['left']['black_px']} px, V13 {out['V13']['right']['black_px']} / {out['V13']['left']['black_px']} px; dim V10 "
                             f"{out['V10']['right']['dim_px']} / {out['V10']['left']['dim_px']} px, V13 {out['V13']['right']['dim_px']} / "
                             f"{out['V13']['left']['dim_px']} px (right / left eye); the pupils' peak red V10 {out['V10']['right']['pupil_red']} / "
                             f"{out['V10']['left']['pupil_red']}, V13 {out['V13']['right']['pupil_red']} / {out['V13']['left']['pupil_red']}")
    res["lines"] = lines
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1)
    for k, ls in lines.items():
        for l in ls:
            print(f"[gs13_eye_check] {k}: {l}")


if __name__ == "__main__":
    main()
