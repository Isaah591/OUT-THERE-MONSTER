# Purple Monster V5: jumpscare (version 3)

One shot, 1.1 s, 60 frames a second, on his own 20-bone rig (`PurpleMonsterV5.fbx`). His model, face, textures and rig are unchanged.

| file | what it is |
|---|---|
| `PurpleMonsterV5_Jumpscare_V3.fbx` | the animation: skeleton and movement only |
| `PurpleMonsterV5_Jumpscare_V3.blend` | the model with the clip |
| `scripts/PurpleJumpscare_LocalScript.lua` | the whole attack in the game: moves a copy of him, camera, jolt, light, scream, black screen |
| `guide/START_HERE_Roblox_Setup.txt` | setup in Roblox Studio, and how to start it from the movement script |
| `preview/` | player's view, side view, frame by frame |
| `PurpleMonsterV5_Jumpscare_V3_Final.zip` | everything above in one download |

It starts on frame 4 of `AggressiveSprint`, so it reads as the end of the same charge. Root is not animated; the game moves the model 6.104 studs at FBX size (7.76 in game at 1.271) in the first 0.26 s.

Version 3: his face comes about 30 % closer to the camera than in version 2, and his head moves about half as much on screen, close to the Green Stalker's in Jumpscare V6 (version 1 had too little of it, version 2 too much). Nine uneven jerks with bites on the hardest ones, and a light tremble. Length, timing and the script are the same in all versions.

## How it is made

- `src/jumpscare.py` holds the movement as curves over time, seen from the player's camera: where the teeth are, where the hands are, how far the jaw is open. The hips and arms are solved from that. It uses `body.py` and `moves.py` of `purple_monster_v5_movement/src`.
- `python src/build.py <PurpleMonsterV5.fbx> <out.blend>`, then `src/export_fbx.py`, `src/final_check.py`, `src/package.py`. `src/look.py` renders, `src/make_video.py` makes the previews.

## Checked

- `src/check.py`: on the real mesh: arms and legs against the body, floor, distance to the camera, the face in the picture, the first frame against the sprint.
- `src/final_check.py`: the FBX on the original model through two FBX readers, every point, every frame (`analysis/`).
- The script was run in a simulated Roblox animation system, not in Roblox Studio.
