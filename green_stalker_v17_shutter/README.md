# Green Stalker V17: shutter close call (MOVEMENT PREVIEW, waiting for approval)

Poses and a rough motion to review the movement. **No final animation has been made yet**, and there is no FBX here.
The first poses (deep crouch, hips at 2.3 to 2.9 studs) were rejected and are gone.

* `preview/Movement_Overview.png`: the five moments, the player's view and the side view
* `preview/Rough_Movement.mp4`: the order and timing, normal speed and then half speed, running into the approved jumpscare
* `ShutterCloseCall_ReferenceScene.blend`: frame 0 is the rest pose, frames 1 to 5 are the five moments

## The five moments (failed ending)

| Time | Bottom edge | Moment | Hips (standing 5.0) | Head seen by the player |
|---|---|---|---|---|
| 0.47 s | 4.1 | Catch: one hand, slight lean | 4.3 | nothing |
| 1.00 s | 4.4 | One-handed struggle (3.8 to 4.4) | 4.3 | nothing |
| 2.63 s | 5.4 | Second hand comes in | 4.2 | nothing |
| 3.00 s | 6.9 | Explosive two-handed lift | 4.8 | jaw only |
| 3.13 s | 8.1 | Thrown open | 4.7 | face and both eyes |

The safe ending will share the first two moments; its slip and slam are not blocked yet.

## Changed from the first brief: where he catches it

| | First brief | Now |
|---|---|---|
| Catch | 2.0 studs at 0.51 s | **4.1 studs at 0.47 s** (the same fall, stopped earlier) |
| One-handed struggle | 1.6 to 2.4 | **3.8 to 4.4** |
| One hand forces it up to | 4.0 or 5.0 | **5.3** |
| Thrown fully open | 2.90 to 3.10 s | 2.87 to 3.10 s |

Standing, the end of his hand hangs 2.9 studs above the floor, and the hand itself is about 1.5 studs thick.
The shutter at 2.0 studs is below that, so catching it there needs the deep crouch. At about 4 studs he can stand and lean.

## Known

* Until the shutter has come down past his face, 0.00 to 0.37 s, the player can still see part of his head. After that nothing of it until 3.00 s.
* The approved jumpscare stands taller (9.3 studs) than the opening (8.1). Moving through the doorway his head passes through the block for about two frames.
  The rough motion joins it at its 7th frame, with the head already past the block; his upper back still overlaps the block by 0.33 studs, then 0.21,
  then almost nothing. The player cannot see that. How the two join is still to be settled. The jumpscare file is unchanged.
* Walls 2 studs thick, opening as wide as the shutter and field of view 70 are assumptions.

## Scale

The 1.238 is **not** in the FBX. It is applied once, on the armature object of this scene: shoulders 7.826, eyes 9.498, standing height 10.407 studs.

## Reference objects

Everything in the collection `REFERENCE_ONLY` is temporary and never goes into an FBX. Shutter 9.25 x 10.3 x 1.1, its centre 3 studs in front
of Root and 5.15 above its bottom edge; opening 8.1 high with a block above it; camera 5 studs from the shutter's centre, 4.5 up.

## Checks

* `src/check.py`, the five moments: 31 of 31 (`analysis/check.json`). Rig and meshes are those of `GreenStalkerV17.fbx`, palms touch the edge, nothing clips, he stands, the head is hidden.
* `src/visible.py`, every frame before the jumpscare: nothing clips into the shutter, block, walls or floor (`analysis/rough_motion_every_frame.json`).
* The rig's own audit, the five moments: all clean (`analysis/rig_limits.json`).
