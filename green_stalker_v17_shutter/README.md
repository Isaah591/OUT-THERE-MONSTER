# Green Stalker V17: shutter close call (MOVEMENT PREVIEW 6, waiting for approval)

A rough motion to review the movement. **No final animation has been made yet**, and there is no FBX here.

* `preview/Rough_Movement.mp4`: the whole sequence at 60 frames a second, normal speed twice, then slowed down 4 times, running into the approved jumpscare
* `preview/Movement_Overview.png`: twelve moments, from the player's view and from the side
* `ShutterCloseCall_ReferenceScene.blend`: the rough motion itself, 60 frames a second, with the reference shutter, doorway and camera

The sequence itself is approved and unchanged. New in this one: 2.5 seconds from the catch to his face, a shutter that hardly moves while he holds it with one hand,
a fight that shows in his body instead, and a throw nine times as fast as anything the shutter does before it.

## The sequence (failed ending)

0.00 s is his first movement. The shutter has then been falling for 0.47 s, and he has not moved at all in that time.

| Time | Bottom edge | Moment |
|---|---|---|
| 0.00 s | 3.9 | Arms still hanging at rest |
| **0.05 s** | **2.0** | **The hit**: the shutter still falls at 38 studs/s, its full speed |
| 0.13 s | 1.77 | Its weight forces him down and drives his left leg out behind him |
| 0.13 to 1.70 s | 1.77 to 2.5 | The one-handed fight |
| 1.45 to 1.70 s | 2.5 to 2.45 | The second hand comes up while the first keeps holding |
| **1.70 s** | **2.45** | **The second hand has its grip** |
| 1.72 to 2.12 s | 2.5 to 7.7 | Thrown up from the very next frame (1/60 s): legs and hips, then back, then arms; faster and faster, up to 21 studs/s |
| 2.13 s | 8.1 | Fully open. He is stretched to his full height, his face comes down into the opening; both eyes from 2.28 s |
| 2.50 s | 8.1 | The approved jumpscare |

The strike lasts three frames of 1/60 s. In the first two the falling shutter hides his arm from the player, so the player goes from a resting arm to a hand that is already there.

The fight, bottom edge in studs. The height never differs by more than 0.5 studs from the catch, and it never sinks by more than 0.1 at a time:

| Time | 0.13 | 0.22 | 0.42 | 0.60 | 0.80 | 1.02 | 1.10 | 1.18 | 1.38 | 1.48 | 1.60 | 1.70 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Edge | 1.77 | 1.79 | 1.97 | 2.09 | 2.01 | 2.16 | 2.20 | 2.19 | 2.47 | 2.49 | 2.46 | 2.45 |

The work shows in his body: he gets his legs under it, heaves with back and shoulder, is dragged down, shifts his weight back, tries his legs again. Hips, chest, head and shoulder each travel
four to seven times as far as the shutter. Both feet stay planted; the back heel lifts as he strains.
The edge height of every frame is in `analysis/rough_motion_every_frame.json` (60 a second, frame 28 = 0.00 s); the game's shutter has to follow it.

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
* In the fight the player's camera (4.5 up) sees little more than his hand: with the edge at about 2 studs the shutter hides the rest of him. From a camera 2 to 3 studs up
  the working arm and both legs show as well, and his head stays hidden.

## Scale

The 1.238 is **not** in the FBX. It is applied once, on the armature object of this scene: shoulders 7.826, eyes 9.498, standing height 10.407 studs.

## Reference objects

Everything in the collection `REFERENCE_ONLY` is temporary and never goes into an FBX. Shutter 9.25 x 10.3 x 1.1, its centre 3 studs in front
of Root and 5.15 above its bottom edge; opening 8.1 high with a block above it; camera 5 studs from the shutter's centre, 4.5 up.

## Checks

* `src/check.py`: 22 of 22, over every frame before the jumpscare (`analysis/check.json`). Rig and meshes are those of `GreenStalkerV17.fbx`; nothing clips; no part of him
  moves until 0.05 s before the hit; no part of him comes to rest in the fight, not for 1/15 s; the palm never leaves the edge;
  the head is hidden from before the catch until 1/60 s before the shutter is fully open.
* The rig's own audit, 45 moments of the motion: all clean (`analysis/rig_limits.json`).
