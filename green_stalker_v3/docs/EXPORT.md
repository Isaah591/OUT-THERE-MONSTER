# Green Stalker V3 - export settings and Roblox import

## Files

| File | What it is |
|---|---|
| `export/GreenStalkerV3.fbx` | The character: `GreenStalkerV3_Head` (8,440), `GreenStalkerV3_Jaw` (6,606), `GreenStalkerV3_Eyes` (160), `GreenStalkerV3_Torso` (9,598), `GreenStalkerV3_LeftArm` (7,400), `GreenStalkerV3_RightArm` (7,400), `GreenStalkerV3_LeftLeg` (6,996), `GreenStalkerV3_RightLeg` (7,000) triangles - 53,600 in all - skinned to the 23-bone skeleton; one material per mesh with its 1024 x 1024 maps embedded; rest pose; no animation |
| `export/animations/GreenStalkerV3_<Clip>.fbx` | One clip per file (Roblox reads one animation from an FBX), all on the same skeleton and bind pose |
| `model/green_stalker_v3_game.blend` | The rigged game model with the clips as actions; textures linked from `textures/` |
| `model/green_stalker_v3_highdetail.blend` | The high-detail source model (2,862,488 triangles) the maps were baked from |
| `textures/GreenStalkerV3_<MeshPart>_<Color, Normal, Roughness, Metalness>.png` | The Roblox maps, 1024 x 1024 (Color / Normal 24-bit RGB, the normal map OpenGL tangent space; Roughness / Metalness 8-bit grey; Metalness is zero - the creature is not metal); `textures/source/` the 2048 masters plus albedo and ambient occlusion |

## Blender FBX export settings (Roblox's Blender guide)

| Setting | Value |
|---|---|
| Scene > Units > Unit System | None (the model is authored in studs: one Blender unit = one stud) |
| Path Mode | Copy, with **Embed Textures** on |
| Apply Scalings | FBX Unit Scale |
| Forward / Up | **Z Forward**, **Y Up** |
| Armature > Add Leaf Bones | off |
| Armature > Primary / Secondary Bone Axis | Y / X |
| Geometry | triangulated; tangent space on; smoothing: Face |
| Bake Animation | off for the character; on for a clip file, with only that clip's action on the armature, every frame (step 1), start / end keys forced, all bones keyed for a full-body clip and only the clip's own bones for a layer clip (HeadTrack, HeadTilt, JawOpen) |

`src/gs3_export.py` writes all the files with exactly these settings.

## Importing into Roblox Studio

1. **Avatar** (or Home) > **Import 3D**, choose `GreenStalkerV3.fbx`, and set:

   | Setting | Value | Why |
   |---|---|---|
   | Rig General > **Rig Type** | **Custom** | it is not an R15 rig: it has its own 23 bones |
   | File Geometry > **Scale Unit** | **Stud** | the file is authored in studs |
   | File Transform > **World Forward** / **World Up** | **Front** / **Top** | the file is Z Forward / Y Up |
   | **Keep Zero Influence Bones** | **on** | Root carries no weight (Roblox's rule) and must stay - the clips address it |
   | **Merge Meshes** | **off** | keep the eight MeshParts separate (each has its own 1024 px maps); they share the skeleton |

   Expect a Model with eight MeshParts and the bones inside, about **8.3 studs** tall, facing the
   front, feet on the ground.
2. **Textures** are embedded.  If a MeshPart arrives without its SurfaceAppearance, add one and set
   ColorMap, NormalMap, RoughnessMap and MetalnessMap to the matching `GreenStalkerV3_<MeshPart>_*`
   files in `textures/`.
3. **Eyes**: select `GreenStalkerV3_Eyes`, set Material **Neon** and Color about (255, 3, 1).  The pupils are
   tiny by design; for the red glow inside the sockets, parent a **PointLight** (red, Brightness 1-2,
   Range 2-3 studs, Shadows off) to each of the `LeftEye` and `RightEye` bones (a Bone is an Attachment).
4. Add an `AnimationController` with an `Animator` inside the Model if the import did not create one
   (a non-humanoid rig plays animations through them, and the Animation Editor needs one).
5. **Clips**: Animation Editor > select the model > ... > Import > From FBX Animation, one file at a time;
   set Looping (Idle, SlowWalk, Stare) and Priority (Idle: Idle; SlowWalk: Movement; Stare, PsychAttack:
   Action; HeadTrack, HeadTilt, JawOpen: Action2 or higher so they layer over the rest); publish.
6. **Posing**: the Animation Editor poses the bones themselves - with the Animation Editor open click a
   joint (or pick the `Bone` in the Explorer) and rotate it.  For live head tracking, a script can set
   the `Neck` and `Head` bones' `Transform` toward the player each frame.
7. To resize the creature, scale the whole Model (`Model:ScaleTo`) so the bones scale with the meshes.

## Verified (read back from the files)

168 of 168 checks passed (`docs/FBX_VERIFICATION.md`, `analysis/fbx_verification.json`):
each mesh under 20,000 triangles; at most 4 bones per vertex; nothing on Root;
closed meshes; one UV set inside 0..1; the skeleton, weights and UVs read back identically by two
independent FBX readers (Blender's Python importer and its C++ ufbx importer); every clip file carries the
same 23 bones with the character's bind pose as their rest transforms; every clip, played from its
own file on the re-imported character, deforms it as in Blender (largest difference 1.41 mm); the
maps embedded and linked on the right channels; Root at the origin, soles on the ground, facing -Z.

Roblox Studio does not run in the container this was built in, so the files have not been opened in
Studio itself.
