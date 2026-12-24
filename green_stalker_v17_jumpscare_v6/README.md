# Green Stalker V17: jumpscare V6 (approved)

A 1.0-second one-shot: one straight, violent lunge into the player's face. Replaces V5, whose arm slams and changes of side looked
like dancing. The stalking walk is unchanged.

**To use it, download `GreenStalkerV17_Jumpscare_Final.zip` and open `START_HERE_Roblox_Setup.txt` in it.**
`src/package.py` builds the ZIP; `src/final_check.py` checks it (`analysis/final_check.json`).

Watch `preview/JumpscareV6_player_view.mp4` (the animation alone, then with the camera jolt, then slow motion) and
`preview/JumpscareV6_side_view.mp4`. Every single frame, both views: `preview/JumpscareV6_every_frame.png`, or as a slow video
`preview/JumpscareV6_frame_by_frame.mp4`. The dark trees, the light and the blue figure are stand-ins for the preview only.

| Time | Frames | Beat | What happens |
|---|---|---|---|
| 0.00 - 0.13 s | 0 - 4 | Still | It stands facing the player and does nothing. No preparation |
| 0.13 - 0.23 s | 4 - 7 | **Rush** | The whole monster is thrown straight at the camera, both arms reaching for the player together |
| 0.23 - 0.33 s | 7 - 10 | **Face attack** | Head and chest drive on into the camera while the mouth tears open to its widest |
| 0.33 - 1.00 s | 10 - 30 | **Close-up** | The face stays there, larger than the screen. A few short, uneven snaps of the jaw and a judder of a few hundredths of a stud |

## In Roblox

* **It is a one-shot.** It ends in the player's face and never returns to the pose it started from. When you import it in the Animation Editor, leave
  **Looping off** and set the priority to **Action**. In a script, `track.Looped = false` makes sure of it. Cut to black (or stop the clip with
  `track:AdjustSpeed(0)`) just before it ends, at about 0.95 s, or the monster drops out of the pose.
* **The model** is moved by the game: 4.25 studs forward between 0.133 s and 0.233 s, TweenService's **Quad, In**. Everything after that is in the
  animation.
* **The player's camera** for the framing in the preview: 9.5 studs in front of where the model starts, 6.1 studs above the ground. During the rush it goes
  from looking 2 degrees up to 1.5 degrees down, and its field of view from 70 to 60. The script has to hold the camera there during the jumpscare.
* **The scripts** in `scripts/` do all of this: `1_PlayJumpscare_Simple.lua` only plays the animation once,
  `2_FullJumpscare_LocalScript.lua` is the whole attack.
* **The camera jolt** is separate and optional: `scripts/JumpscareCameraShake.lua`. One jolt as the face hits the camera, then nothing. The preview was
  shaken by this very file.
* **The scream** should start with the rush, at 0.133 s, at full volume. The previews have no sound.
* **The eyes** need Studio's Neon material and the faint red PointLight on each eye bone from the V17 import guide. The preview only approximates them.

## Checked so far

* From the launch to the end of the face attack every frame is closer than the last. After that it never draws back by more than 0.1 studs.
* Dead straight: head, chest and hips stay within 0.15 studs from side to side. The trunk only bends forward, it never twists or leans.
* Both arms go forward together, once, and stay there. The hands never come above the eyes.
* Through the whole close-up the face is taller than the picture, and the head moves less than 0.2 studs any way.
* Both pupils in plain view of the camera on all 31 frames.
* Nothing in the picture comes nearer than 0.5 studs, so Roblox does not cut the teeth off.
* On the original `GreenStalkerV17.fbx`, through two separate FBX readers: every vertex on all 31 frames within 0.01 mm of the
  Blender file; same 20 bones, mesh, weights and UVs (`analysis/verify.json`).
* Every frame passes the V17 rig's own audit (`analysis/rig_limits.json`).
* The camera script in a stand-in for Roblox: 12 of 12 tests, among them that the camera ends exactly where it began.
* **Not tested in Roblox Studio**, which cannot run where this was made.

`src/jumpscare.py` holds all the movement in one table (frame, value).
