# Green Stalker V17: shutter close call (approved, final)

Two one-shot animations for the metal shutter. They share the catch and the one-handed push, frame by frame, and then end differently.

**To use them, download `GreenStalkerV17_ShutterCloseCall_Final.zip` and open `START_HERE_Roblox_Setup.txt` in it.**
`src/package.py` builds the ZIP; `src/final_check.py` checks the finished FBX files (`analysis/final_check_*.json`).

* `GreenStalkerV17_ShutterA_PlayerWins.fbx`, `GreenStalkerV17_ShutterB_MonsterWins.fbx`: skeleton and movement only, 179 frames, 60 a second, 2.967 s
* `GreenStalkerV17_ShutterCloseCall.blend`: the monster with both clips, nothing else
* `scripts/`: a simple test, the complete close call, and the shutter's height at every moment
* `preview/A_PlayerWins.mp4`, `preview/B_MonsterWins.mp4`, `preview/Storyboard.png`: normal speed twice, then slowed down 4 times
* `ReferenceScene_*.blend`: the same motion at the game's size with the reference shutter, doorway and camera. For looking at, never for export

The motion is the one approved in preview 7, unchanged. New since then: the shutter shuts at 0.1 studs, as in the brief (it was 0), and for the jumpscare
the monster and the player's camera stand 1.5 studs further from the door together. The picture is the approved one, and his back is now clear of the wall.

## Timing

0.00 s is frame 0, when the shutter starts to fall. (In the previews before this he moved at 0.00 s; that is now 0.47 s.)

| Time | Bottom edge | Both endings |
|---|---|---|
| 0.00 to 0.47 s | 8.1 to 3.9 | The shutter falls. He stands completely still |
| **0.52 s** | **2.0** | **The hit**: the shutter still falls at 38 studs/s, and his hand arrives in the same frame |
| 0.60 s | 1.87 | Stopped |
| 0.60 to 1.67 s | 1.87 to 2.7 | One arm forces it up, slowly, never stopping and never sinking |
| 1.60 s | | The script asks who wins. The two clips are the same until frame 100, 1.67 s |

| Time | Bottom edge | Ending A: the player wins |
|---|---|---|
| 1.67 to 2.12 s | 2.7 to 3.14 | Still pushing with one hand |
| **2.12 s** | 3.14 | **His hand slips off**. The other hand never touches the shutter |
| **2.32 s** | **0.1** | **Slammed shut** |
| 2.32 to 2.97 s | 0.1 | He staggers back and stands behind it |

| Time | Bottom edge | Ending B: the monster wins |
|---|---|---|
| 1.82 to 2.17 s | 2.8 to 3.2 | The second hand comes up while the first keeps pushing |
| **2.17 s** | 3.2 | **The second hand grips**, and the throw starts on the next frame |
| 2.40 s | 6.2 | The shutter leaves his hands |
| **2.47 s** | **8.1** | **Fully open**, at 30 studs/s: 20 times as fast as it ever rose in the push |
| 2.58 s | 8.1 | Arms stretched overhead |
| 2.73 s | 8.1 | Both eyes in the opening |
| 2.97 s | 8.1 | The approved jumpscare goes on from its own frame 7 (0.233 s) |

## In the game

* **The shutter has to follow `scripts/ShutterHeights.lua`**, driven by the animation's own clock, or it comes away from his palm. Script 2 does that.
* Root stands 3 studs from the middle of the shutter. In the first pose his body is about 1 stud behind Root, so the walk should stop with Root about 4 studs away.
* **For the jumpscare** Root is under the shutter and the camera 6.5 studs from it, 7.55 studs up, 1.5 degrees down, field of view 60: the approved framing.
* The FBX has no 1.238 in it. Roblox normally enlarges the hips' movement with the model; script 2 measures whether it did and does it itself if not.
* He needs 12.4 studs of free height behind the door, and 5.3 studs of floor behind Root.
* The wall is assumed to be 2 studs thick. He touches nothing of such a wall in either ending or in the jumpscare.
* From 4.5 studs up the player sees little more than his hand in the push. From 2 to 3 studs up the working arm and both legs show as well.

## Scale

The 1.238 is **not** in the FBX. It is applied once, on the armature object of this scene: shoulders 7.826, eyes 9.498, standing height 10.407 studs.

## Reference objects

Everything in the collection `REFERENCE_ONLY` is temporary and never goes into an FBX. Shutter 9.25 x 10.3 x 1.1, its centre 3 studs in front
of Root and 5.15 above its bottom edge; opening 8.1 high with a block above it; camera 5 studs from the shutter's centre, 4.5 up.

## Checks

* **The finished FBX files** on the original `GreenStalkerV17.fbx`, through two separate FBX readers: every point of the monster, on all 179 frames, within 0.0001 studs
  of the approved motion; 15 of 15 for each file. One animation, the same 20 bones, nothing else in the file.
* `src/check.py`, every frame: ending A 21 of 21, ending B 25 of 25 (`analysis/check_*.json`). Nothing clips; no preparation before the catch; the shutter rises in every
  single frame of the push; the palm never leaves the edge; the head stays hidden until the shutter is open (B) or for good (A); clear of the wall in the jumpscare.
* The rig's own audit, 66 moments: all clean (`analysis/rig_limits.json`).
* The scripts in a stand-in for Roblox: 82 of 82 tests, at 30, 60 and 144 frames a second.
* The approved walk and jumpscare files and the original FBX are unchanged.
* **Not tested in Roblox Studio**, which cannot run where this was made.

`src/poses.py` and `src/blocking.py` hold the movement; `src/build_final.py` and `src/export_fbx.py` make the final files from it.
