# Purple Monster V5: jumpscare (version 4)

One shot, 1.5 s, 60 frames a second, on his own 20-bone rig (`PurpleMonsterV5.fbx`). His model, face, textures and rig are unchanged.

| file | what it is |
|---|---|
| `PurpleMonsterV5_Jumpscare_V4.fbx` | the animation: skeleton and movement only |
| `PurpleMonsterV5_Jumpscare_V4.blend` | the model with the clip |
| `scripts/PurpleJumpscare_LocalScript.lua` | the whole attack in the game: moves a copy of him, camera, jolt, light, scream, black screen |
| `guide/START_HERE_Roblox_Setup.txt` | setup in Roblox Studio, and how to start it from the movement script |
| `preview/` | player's view, side view, frame by frame |
| `PurpleMonsterV5_Jumpscare_V4_Final.zip` | everything above in one download |

It starts on frame 4 of `AggressiveSprint`, so it reads as the end of the same charge. Root is not animated; the game moves the model 6.104 studs at FBX size (7.76 in game at 1.271) in the first 0.26 s.

Version 4: 1.5 s long instead of 1.1 s. The lunge is as fast as before; the close-up is 0.4 s longer, with new bites and jerks in it. Distance and strength of the head movement are those of version 3: on screen, his head moves about as much as the Green Stalker's in Jumpscare V6. The script is the same in all versions; it reads the length from the animation.

## How it is made

- `src/jumpscare.py` holds the movement as curves over time, seen from the player's camera: where the teeth are, where the hands are, how far the jaw is open. The hips and arms are solved from that. It uses `body.py` and `moves.py` of `purple_monster_v5_movement/src`.
- `python src/build.py <PurpleMonsterV5.fbx> <out.blend>`, then `src/export_fbx.py`, `src/final_check.py`, `src/package.py`. `src/look.py` renders, `src/make_video.py` makes the previews.

## Checked

- `src/check.py`: on the real mesh: arms and legs against the body, floor, distance to the camera, the face in the picture, the first frame against the sprint.
- `src/final_check.py`: the FBX on the original model through two FBX readers, every point, every frame (`analysis/`).
- The script was run in a simulated Roblox animation system, not in Roblox Studio.
