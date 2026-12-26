# Green Stalker V17: shutter close call (MOVEMENT PREVIEW 5, waiting for approval)

A rough motion to review the movement. **No final animation has been made yet**, and there is no FBX here.

* `preview/Rough_Movement.mp4`: the whole sequence at 60 frames a second, normal speed twice, then slowed down 4 times, running into the approved jumpscare
* `preview/Movement_Overview.png`: twelve moments, from the player's view and from the side
* `ShutterCloseCall_ReferenceScene.blend`: the rough motion itself, 60 frames a second, with the reference shutter, doorway and camera

The sequence itself is approved and unchanged. New in this one: nothing announces the catch any more, the one-handed fight is restrained but never lets up,
and the throw is one heave that starts in the legs.

## The sequence (failed ending)

| Time | Bottom edge | Moment |
|---|---|---|
| 0.00 s | 8.1 | Stands close behind the doorway, arms hanging, his face hidden by the block above it |
| 0.40 s | 5.9 | Has not moved: arms at rest |
| 0.47 s | 3.9 | Still has not moved, 1/20 s before the hit |
| **0.52 s** | **2.0** | **The hit**: the shutter still falls at 38 studs/s, its full speed |
| 0.58 s | 1.65 | Its weight forces him down and drives his left leg out behind him |
| 0.58 to 1.67 s | see below | The one-handed fight |
| **1.67 s** | **3.4** | **The second hand grips**, while he is losing ground |
| 1.68 to 1.80 s | 3.55 to 7.2 | One heave from the very next frame (1/60 s): legs, then back, then arms |
| 1.82 s | 8.1 | Fully open, his face; both eyes from 1.87 s |
| 1.93 s | 8.1 | The approved jumpscare |

The strike lasts three frames of 1/60 s. In the first two the falling shutter hides his arm from the player, so the player goes from a resting arm to a hand that is already there.

The fight, bottom edge in studs (up = he gains, down = it pushes back), with a constant tremble of about 0.05 on top:

| Time | 0.58 | 0.77 | 0.87 | 0.98 | 1.03 | 1.13 | 1.17 | 1.23 | 1.27 | 1.33 | 1.48 | 1.57 | 1.63 | 1.67 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Edge | 1.65 | 2.2 | 2.5 | 2.2 | 2.0 | 2.45 | 2.4 | 2.85 | 2.8 | 3.2 | 3.8 | 3.6 | 3.45 | 3.4 |

When the shutter pushes, the load goes through him hand first, then chest, hips, head. When he pushes, legs and hips go first. Both feet stay planted; the back heel lifts as he strains.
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
* The block above the doorway starts at 8.1 studs, just above his shoulders (7.8). His hands end up there, a little above shoulder height; they cannot go further overhead without entering the wall.
* Opening as wide as the shutter and field of view 70 are assumptions.

## Scale

The 1.238 is **not** in the FBX. It is applied once, on the armature object of this scene: shoulders 7.826, eyes 9.498, standing height 10.407 studs.

## Reference objects

Everything in the collection `REFERENCE_ONLY` is temporary and never goes into an FBX. Shutter 9.25 x 10.3 x 1.1, its centre 3 studs in front
of Root and 5.15 above its bottom edge; opening 8.1 high with a block above it; camera 5 studs from the shutter's centre, 4.5 up.

## Checks

* `src/check.py`: 17 of 17, over every frame before the jumpscare (`analysis/check.json`). Rig and meshes are those of `GreenStalkerV17.fbx`; nothing clips; no part of him
  moves until 0.05 s before the hit; no part of him nor the shutter comes to rest in the fight, not for 1/15 s; the palm never leaves the edge;
  the head is hidden from 0.32 s until the shutter is fully open.
* The rig's own audit, 35 moments of the motion: all clean (`analysis/rig_limits.json`).
