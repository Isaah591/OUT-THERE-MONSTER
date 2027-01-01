# Purple Monster V5: shutter close call (version 2, waiting for approval)

Two one-shot animations for the metal shutter, in the same format as the Green Stalker's. **The shutter moves exactly the same**: `scripts/ShutterHeights.lua` is a byte-identical copy, and the poses are solved against it. Both endings share the catch and the slide, frame by frame.

**To use them, download `PurpleMonsterV5_ShutterCloseCall_V2.zip` and open `START_HERE_Roblox_Setup.txt` in it.**

| file | what it is |
|---|---|
| `PurpleMonsterV5_ShutterA_PlayerWins.fbx`, `PurpleMonsterV5_ShutterB_MonsterWins.fbx` | the animations: skeleton and movement only, 179 frames, 60 a second, 2.967 s |
| `PurpleMonsterV5_ShutterCloseCall.blend` | the monster with both clips |
| `scripts/` | a simple test, the complete close call, and the shutter's heights |
| `preview/` | both endings, normal speed twice, then slowed down 4 times; a storyboard |

## Version 2

* He holds the door with the claw itself, not with the wrist. The grip was searched for on the real mesh, for each hand on its own, because his two claws are not quite the same shape.
* The right arm crosses his body, hooks the door on his left and drags it across to his right.
* The shutter's movement, the times, the scripts and the jumpscare are unchanged.

## Timing

| Time | Bottom edge | Both endings |
|---|---|---|
| 0.00 to 0.47 s | 8.1 to 3.9 | The shutter falls. He stands completely still |
| **0.52 s** | **2.0** | **The hit**: his right arm crosses his body and the claw hooks the edge on his left, 3.5 studs right of the middle seen from the player |
| from 0.52 s | | The door sits inside the claw: the long claw in front, the short one behind, hand and wrist on his side |
| 0.70 to 2.1 s | 1.9 to 3.1 | He drags it across to his right side, 3 to 5 studs a second, never stopping and never going back, while he forces the shutter up. In ending B it slows down as the second claw comes |
| 1.60 s | | The script asks who wins. The two clips are the same until frame 100, 1.67 s |

| Time | Bottom edge | Ending |
|---|---|---|
| **2.12 s** | 3.1 | **A: the claw loses its grip**, 3.3 studs left of the middle seen from the player |
| **2.32 s** | **0.1** | **A: slammed shut**. He rears back and stands behind it |
| **2.17 s** | 3.2 | **B: the second claw grips**, and the throw starts on the next frame |
| 2.40 s | 6.2 | B: the shutter leaves his claws; the first moment his head can be seen |
| **2.47 s** | **8.1** | **B: fully open** |
| 2.97 s | 8.1 | B: the approved jumpscare goes on from its own frame 14 (0.233 s), where his face is at the same spot |

## In the game

* The shutter has to follow `ShutterHeights.lua`, driven by the animation's own clock. Script 2 does that.
* Root stands 3 studs from the middle of the shutter.
* After ending B script 2 plays the approved jumpscare with that script's own numbers, with the camera 5 studs from the shutter. The approved files are not changed.
* The 1.271 is not in the FBX. Script 2 measures whether Roblox enlarges the movement of the hips and does it itself if not.
* He needs 12.4 studs of free height behind the door and 5.5 studs of floor behind Root. The wall is assumed to be 2 studs thick.
* Test keys N and M, event `PurpleShutterCloseCall`, so it does not get in the way of the Green Stalker's K, L and `ShutterCloseCallEvent`.

## How it is made

`src/closecall.py` holds the movement as curves over time: hips, back, head, and where the claw is on the edge. The arm is solved from that, and the claw's height from the real skin, so it touches the edge exactly. It uses `body.py` and `moves.py` of `purple_monster_v5_movement/src`.
`python src/build.py <PurpleMonsterV5.fbx> <out.blend>`, then `purple_monster_v5_movement/src/export_fbx.py`, `src/check.py`, `src/final_check.py`, `src/package.py`. `src/look.py` renders, `src/make_video.py` and `src/make_sheet.py` make the previews.

## Checked

* `src/check.py`, every frame on the real mesh: nothing goes into the shutter, the wall, the block above, the floor or himself; the door sits inside the claw on every frame until he lets go, with the wrist more than 1.1 studs behind it; the claw only ever moves to his right; he does not move before 0.467 s; the head stays hidden until the shutter leaves his claws (B) or for good (A); no joint flips.
* `src/final_check.py`: both FBX files on the original model through two FBX readers, every point, every frame (`analysis/`).
* The scripts in a stand-in for Roblox, at 30, 60 and 144 frames a second. **Not tested in Roblox Studio**, which cannot run where this was made.
