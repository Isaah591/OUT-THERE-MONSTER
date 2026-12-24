# Green Stalker V17: jumpscare V4

> **Replaced.** It stood close and stared instead of attacking. Use `green_stalker_v17_jumpscare_v5/` instead; this is kept for reference.

A 1.7-second one-shot built around the eyes. The face rushes at the player, stops right in front of them and does not look away. Replaces V3,
which shook too much and lost the eyes. The stalking walk is unchanged.

Watch `preview/JumpscareV4_player_view.mp4` (the animation alone, then with the camera shake, then slow motion) and
`preview/JumpscareV4_side_view.mp4`. The dark trees, the light and the blue figure are stand-ins for the preview only.

| Time | Beat | What happens |
|---|---|---|
| 0.00 - 0.10 s | Standing | The upright stalking posture. No preparation |
| 0.10 - 0.23 s | **Rush** | The whole monster is thrown at the camera, jaw wide open before it arrives |
| 0.23 - 0.37 s | **Impact** | The face fills the picture, a little too close, then settles. The jaw clacks half shut |
| 0.37 - 0.57 s | **Stare** | Both eyes on the player. The jaw opens again and the face creeps in |
| 0.57 - 0.73 s | Tick | One sharp 7-degree tilt of the head, and the jaw snaps |
| 0.73 - 0.90 s | **Thrust** | A sudden shove of the face at the camera, mouth wide |
| 0.90 - 1.10 s | Glare | It draws back a little, still staring, and the jaw slowly closes |
| 1.10 - 1.23 s | Tick | A small tilt the other way, and the jaw bites shut |
| 1.23 - 1.40 s | **Final thrust** | The back foot stamps forward and the face drives in |
| 1.40 - 1.70 s | **In your face** | It keeps coming, jaw working, one last tick, and ends closest of all with the mouth wide open and both eyes on the player |

## The eyes

The pupils are tiny and lie deep in the sockets, so both can be seen only from a narrow cone in front of the face. `src/eye_cone.py` measured it on
the model (`analysis/eye_cone.json`). The head is turned by calculation on every frame, so that the camera is inside that cone and the eyes point
straight at it. The eyes and the face themselves are not changed.

In the preview the pupils glow as Studio's Neon material does, with the faint red light in each socket that the V17 import guide describes (a PointLight on
each eye bone). It is an approximation. In Studio both have to be set up for the eyes to show like this in the dark.

## In Roblox

* **The model** is moved by the game: 4.25 studs forward between 0.10 s and 0.233 s, TweenService's **Quad, In**. Everything after that, the
  step included, is in the animation.
* **The player's camera** for the framing in the preview: 9.5 studs in front of where the model starts, 6.1 studs above the ground. During the rush it goes
  from looking 2 degrees up to 7.5 degrees up, and its field of view from 70 to 50. The eyes are only sure to be seen from here, so the
  script has to hold the camera there during the jumpscare.
* **The camera shake** is separate and optional: `scripts/JumpscareCameraShake.lua`. Three short jolts (impact and both thrusts), much smaller than V3's.
  The camera is still in between, so nothing disturbs the stare. The preview was shaken by this very file.

## Checked so far

* Both pupils in plain view of the camera on all 52 frames, by rays from the camera to every point of each pupil past the whole monster.
* The face never points more than 12 degrees away from the camera, tilts 8 degrees at most, and jerks three times in all. After the impact the head moves
  0.02 studs from side to side, against 0.5 to and fro and up and down.
* From the impact on the face fills the picture from top to bottom, and the head or the jaw is moving on every frame. It ends at its closest, 0.79 studs
  away, so Roblox does not cut the teeth off.
* On the original `GreenStalkerV17.fbx`, through two separate FBX readers: every vertex on all 52 frames within 0.01 mm of the
  Blender file; same 20 bones, mesh, weights and UVs (`analysis/verify.json`).
* Every frame passes the V17 rig's own audit (`analysis/rig_limits.json`).
* The shake script in a stand-in for Roblox: 12 of 12 tests, among them that the camera ends exactly where it began.
* **Not tested in Roblox Studio**, which cannot run where this was made.

`src/jumpscare.py` holds all the movement in one table (frame, value).
