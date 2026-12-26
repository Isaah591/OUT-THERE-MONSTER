# Green Stalker V17: shutter close calls (PREVIEW POSES, waiting for approval)

Still poses to review the positioning. **Neither animation has been made yet**, and there is no FBX here.

Start with `preview/Overview_all_poses.png`. The player's view of each pose at full size: `preview/PlayerView_*.png`.
`ShutterCloseCall_ReferenceScene.blend` is the scene: frame 0 is the rest pose, frames 1 to 5 are the poses.

## Scale

The 1.238 is **not** in the FBX. It is applied once, on the armature object of this scene. Bones and mesh keep the FBX's own size.

| | In the FBX | x 1.238 | Asked for |
|---|---|---|---|
| Shoulder joints above Root | 6.321 | **7.826** | 7.8 |
| Eyes above Root | 7.672 | **9.498** | 9.5 |
| Standing height | 8.406 | **10.407** | |

## Poses

| Frame | Time | Bottom edge | Pose | Rig audit |
|---|---|---|---|---|
| 1 | 0.51 s | 2.0 | Right-hand catch | clean |
| 2 | 1.70 s | 1.6 (the lowest of the 1.6 to 2.4 shake: the hardest case) | One-handed struggle | upper arm 3.6 cm into the thigh, limit 3.0 |
| 3 | 2.10 s | 2.8 | Safe ending, raised | clean |
| 4 | 2.60 s | 4.0 | Failed ending, second hand | clean |
| 5 | 2.60 s | 5.0 | The same at 5.0 | clean |

## Found while building it

* **The face is hidden while he holds the shutter one-handed.** From a camera 4.5 studs up and 5 studs away, the solid shutter hides everything
  higher than about 0.6 studs (edge at 2.0) or 1.8 studs (edge at 2.8), one stud ahead of Root. The player sees the hand, a foot and the gap.
  At 4.0 the mouth shows but not the eyes. At 5.0 both eyes are in view.
* **1.6 studs is too low for a flat palm.** The hand is a solid block: flat, it needs 1.66 to 1.77 studs between floor and shutter
  (`src/hand_gap.py`). At 1.6 it is tipped by about 10 degrees, with 0.6 studs of it under the edge.
* From the one-handed to the two-handed poses his feet move and he turns to face the shutter, so the failed ending needs a step.

## Reference objects

Everything in the collection `REFERENCE_ONLY` is temporary and never goes into an FBX. Shutter 9.25 x 10.3 x 1.1, its centre 3 studs in front
of Root and 5.15 above its bottom edge; opening 8.1 high with a block above it; camera 5 studs from the shutter's centre, 4.5 up.
Assumptions, not from the brief: walls 2 studs thick, opening as wide as the shutter, field of view 70 (Roblox's default), camera tilted down to the gap.

## Checks

`src/check.py` on the meshes as Blender deforms them: 21 of 21 (`analysis/check.json`): palms touch the edge, nothing goes into the shutter, floor,
block or walls by more than 0.05 studs, and the rig and meshes are those of `GreenStalkerV17.fbx`. Joints and skin: `analysis/rig_limits.json`.
