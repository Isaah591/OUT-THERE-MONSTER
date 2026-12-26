# Green Stalker V17: shutter close call (MOVEMENT PREVIEW 3, waiting for approval)

Poses and a rough motion to review the movement. **No final animation has been made yet**, and there is no FBX here.

* `preview/Rough_Movement.mp4`: the whole sequence, normal speed twice, then slowed down 3 times, running into the approved jumpscare
* `preview/Movement_Overview.png`: the five moments, from the player's view, from the side and from behind him
* `ShutterCloseCall_ReferenceScene.blend`: frame 0 is the rest pose, frames 1 to 5 are the five moments

## The sequence (failed ending)

| Time | Bottom edge | Moment | Hips (standing 5.0) | Head seen by the player |
|---|---|---|---|---|
| 0.00 s | 8.1 | Stands close behind the doorway | 5.0 | only the underside of the jaw |
| 0.53 s | 2.0 | Catch: reaches down with one arm | 4.0 | nothing |
| 1.00 s | 2.5 | One-handed struggle, forced up to 3.9, where it stalls | 4.2 | nothing |
| 1.50 s | 3.85 | Second hand grips: the trigger | 4.1 | nothing |
| 1.53 to 1.63 s | 4.2, 4.9, 5.85, 7.0 | Throws it up with both arms, from the very next frame | 4.1 to 4.8 | nothing |
| 1.67 s | 8.1 | Fully open | 4.8 | the face, both eyes at 1.73 s |
| 1.80 s | 8.1 | The approved jumpscare | | |

Before this: preview 1 squatted (hips 2.3 to 2.9), preview 2 caught the shutter at 4.1 studs and struggled on after the second hand.
The safe ending will share the catch and the struggle; its slip and slam are not blocked yet.

## Shutter heights for this version (studs, bottom edge)

| Time | 0.00 | 0.20 | 0.30 | 0.40 | 0.50 | 0.53 | 0.63 | 0.80 | 1.00 | 1.10 | 1.33 | 1.42 | 1.50 | 1.53 | 1.57 | 1.60 | 1.63 | 1.67 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Edge | 8.1 | 7.96 | 7.39 | 5.86 | 2.64 | 2.0 | 1.9 | 2.0 | 2.55 | 2.45 | 3.5 | 3.9 | 3.85 | 4.2 | 4.9 | 5.85 | 7.0 | 8.1 |

Up to the catch this is the fall from the first brief. A shake of up to 0.06 studs lies on top between 0.53 and 1.50 s.

## Known

* He bends from the hips and drops his right shoulder, with the left leg stretched back: he needs about 5.3 studs clear behind Root.
* At the start he stands about 1 stud closer to the shutter than Root, so that the block above the doorway hides his face. This depends on the
  wall's thickness (2 studs is an assumption) and on the player's camera (4.5 up, 5 studs from the shutter).
* The approved jumpscare stands taller (9.3 studs) than the opening (8.1). Moving through the doorway his head passes through the block for about two frames.
  The rough motion joins it at its 7th frame, with the head already past the block; his upper back still overlaps the block by 0.33 studs, then 0.21,
  then almost nothing. The player cannot see that. How the two join is still to be settled. The jumpscare file is unchanged.
* Opening as wide as the shutter and field of view 70 are assumptions.

## Scale

The 1.238 is **not** in the FBX. It is applied once, on the armature object of this scene: shoulders 7.826, eyes 9.498, standing height 10.407 studs.

## Reference objects

Everything in the collection `REFERENCE_ONLY` is temporary and never goes into an FBX. Shutter 9.25 x 10.3 x 1.1, its centre 3 studs in front
of Root and 5.15 above its bottom edge; opening 8.1 high with a block above it; camera 5 studs from the shutter's centre, 4.5 up.

## Checks

* `src/check.py`, the five moments: 32 of 32 (`analysis/check.json`). Rig and meshes are those of `GreenStalkerV17.fbx`, palms touch the edge, nothing clips, he stands, the head is hidden until the shutter is open.
* `src/visible.py`, every frame before the jumpscare: nothing clips into the shutter, block, walls or floor; no part of the head can be seen from 0.40 s until the shutter is fully open (`analysis/rough_motion_every_frame.json`).
* The rig's own audit, the five moments: all clean (`analysis/rig_limits.json`).
