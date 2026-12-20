# Green Stalker V17 final - Roblox export and import

## Files

| File | What it is |
|---|---|
| `export/GreenStalkerV17.fbx` | The character: eight MeshParts - Head 18,892, Jaw 15,896, Eyes 192, Torso 9,598, LeftArm 16,864, RightArm 14,792, LeftLeg 17,270 and RightLeg 16,632 triangles, 110,136 in all (each under Roblox's 20,000 per MeshPart) - skinned to the 20-bone skeleton; one material per MeshPart with its 1024 x 1024 maps embedded; rest pose; no animation |
| `export/animations/GreenStalkerV17_<Clip>.fbx` | One clip per file (Roblox reads one animation from an FBX), all on the same skeleton and bind pose: `PoseTest` (every test pose in turn, 52.8 s), `JawOpen` (4 s, the jaw only), `HeadTrack` (7 s, the neck, head and eyes only), `Idle` (6 s, loops) |
| `model/green_stalker_v17_final_game.blend` | The rigged game model (Blender working file) with the clips as actions; textures linked from `textures/` |
| `model/green_stalker_v17_final_highdetail.blend` | The final high-detail model: V17 C, byte for byte (2.92 million triangles); the game model's maps were baked from it |
| `textures/GreenStalkerV17_<MeshPart>_<Color, Normal, Roughness, Metalness>.png` | The Roblox maps, 1024 x 1024 (Color and Normal 24-bit RGB, the normal map OpenGL tangent space; Roughness and Metalness 8-bit grey; Metalness is zero - the creature is not metal).  The 2048 masters are rebuilt by `src/gs17f_bake.py` into `textures/source/` (not stored) |

The Blender working files (`model/`) and the export (`export/`) are kept apart: nothing in `export/` is opened
by the working files, and the export is written fresh from the game model by `src/gs17f_export.py`.

## Blender FBX export settings (Roblox's Blender guide)

| Setting | Value |
|---|---|
| Scene > Units > Unit System | None (the game model is authored in studs: one Blender unit = one stud = 0.28 m; the high-detail model is in metres) |
| Path Mode | Copy, with **Embed Textures** on |
| Apply Scalings | FBX Unit Scale |
| Forward / Up | **Z Forward**, **Y Up** |
| Armature > Add Leaf Bones | off |
| Armature > Primary / Secondary Bone Axis | Y / X |
| Geometry | triangulated; tangent space on; smoothing: Face |
| Bake Animation | off for the character; on for a clip file, with only that clip's action on the armature, every frame (step 1), start and end keys forced, all bones keyed for a full-body clip (`PoseTest`, `Idle`) and only the clip's own bones for a layer clip (`JawOpen`: Jaw; `HeadTrack`: Neck, Head, LeftEye, RightEye) |

`src/gs17f_export.py` writes every file with exactly these settings (the same settings as the ASTRA R08 and
Green Stalker V3 exports, which were checked in the same way).

## Importing into Roblox Studio

1. **Avatar** (or Home) > **Import 3D**, choose `export/GreenStalkerV17.fbx`, and set:

   | Setting | Value | Why |
   |---|---|---|
   | Rig General > **Rig Type** | **Custom** | it is not an R15 rig: it has its own 20 bones (named like R15's parts where they match) |
   | File Geometry > **Scale Unit** | **Stud** | the file is authored in studs |
   | File Transform > **World Forward** / **World Up** | **Front** / **Top** | the file is Z Forward / Y Up |
   | **Keep Zero Influence Bones** | **on** (Studio's default is off) | Root carries no weight (Roblox's rule) and must stay - the clips address it |
   | **Merge Meshes** | **off** (the default) | keep the eight MeshParts separate (each has its own 1024 px maps); they share the skeleton |

   Expect a Model with eight MeshParts and the bones inside, about **8.4 studs** tall (8.406 studs, 2.354 m),
   facing the front, feet on the ground.  The importer may hang the bones from a part it adds (often `RootPart`)
   and add an `AnimationController` and an `InitialPoses` folder; leave `InitialPoses` in place.
2. **Textures** are embedded.  If a MeshPart arrives without its SurfaceAppearance, add one and set ColorMap,
   NormalMap, RoughnessMap and MetalnessMap to the matching `GreenStalkerV17_<MeshPart>_*` files in `textures/`.
3. **Eyes**: select `GreenStalkerV17_Eyes` (the two red pupils), set Material **Neon** and Color about (255, 3, 1).
   The pupils are tiny by design; for the red glow inside the sockets, parent a **PointLight** (red, Brightness 1-2,
   Range 2-3 studs, Shadows off) to each of the `LeftEye` and `RightEye` bones (a Bone is an Attachment).
   The eyeballs themselves are part of `GreenStalkerV17_Head` and turn with the eye bones.
4. Add an `AnimationController` with an `Animator` inside the Model if the import did not create one (a non-humanoid
   rig plays animations through them, and the Animation Editor needs one).
5. **Clips**: Animation Editor > select the model > ... > Import > From FBX Animation, one file at a time; set
   Looping (`Idle`) and Priority (`Idle`: Idle; `PoseTest`: Action; `JawOpen`, `HeadTrack`: Action2 or higher, so they
   layer over the rest); save, then publish.  If the editor asks for a rig type, choose Custom.  If it offers
   **Imported Rig** or **Zeroed Rotations**, start with Imported Rig.  Zeroed Rotations clears every bone's
   rotation before it reads the rest pose: use it if a clip's rotations come in wrong.
   `docs/STUDIO_VERIFICATION.md` step 7 checks each saved clip against the exported one frame by frame, and says
   which option to use.  A saved clip can be played in Studio before it is published, through a temporary ID
   (`studio/GreenStalkerV17_Studio.rbxmx`'s `GS17ClipTest` does this); only a published ID works in the game.
6. **Posing**: the Animation Editor poses the bones themselves - with the Animation Editor open, click a joint (or pick
   the `Bone` in the Explorer) and rotate it.  Each bone turns about its own joint; `docs/RIG_HIERARCHY.md` lists every
   bone, what it carries and which way each axis turns it, and `docs/RIG_AUDIT.md` how far each joint can go cleanly
   (the "Suggested" column is the range to animate in).
   For live head tracking, a script can set the `Neck` and `Head` bones' `Transform` toward the player each frame.
7. To resize the creature, scale the whole Model (`Model:ScaleTo`) so the bones scale with the meshes.
8. **Collisions**: a skinned MeshPart collides with its rest shape, not the posed one.  Give the creature a simple
   invisible hitbox part and turn CanCollide off on the eight MeshParts.
9. **Detail at a distance**: RenderFidelity Automatic keeps full detail within about 250 studs and lowers it beyond;
   Precise always draws full detail (at a cost).  Automatic suits a creature met at gameplay distances.

## What to look at once it is in Studio

* The Explorer shows eight MeshParts and 20 Bones, with `Root` at the top and the tree of `docs/RIG_HIERARCHY.md`
  (`Root > LowerTorso > UpperTorso > Neck > Head > Jaw`, and so on).
* The creature stands about 8.4 studs tall on its plinth feet and faces the camera's front; nothing is mirrored
  (`LeftEye` and the `LeftUpperArm` are on the creature's own left, the right of a front view).
* The textures match `renders/gs17f_rest_game_vs_highdetail.png`: the green crust, the bone-coloured teeth, the
  dark sockets and the red pupils.
* `JawOpen` opens the mouth to V17 C's partly-open position (18 degrees), closes it, then opens it fully
  (40 degrees) and closes it again, the cheek walls stretching smoothly, as in `renders/gs17f_poses_head.png`;
  `HeadTrack` turns the neck, head and eyes only; `PoseTest` steps through all 33 test poses, including every pose
  on the sheets in `renders/`.
* Bending an elbow or a knee shows the rounded knuckles filling the outside of the bend, as in
  `renders/gs17f_joints_closeup.png` - no gap and no flat cut face.

## Verified (read back from the files)

150 of 150 checks passed (`docs/FBX_VERIFICATION.md`, `analysis/fbx_verification.json`):

* FBX 7400 binary, Y up, the creature facing -Z, in studs, 8.406 studs tall.
* Two independent readers (Blender's Python FBX importer and its ufbx-based importer) both read the same 20 bones
  with the same names and parents; joint positions agree with the game model to 1.4e-06 studs or better.
* All eight meshes: closed (no open edges), one UV set inside 0-1, rest positions within 3.4e-06 studs, skin weights
  exactly as built (error 0), at most 4 bones per vertex (Roblox allows 4), and `Root` carries no weight.
* 28 embedded 1024 x 1024 images: four on each of the seven textured MeshParts' materials, each linked on its own
  channel (the Eyes carry a colour only - they are Neon in Studio).
* Each clip, re-imported and played back on the re-imported character, deforms the mesh the same way as the source
  model in the same frame: `PoseTest` 0.0 mm, `JawOpen` 0.08 mm, `HeadTrack` 0.48 mm, `Idle` 0.0 mm at most.

Roblox Studio does not run in the container this was built in, so the files have not been opened in Studio itself.
`docs/STUDIO_VERIFICATION.md` is the step-by-step check inside Studio, with the kit in `studio/` that measures the
import against the model's own numbers.
