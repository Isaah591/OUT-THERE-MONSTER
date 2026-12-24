# Green Stalker V17: jumpscare V5

> **Replaced.** The arm slams from side to side looked like dancing. Use `green_stalker_v17_jumpscare_v6/` instead; this is kept for reference.

A 1.4-second one-shot in the spirit of the first Five Nights at Freddy's: the whole upper body hurls itself at the player, again and again.
Replaces V4, which stood close and stared. The stalking walk is unchanged.

Watch `preview/JumpscareV5_player_view.mp4` (the animation alone, then with the camera shake, then slow motion) and
`preview/JumpscareV5_side_view.mp4`. The dark trees, the light and the blue figure are stand-ins for the preview only.

| Time | Beat | What happens |
|---|---|---|
| 0.00 - 0.07 s | Standing | The upright stalking posture. No preparation |
| 0.07 - 0.17 s | **Launch** | The whole monster is thrown at the camera, arms coming up, jaw wide open before it arrives |
| 0.17 - 0.23 s | **First slam** | Face and chest crash into the camera's space, both arms go past it on either side |
| 0.23 - 0.33 s | Rears back | The trunk snaps upright and twists, one arm goes up, the jaw clacks |
| 0.33 - 0.47 s | **Slam from its left** | The raised arm comes down, the body is thrown over, the face crosses the screen |
| 0.47 - 0.57 s | Rears back | Twisted the other way, the other arm up |
| 0.57 - 0.67 s | **Slam from its right** | The same force from the other side, with a step |
| 0.67 - 0.83 s | **Jab** | A half retreat and straight back in |
| 0.83 - 0.97 s | Rears up | The biggest: chest open, both arms up |
| 0.97 - 1.13 s | **Final slam** | The back foot stamps forward and everything comes down at once |
| 1.13 - 1.40 s | **Tearing in** | Two more wrenches of the whole upper body, ending closest of all, mouth wide open, both eyes on the player |

It was made from the written description of those attacks, not traced from the game: none of its animation or design is used.

## In Roblox

* **The model** is moved by the game: 4.25 studs forward between 0.067 s and 0.167 s, TweenService's **Quad, In**. Everything after that, the
  steps included, is in the animation.
* **The player's camera** for the framing in the preview: 9.5 studs in front of where the model starts, 6.1 studs above the ground. During the launch it goes
  from looking 2 degrees up to 3 degrees up, and its field of view from 70 to 60. The script has to hold the camera there during the jumpscare.
* **The camera shake** is separate and optional: `scripts/JumpscareCameraShake.lua`. One short jolt on each hit, the camera still in between. The
  preview was shaken by this very file.
* **The scream** should start with the launch, at 0.067 s, at full volume. The previews have no sound.
* **The eyes** need Studio's Neon material and the faint red PointLight on each eye bone from the V17 import guide. The preview only approximates them.

## Checked so far

* Seven separate hits at uneven intervals. The face is taller than the picture at every one, and draws back 0.3 to 1.6 studs in between.
* It never stays at one distance for more than 3 frames (0.1 s). Skull, chest and both arms move faster than 1.2 m/s in every beat of the attack.
* Head and chest go to and fro together, more than twice as far as the head goes from side to side: it lunges, it does not shake its head.
* Both pupils in plain view of the camera on all 43 frames.
* Nothing in the picture comes nearer than 0.5 studs, so Roblox does not cut the teeth off.
* On the original `GreenStalkerV17.fbx`, through two separate FBX readers: every vertex on all 43 frames within 0.01 mm of the
  Blender file; same 20 bones, mesh, weights and UVs (`analysis/verify.json`).
* Every frame passes the V17 rig's own audit (`analysis/rig_limits.json`).
* The shake script in a stand-in for Roblox: 12 of 12 tests, among them that the camera ends exactly where it began.
* **Not tested in Roblox Studio**, which cannot run where this was made.

`src/jumpscare.py` holds all the movement in one table (frame, value).
