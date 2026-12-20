"""Green Stalker V17 final - the skeleton reference, written from the build's own numbers.

    python3 green_stalker_v17_final/src/gs17f_docs.py      (no Blender needed)

Reads analysis/game_model.json (gs17f_build.py).  Writes docs/RIG_HIERARCHY.md and docs/bones.csv.
"""
import os, json, csv

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUD = 0.28

CARRIES = {
    "Root": "nothing (no skin weight, as Roblox requires); the top of the hierarchy, on the floor at the origin",
    "LowerTorso": "the pelvis and the belly; blended into UpperTorso across the waist; the legs hang from it",
    "UpperTorso": "the chest, the hunched back and the shoulders; the arms and the neck hang from it",
    "Neck": "the neck (the torso skin blends UpperTorso > Neck > Head along it)",
    "Head": "the skull with its plates and eye sockets, the upper gum and teeth, the top of the cheek walls, the top of the neck",
    "Jaw": "the lower jaw, its gum and teeth, the tongue, the bottom of the cheek walls and part of the throat",
    "LeftEye": "the creature's own left eyeball and pupil (the image's right eye in a front view), turning on the eyeball's centre",
    "RightEye": "the creature's own right eyeball and pupil (the image's left eye in a front view), turning on the eyeball's centre",
    "UpperArm": "the upper arm with its shoulder dome (rigid; the dome turns inside the torso like a ball joint) and a rounded elbow knuckle reaching into the forearm",
    "LowerArm": "the forearm, with a rounded knuckle at each end (the elbow's reaches into the upper arm, the wrist's into the hand)",
    "Hand": "the blunt stump at the end of the arm, with a rounded wrist knuckle reaching into the forearm",
    "UpperLeg": "the thigh with its hip dome (rigid) and a rounded knee knuckle reaching into the shin",
    "LowerLeg": "the shin, with a rounded knuckle at each end (the knee's reaches into the thigh, the ankle's into the foot)",
    "Foot": "the plinth foot, with a rounded ankle knuckle reaching into the shin",
}

ARTICULATION = {
    "Root": "moves the whole creature (keep it still in clips)",
    "LowerTorso": "X: bend forward (+) / back (-); Y: turn the hips; location: lower the body (crouch)",
    "UpperTorso": "X: bend forward (+); Y: turn toward the creature's left (+); Z: lean toward its right (+)",
    "Neck": "X: nod forward (+); Y: turn left (+); Z: tilt right (+)",
    "Head": "X: nod forward (+); Y: turn left (+); Z: tilt right (+)",
    "Jaw": "X: open (+); V17 C's own positions are +18 (partly open) and +40 (fully open)",
    "LeftEye": "Z: look toward the creature's left (-) / right (+); X: look down (+) / up (-)",
    "RightEye": "Z: look toward the creature's left (-) / right (+); X: look down (+) / up (-)",
    "UpperArm": "X: swing forward (-) / back (+); Z: raise out to the side (- for the left arm, + for the right); Y: twist",
    "LowerArm": "X: bend the elbow (-)",
    "Hand": "X: bend the stump forward (-) / back (+)",
    "UpperLeg": "X: swing forward (-) / back (+); Z: swing out to the side (- for the left leg, + for the right)",
    "LowerLeg": "X: bend the knee (+)",
    "Foot": "X: tip the toe down (+) / up (-)",
}


def key(name):
    for side in ("Left", "Right"):
        if name.startswith(side) and name not in ("LeftEye", "RightEye"):
            return name[len(side):]
    return name


def main():
    G = json.load(open(os.path.join(ROOT, "analysis", "game_model.json")))
    bones = G["bones"]
    kids = {}
    for b in bones:
        kids.setdefault(b["parent"], []).append(b["name"])

    def tree(n, pre="", last=True, top=True):
        lines = [(n if top else pre + ("└─ " if last else "├─ ") + n)]
        ch = kids.get(n, [])
        for i, c in enumerate(ch):
            lines += tree(c, pre + ("" if top else ("   " if last else "│  ")), i == len(ch) - 1, False)
        return lines
    ms = G["meshparts"]
    L = ["# Green Stalker V17 final - skeleton", "",
         "Written by `src/gs17f_docs.py` from `analysis/game_model.json` (the numbers the build measured on the rig itself).", "",
         f"{len(bones)} bones.  Units: studs (1 stud = {STUD} m); the creature is {G['height_studs']} studs ({G['height_m']} m) tall.  "
         "Coordinates below are Blender's (x = the creature's left, y = toward its back, z = up); in the FBX they are "
         "converted to Roblox's frame (Y up, the creature facing -Z).", "",
         "\"Left\" and \"Right\" in bone names are the creature's own sides, as in Roblox's own rigs: `LeftEye` is the "
         "eye on the creature's left, which is **the right eye in a front view** of its face; `RightEye` is the left one "
         "in a front view.", "",
         "```", *tree("Root"), "```", "",
         "## Bones", "",
         "| # | Bone | Parent | Joint position (studs) | Length (studs) | Carries | Turns (about the bone's own axes, degrees) |",
         "|---|---|---|---|---|---|---|"]
    rows = []
    for i, b in enumerate(bones, 1):
        k = key(b["name"])
        h = b["head_studs"]
        L.append(f"| {i} | `{b['name']}` | {('`' + b['parent'] + '`') if b['parent'] else '-'} | ({h[0]:.3f}, {h[1]:.3f}, {h[2]:.3f}) | "
                 f"{b['length_studs']:.3f} | {CARRIES[k]} | {ARTICULATION[k]} |")
        rows.append(dict(index=i, bone=b["name"], parent=b["parent"] or "", head_x=f"{h[0]:.4f}", head_y=f"{h[1]:.4f}", head_z=f"{h[2]:.4f}",
                         tail_x=f"{b['tail_studs'][0]:.4f}", tail_y=f"{b['tail_studs'][1]:.4f}", tail_z=f"{b['tail_studs'][2]:.4f}",
                         length_studs=f"{b['length_studs']:.4f}", carries=CARRIES[k], turns=ARTICULATION[k]))
    L += ["", "Every bone's local Y runs from its joint to its tail; local X points to the creature's left, square to the bone "
          "(bones that themselves run sideways keep local Z up).  So every joint bends about X: an arm or leg hanging down "
          "swings forward with -X; elbows bend with -X, knees with +X.  The bones are not connected: each has its own "
          "transform, as Roblox reads them.", "",
          "## Which bones move each MeshPart", "",
          "| MeshPart | Triangles | Pieces | Bones | Most bones on one vertex |", "|---|---|---|---|---|"]
    for n, d in ms.items():
        L.append(f"| `{n}` | {d['triangles']:,} | {', '.join(d['pieces'])} | {', '.join(d['bones'])} | {d['weights']['max_influences']} |")
    L += ["", "How the skin works:", "",
          "* **Rigid** (weight 1 on one bone, so they never stretch): the skull, the upper and lower gums and teeth, the lower "
          "jaw, the tongue, the eyeballs and pupils, and every limb segment.  Each arm is cut at the elbow and the wrist, each "
          "leg at the knee and the ankle; at every cut both segments end in a rounded knuckle, covered in the crust texture, "
          "which sits hidden inside the other segment at rest; as the joint bends, the two knuckles fill the outside of the "
          "bend - no gap, no flat cut face, no stretching (the approach of ASTRA R08 v2's armoured joints).",
          "* **Smooth**: the torso and neck are one skin - LowerTorso blended into UpperTorso across the waist, then "
          "UpperTorso > Neck > Head up the neck - and the throat under the lower jaw follows the Jaw part of the way, so "
          "the opening jaw does not sink into it.  The cheek walls keep V17 C's own blend from the Head (top) to the Jaw "
          "(bottom).",
          "* At most 4 bones on any vertex, every vertex weighted, weights summing to 1, nothing on Root.", ""]
    ck = G.get("checks", {})
    if ck:
        L += ["## Checks made by the build", ""]
        jp = ck.get("jaw_positions_vs_v17c_rig", {})
        if jp:
            L += ["The game's Jaw bone turned as V17 C's own `Jaw_Positions` action turns V17 C's, against V17 C's rig posing the "
                  "high-detail lower jaw (distance from each game vertex to the high-detail surface):", "",
                  "| Position | Degrees | Median | 95th percentile | Median with the opposite sign |", "|---|---|---|---|---|"]
            for nm, d in jp.items():
                L.append(f"| {nm} | {d['degrees']:.1f} | {d['median_mm']} mm | {d['p95_mm']} mm | {d['opposite_sign_median_mm']} mm |")
            L.append("")
        a, b = ck.get("jaw_into_torso_without_throat_share"), ck.get("jaw_into_torso_with_throat_share")
        if a and b:
            L += [f"The fully opened jaw against the torso: without the throat following the jaw, {a['vertices_inside']} lower-jaw "
                  f"vertices sink up to {a['deepest_cm']} cm into the throat; with it, {b['vertices_inside']} vertices, up to "
                  f"{b['deepest_cm']} cm.", ""]
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
    open(os.path.join(ROOT, "docs", "RIG_HIERARCHY.md"), "w").write("\n".join(L) + "\n")
    with open(os.path.join(ROOT, "docs", "bones.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("[gs17f_docs] wrote docs/RIG_HIERARCHY.md and docs/bones.csv")


if __name__ == "__main__":
    main()
