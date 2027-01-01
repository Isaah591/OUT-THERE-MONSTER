# Purple Monster V5: blind walk and flash sprint

Two movement phases for the blind purple monster (`PurpleMonsterV5.fbx`), made on his own 20-bone rig. His model, face, textures and rig are unchanged.

| file | what it is |
|---|---|
| `PurpleMonsterV5_BlindWalk.fbx` | phase 1, loops, 6.0 s, four steps, 0.9 studs/s at FBX size (1.14 in game at 1.271) |
| `PurpleMonsterV5_FlashLaunch_LeftFoot.fbx`, `…_RightFoot.fbx` | the change from walk to sprint, once, 0.95 s, one for each foot he can be standing on |
| `PurpleMonsterV5_AggressiveSprint.fbx` | phase 2, loops, 1.2 s, four steps, 16 studs/s (20.3 in game) |
| `scripts/PurpleMonster_LocalScript.lua` | moves him to the door in step with the animation; the flash can hit at any moment |
| `guide/START_HERE_Roblox_Setup.txt` | setup in Roblox Studio |
| `PurpleMonsterV5_Movement.blend` | the model with the four clips |
| `preview/` | videos and overview |
| `PurpleMonsterV5_Movement_Final.zip` | everything above in one download |

All clips are 60 frames a second and play on the spot: Root is not animated, the game moves the model.

## How it is made

- `src/body.py` turns readable controls into poses of his rig. His feet are stiff blocks without toes, so each foot is planted flat and rolls over its own front edge; the legs are solved from hip to planted foot.
- `src/moves.py` holds the three movements as curves over time.
- `src/play.py` is the scene as the game plays it, used for the previews and for `src/check_flash.py`.
- `python src/build.py <PurpleMonsterV5.fbx> <out.blend>`, then `src/export_fbx.py`, `src/final_check.py`, `src/package.py`.

## Checked

- `src/check.py`: on the real mesh, every frame: planted feet, floor, arms against body and legs, loop seam.
- `src/check_flash.py`: the flash at 60 moments of the walk.
- `src/final_check.py`: each FBX on the original model through two FBX readers, every point, every frame (`analysis/`).
- The script was run in a simulated Roblox animation system, not in Roblox Studio.
