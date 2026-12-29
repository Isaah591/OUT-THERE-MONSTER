# Purple Monster V5: corrected mouth and eyes

The same approved Purple Monster. Only the unfinished insides of the mouth and the eye sockets were rebuilt, and accidental holes closed.

**State: waiting for approval.** It is not final, and rigging has not started.

- The approved sculpt is untouched: `../purple_monster_v5_final/backup/`
- The version already imported is untouched too: `../purple_monster_v5_final/`

**Download:** [`download/PurpleMonsterV5_R2_Roblox_ImportTest.zip`](https://github.com/Isaah591/OUT-THERE-MONSTER/raw/claude/stoic-cori-ek3skf/purple_monster_v5_face/download/PurpleMonsterV5_R2_Roblox_ImportTest.zip). Start with `docs/ROBLOX_IMPORT.md` inside it.

![The face, before and after](renders/fix_1_face_front.png)
![The mouth, before and after](renders/fix_2_mouth.png)
![The eye sockets, before and after](renders/fix_3_eyes.png)
![At night with a torch, before and after](renders/fix_5_night.png)

## Where the faults came from

| Possible source | Finding |
|---|---|
| **Original sculpt** | **The main cause.** The mouth was a hollow with a flat cut ceiling, walls about 3.5 mm thick, no palate, gums or tongue, and a throat that ran on into the neck. Both cheeks had holes right through. The three sockets were plain bubbles that ran into each other behind the face. |
| **Mesh topology** | Sound in the strict sense: closed, no open edges. It did carry 212 small tunnels, some of them visible as pinholes. |
| **Normals** | **A real fault.** When the body was bent into its stance, some thin flaps of hide crossed over themselves, so their inner side faced out. Blender still draws that; Roblox does not, so there were gaps. |
| **Material** | It hid the first fault. Mouth and sockets were painted almost black, which passes for depth in the dark pictures but looks like a missing piece in bright light. |
| **FBX export** | Not the cause. The file reproduced the sculpt correctly, faults included. |

These faults were already in the sculpt when it was approved. The approval pictures were dark, and the checks before the first export did not look for them, so they were missed. `src/pmf_holes.py` now checks for them.

![Where the holes came from](renders/fix_4_cause.png)

The black spot in the corrected throat is not a hole: it is the deepest part of the throat, closed by a wall, where no light arrives.

## What was changed

- **Mouth:** an arched, ridged palate; gums behind both rows of teeth; a cracked tongue; cheek walls of solid flesh; a throat with an arch that ends closed.
- **Cheeks:** the tears stay visible, but they are now shallow wounds with flesh at the bottom instead of holes.
- **Eyes:** three separate sockets with folded tissue and a closed back. The openings keep their approved outline. Still empty: no eyeballs, no glow.
- **Pinholes** beside and above single teeth are closed.
- **Crossed flaps of hide** on the body are untangled.
- **Colour:** only the insides of mouth and sockets were painted, with a narrow blend at their rims and at the roots of the teeth: dark bruised flesh in the mouth, near-black violet in the sockets. Every other point has exactly its old colour.

## What stayed the same

| Checked | Result |
|---|---|
| Outline of the face from the front | identical to the pixel |
| Visible outer face, from ten directions | 98.5 % within 0.05 mm of the approved one; the rest is where holes were closed |
| Teeth | same shape, place and colour, except at the roots, where new gum covers them by a little under 1 mm |
| Skin by torchlight | equally bright. The sockets are a little lighter than before, because there is now a surface in them, but still four to seven times darker than the skin around them |
| Outline of the whole body, twelve directions | changed by 0.13 % at most |
| Height | 2.411 m, 8.61 studs, as before |

9 % of the sculpt's points moved while the flaps were untangled: half of them by less than 1.3 mm, almost all by less than 13 mm, a few flap edges by up to 32 mm. None of them is on the front of the face or on a tooth.

![The whole body, before and after](renders/fix_6_body.png)

## Measured on the exported files

| | Imported version | Corrected |
|---|---:|---:|
| Sky visible through the head, worst side view | 547 mm² | 0.2 mm² |
| Holes round the mouth, average per view | 11.4 mm² | 1.0 mm² |
| Holes round the eyes, average per view | 12.5 mm² | 0.4 mm² |
| Holes on the whole body, average per view | 597 mm² | 20 mm² |

A "hole" is a place where Roblox leaves out a surface seen from behind and the player looks more than 5 mm deeper. The file also passes the earlier checks: 19 on the file itself, 2 on scale, 15 on the Studio kit. **Roblox Studio itself cannot run here**, so how it looks there still has to be confirmed.

| MeshPart | Triangles |
|---|---:|
| Head | 18,598 |
| Jaw | 10,126 |
| Torso | 19,984 |
| LeftArm | 17,752 |
| RightArm | 17,806 |
| LeftLeg | 17,060 |
| RightLeg | 17,042 |
| **Together** | **118,368** (before: 118,012) |

Scale, names, materials and import settings are the same as before.

## Folders

| Folder | Contents |
|---|---|
| `backup/` | the corrected sculpt, lossless, stored as its difference from the approved one |
| `model/` | the game model for Blender, in studs |
| `export/` | `PurpleMonsterV5_R2_Static.fbx`, no skeleton yet |
| `textures/` | the 28 maps, also inside the FBX |
| `studio/` | the check for Studio, its source and its tests |
| `renders/` | before and after |
| `analysis/` | results of the checks |
| `docs/` | the import guide |
| `src/` | the scripts; `src/face/run.sh` rebuilds the corrected sculpt from the approved one |
| `download/` | everything needed in Studio, as one ZIP |
