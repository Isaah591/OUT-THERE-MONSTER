# Green Stalker V17: shutter close call (MOVEMENT PREVIEW 7, waiting for approval)

A rough motion to review the movement, now with both endings. **No final animation has been made yet**, and there is no FBX here.

* `preview/Storyboard.png`: twenty moments: the shared catch and push, then each ending, from the player's view and from the side
* `preview/A_PlayerWins.mp4`, `preview/B_MonsterWins.mp4`: each ending at 60 frames a second, normal speed twice, then slowed down 4 times; B runs into the approved jumpscare
* `ReferenceScene_A_PlayerWins.blend`, `ReferenceScene_B_MonsterWins.blend`: the rough motion itself, 60 frames a second, with the reference shutter, doorway and camera

New in this one: the shutter only ever rises while he pushes, slowly, never stopping and never sinking; both endings; and a throw that lets go of the shutter and finishes with his arms overhead.

## The part both endings share

0.00 s is his first movement. The shutter has then been falling for 0.47 s, and he has not moved at all in that time.

| Time | Bottom edge | Moment |
|---|---|---|
| 0.00 s | 3.9 | Arms still hanging at rest |
| **0.05 s** | **2.0** | **The hit**: the shutter still falls at 38 studs/s, its full speed, and his hand arrives in the same frame |
| 0.13 s | 1.87 | Stopped: it has pushed him down by 0.13 studs and his left leg out behind him |
| 0.13 to 1.2 s | 1.87 to 2.7 | One arm forces it up in three heaves that run into each other: legs first, then back, then shoulder |

Up to 1.2 s the two endings are the same, frame by frame. The game has to know by then who wins.

In the strike the falling shutter hides his arm from the player in the two frames before the hit, so the player goes from a resting arm to a hand that is already there.

The edge, in studs, while he pushes (0.23 to 1.5 studs a second, never zero, never down):

| Time | 0.13 | 0.33 | 0.50 | 0.67 | 0.83 | 1.00 | 1.17 | 1.27 | 1.40 | 1.53 | 1.65 | 1.70 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Edge | 1.87 | 1.93 | 2.07 | 2.18 | 2.32 | 2.47 | 2.63 | 2.77 | 2.88 | 3.02 | 3.15 | 3.20 (B only) |

## Ending A: the player wins

| Time | Bottom edge | Moment |
|---|---|---|
| 1.2 to 1.65 s | 2.7 to 3.14 | Still pushing with one hand, which works its way towards the edge |
| **1.65 s** | **3.14** | **His hand slips off**. The other hand never touches the shutter |
| 1.67 to 1.83 s | 3.1 to 0.5 | The shutter drops from the next frame on; the push he was giving it throws him back |
| **1.85 s** | **0** | **Slammed shut** |
| 1.85 to 2.5 s | 0 | He staggers back, then stands behind it, arms hanging |

## Ending B: the monster wins

| Time | Bottom edge | Moment |
|---|---|---|
| 1.35 to 1.70 s | 2.8 to 3.2 | The second hand comes up while the first keeps pushing; the shutter rises all the time |
| **1.70 s** | **3.2** | **The second hand has its grip** |
| 1.72 to 1.93 s | 3.2 to 6.2 | Thrown up from the very next frame (1/60 s): legs and hips, then back, then arms |
| 1.93 s | 6.2 | It leaves his hands, flying upwards |
| **2.00 s** | **8.1** | **Fully open**, at 30 studs/s: 20 times as fast as it ever rose in the push. His arms fly on overhead |
| 2.12 s | 8.1 | Arms stretched overhead, whole body long |
| 2.27 s | 8.1 | His face comes down into the opening: both eyes |
| 2.50 s | 8.1 | The approved jumpscare |

The edge height of every frame is in `analysis/rough_motion_every_frame_*.json` (60 a second, frame 28 = 0.00 s); the game's shutter has to follow it.

## Known

* He needs about 5.3 studs clear behind Root, for the leg stretched back.
* At the start he stands about 1 stud closer to the shutter than Root, so that the block above the doorway hides his face. This depends on the
  wall's thickness (2 studs is an assumption) and on the player's camera (4.5 up, 5 studs from the shutter).
* The approved jumpscare stands taller (9.3 studs) than the opening (8.1). Moving through the doorway his head passes through the block for about two frames.
  The rough motion joins it at its 7th frame, with the head already past the block; his upper back still overlaps the block by 0.33 studs, then 0.21,
  then almost nothing. The player cannot see that. How the two join is still to be settled. The jumpscare file is unchanged.
* The catch and the throw happen within a few hundredths of a second: the final animations need keys at 60 a second there.
* In the throw the shutter leaves his hands at 6.2 studs, and his arms follow through overhead on his own side of the wall. Behind the doorway that takes 12.4 studs of free height.
* Opening as wide as the shutter and field of view 70 are assumptions.
* In the push the player's camera (4.5 up) sees little more than his hand: with the edge at 2 to 3 studs the shutter hides the rest of him. From a camera 2 to 3 studs up
  the working arm and both legs show as well, and his head stays hidden.

## Scale

The 1.238 is **not** in the FBX. It is applied once, on the armature object of this scene: shoulders 7.826, eyes 9.498, standing height 10.407 studs.

## Reference objects

Everything in the collection `REFERENCE_ONLY` is temporary and never goes into an FBX. Shutter 9.25 x 10.3 x 1.1, its centre 3 studs in front
of Root and 5.15 above its bottom edge; opening 8.1 high with a block above it; camera 5 studs from the shutter's centre, 4.5 up.

## Checks

* `src/check.py`, over every frame before the jumpscare: ending A 21 of 21, ending B 24 of 24 (`analysis/check_*.json`). Rig and meshes are those of `GreenStalkerV17.fbx`; nothing clips;
  no part of him moves until 0.05 s before the hit; the shutter rises in every single frame of the push and no part of him stops; the palm never leaves the edge until the slip or the release;
  the head is hidden from before the catch until 1/60 s before the shutter is fully open (B), or for good (A).
* The rig's own audit, 66 moments of both endings: all clean (`analysis/rig_limits.json`).
