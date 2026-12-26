# Green Stalker V17: shutter close call (MOVEMENT PREVIEW 4, waiting for approval)

A rough motion to review the movement. **No final animation has been made yet**, and there is no FBX here.

* `preview/Rough_Movement.mp4`: the whole sequence at 60 frames a second, normal speed twice, then slowed down 4 times, running into the approved jumpscare
* `preview/Movement_Overview.png`: twelve moments, from the player's view and from the side
* `ShutterCloseCall_ReferenceScene.blend`: the rough motion itself, 60 frames a second, with the reference shutter, doorway and camera

The overall sequence was approved with preview 3. New in this one: the catch is an interception, and the one-handed fight never lets up.

## The sequence (failed ending)

| Time | Bottom edge | Moment |
|---|---|---|
| 0.00 s | 8.1 | Stands close behind the doorway, his face hidden by it |
| 0.40 s | 5.9 | Still upright, right arm drawn back, while the shutter falls past |
| 0.48 s | 3.3 | His arm drives down beside the shutter, at up to 65 studs/s |
| **0.52 s** | **2.0** | **The hit**: the shutter still falls at 38 studs/s, its full speed |
| 0.58 s | 1.65 | Its weight drives him down before he stops it |
| 0.58 to 1.67 s | see below | The one-handed fight |
| **1.67 s** | **3.6** | **The second hand grips**, while the shutter is gaining on him |
| 1.68 to 1.80 s | 3.75 to 7.2 | Thrown up with both arms, from the very next frame (1/60 s) |
| 1.82 s | 8.1 | Fully open, his face; both eyes from 1.88 s |
| 1.93 s | 8.1 | The approved jumpscare |

The fight, bottom edge in studs (up = he gains, down = it shoves back), with a constant tremble of about 0.05 on top:

| Time | 0.58 | 0.65 | 0.70 | 0.80 | 0.87 | 0.98 | 1.05 | 1.17 | 1.23 | 1.35 | 1.42 | 1.52 | 1.58 | 1.63 | 1.67 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Edge | 1.65 | 2.05 | 1.8 | 2.6 | 2.1 | 3.0 | 2.5 | 3.4 | 2.85 | 3.8 | 3.25 | 4.0 | 3.55 | 3.75 | 3.6 |

Both feet stay planted from the hit until the throw. Each shove goes through him in turn: hand, chest, hips, head, free arm.
The edge height of every frame is in `analysis/rough_motion_every_frame.json` (60 a second); the game's shutter has to follow it.

The safe ending will share the catch and the fight; its slip and slam are not blocked yet.

## Known

* He needs about 5.3 studs clear behind Root, for the leg stretched back.
* At the start he stands about 1 stud closer to the shutter than Root, so that the block above the doorway hides his face. This depends on the
  wall's thickness (2 studs is an assumption) and on the player's camera (4.5 up, 5 studs from the shutter).
* The approved jumpscare stands taller (9.3 studs) than the opening (8.1). Moving through the doorway his head passes through the block for about two frames.
  The rough motion joins it at its 7th frame, with the head already past the block; his upper back still overlaps the block by 0.33 studs, then 0.21,
  then almost nothing. The player cannot see that. How the two join is still to be settled. The jumpscare file is unchanged.
* The catch and the throw happen within a few hundredths of a second: the final animations need keys at 60 a second there.
* Opening as wide as the shutter and field of view 70 are assumptions.

## Scale

The 1.238 is **not** in the FBX. It is applied once, on the armature object of this scene: shoulders 7.826, eyes 9.498, standing height 10.407 studs.

## Reference objects

Everything in the collection `REFERENCE_ONLY` is temporary and never goes into an FBX. Shutter 9.25 x 10.3 x 1.1, its centre 3 studs in front
of Root and 5.15 above its bottom edge; opening 8.1 high with a block above it; camera 5 studs from the shutter's centre, 4.5 up.

## Checks

* `src/check.py`: 16 of 16, over every frame before the jumpscare (`analysis/check.json`). Rig and meshes are those of `GreenStalkerV17.fbx`; nothing clips; the hand
  slides under the shutter 1/30 s before the hit at the earliest, still falling; nothing comes to rest in the fight, not for 1/15 s; the palm never leaves the edge;
  the head is hidden from 0.32 s until the shutter is fully open.
* The rig's own audit, 34 moments of the motion: all clean (`analysis/rig_limits.json`).
