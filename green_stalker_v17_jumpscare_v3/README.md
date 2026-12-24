# Green Stalker V17: jumpscare V3

> **Replaced.** It shook too much and the eyes were lost. Use `green_stalker_v17_jumpscare_v5/` instead; this is kept for reference.

A 1.8-second one-shot. It rushes into the player's face and then tears at it. Replaces V2, which arrived and held still.
The stalking walk is unchanged.

Watch `preview/JumpscareV3_player_view.mp4` (the animation alone, then with the camera shake, then slow motion) and
`preview/JumpscareV3_side_view.mp4`. The dark trees, the light and the blue figure are stand-ins for the preview only.

| Time | Beat | What happens |
|---|---|---|
| 0.00 - 0.10 s | Standing | The upright stalking posture. No preparation |
| 0.10 - 0.23 s | **Rush** | The whole monster is thrown at the camera, jaw wide open before it arrives |
| 0.23 - 0.37 s | **Slam** | It hits, overshoots, throws its head up and its jaw clacks half shut |
| 0.37 - 0.57 s | **Wrench** | Torso and skull are wrenched to one side and then right across to the other, 64 degrees in 0.07 s. One arm goes up beside the camera |
| 0.57 - 0.67 s | Hitch | It jams there, crooked, jaw trembling |
| 0.67 - 0.87 s | **Bite** | It lunges mouth first, the jaw clamps down and is ripped open again. The other arm is raised |
| 0.87 - 1.23 s | **Frenzy** | Uneven jerks from side to side while the arms claw down past the camera in turn. The front foot stamps |
| 1.23 - 1.37 s | Stare | A split second of looking at the player with both red eyes, jaw half shut |
| 1.37 - 1.80 s | **Final thrust** | The back foot stamps forward and the whole body drives in, three more jerks, ending closest of all with the mouth wide open |

## In Roblox

* **The model** is moved by the game, exactly as for V2: 4.25 studs forward between 0.10 s and 0.233 s, TweenService's **Quad, In**. Everything
  after that, the step included, is in the animation.
* **The player's camera** for the framing in the preview: 9 studs in front of where the model starts, 5.9 studs above the ground, 70-degree field
  of view, looking level before the rush and 12 degrees up after it.
* **The camera shake** is separate: `scripts/JumpscareCameraShake.lua`. Eight short bursts on the hits, strongest at the impact, camera still in
  between, over before the clip ends. It follows the animation's own clock and only ever touches the camera. The preview was shaken by this very file.

## Checked so far

* On the original `GreenStalkerV17.fbx`, through two separate FBX readers: every vertex on all 55 frames within 0.008 mm of the
  Blender file; same 20 bones, mesh, weights and UVs (`analysis/verify.json`).
* After the impact the skull is never nearly still for longer than one frame, skull, chest, hips and both arms move in every beat, and no stretch of
  the attack repeats another.
* The face stays within 1.1 studs of the camera from the impact on and ends at its closest. No part of it in the picture comes nearer than 0.5
  studs, so that Roblox does not cut the teeth off.
* Every frame passes the V17 rig's own audit (`analysis/rig_limits.json`).
* The shake script in a stand-in for Roblox: 12 of 12 tests, among them that the camera ends exactly where it began.
* **Not tested in Roblox Studio**, which cannot run where this was made.

`src/jumpscare.py` holds all the movement in one table (frame, value).
