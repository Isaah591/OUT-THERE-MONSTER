# Green Stalker - export settings and Roblox import

## Files

| File | What it is |
|---|---|
| `export/GreenStalker.fbx` | The character: `GreenStalker_Body` (7,698 triangles), `GreenStalker_Head` (6,316), `GreenStalker_Eyes` (336), skinned to the 40-bone skeleton; one material per mesh with its 1024 x 1024 maps embedded; rest pose; no animation |
| `export/animations/GreenStalker_<Clip>.fbx` | One clip per file (Roblox reads one animation from an FBX), all on the same skeleton and bind pose |
| `model/green_stalker_game.blend` | The rigged game model with the clips as actions; textures linked from `textures/` |
| `model/green_stalker_highdetail.blend` | The high-detail model the maps were baked from (and the low-poly pieces both models are made of) |
| `textures/GreenStalker_<Body or Head>_<Color, Normal, Roughness, Metalness>.png` | The Roblox maps, 1024 x 1024 (Color / Normal 24-bit RGB, the normal map OpenGL tangent space; Roughness / Metalness 8-bit grey); `textures/source/` the 2048 masters plus albedo and ambient occlusion |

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
| Bake Animation | off for the character; on for a clip file, with only that clip's action on the armature, every frame (step 1), start / end keys forced, all bones keyed for a full-body clip and only the clip's own bones for a layer clip (HeadTrack, JawOpen) |

`src/gs_export.py` writes all the files with exactly these settings.

## Importing into Roblox Studio

1. **Avatar** (or Home) > **Import 3D**, choose `GreenStalker.fbx`, and set:

   | Setting | Value | Why |
   |---|---|---|
   | Rig General > **Rig Type** | **Custom** | it is not an R15 rig: it has its own 40 bones |
   | File Geometry > **Scale Unit** | **Stud** | the file is authored in studs |
   | File Transform > **World Forward** / **World Up** | **Front** / **Top** | the file is Z Forward / Y Up |
   | **Keep Zero Influence Bones** | **on** | Root carries no weight (Roblox's rule) and must stay - the clips address it |
   | **Merge Meshes** | **off** | keep Body, Head and Eyes separate; they share the skeleton |

   Expect a Model with three MeshParts and the bones inside, about **8.1 studs** tall, facing the
   front, feet on the ground.
2. **Textures** are embedded.  If a MeshPart arrives without its SurfaceAppearance, add one to
   `GreenStalker_Body` and `GreenStalker_Head` and set ColorMap, NormalMap, RoughnessMap and
   MetalnessMap to the matching files in `textures/`.
3. **Eyes**: select `GreenStalker_Eyes`, set Material **Neon** and Color about (255, 16, 7) - the
   glowing red points of the old model.
4. Add an `AnimationController` with an `Animator` inside the Model if the import did not create one
   (a non-humanoid rig plays animations through them, and the Animation Editor needs one).
5. **Clips**: Animation Editor > select the model > ... > Import > From FBX Animation, one file at a time;
   set Looping (Idle, SlowWalk, Stare) and Priority (Idle: Idle; SlowWalk: Movement; Stare: Action;
   PsychAttack: Action4; HeadTrack and JawOpen: Action3 so they layer over the rest); publish.
6. **Posing**: the Animation Editor poses the bones themselves - with the Animation Editor open (or View >
   Show Constraint Details) click a joint or pick the `Bone` in the Explorer and rotate it.
7. To resize the creature, scale the whole Model (`Model:ScaleTo`) so the bones scale with the meshes.

## Verified (read back from the files)

86 of 86 checks passed (`docs/FBX_VERIFICATION.md`, `analysis/fbx_verification.json`):
each mesh under 20,000 triangles; at most 1 bone per vertex; nothing on Root;
closed meshes; one UV set inside 0..1; the skeleton, weights and UVs read back identically by two
independent FBX readers (Blender's Python importer and its C++ ufbx importer); every clip file carries the
same 40 bones with the character's bind pose as their rest transforms; every clip, played from its
own file on the re-imported character, deforms it as in Blender (largest difference 0.36 mm); the
maps embedded and linked on the right channels; Root at the origin, soles on the ground, facing -Z.

Roblox Studio does not run in the container this was built in, so the files have not been opened in
Studio itself.
