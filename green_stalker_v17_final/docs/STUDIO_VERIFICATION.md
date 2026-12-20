# Green Stalker V17 final - checking it in Roblox Studio

This guide takes the rigged V17 C into Roblox Studio and checks it there, step by step. It uses the import settings
of `docs/ROBLOX_IMPORT.md` and a small kit, `studio/GreenStalkerV17_Studio.rbxmx`. The kit measures what Studio
made of the files against the model's own numbers.

**Nothing here changes the model.** The FBX files are only imported. The kit never touches the meshes, the
skeleton's rest pose or the skin weights. `setup()` changes Studio-side settings only (the pupils' material, two
lights, the AnimationController, anchoring), all in one undo step. If a check fails, the fix is almost always an
import setting; see "If something is wrong" below.

It takes about 30 to 45 minutes.

## The six checks, and where each is done

| # | What you asked to verify | Steps | How |
|---|---|---|---|
| 1 | The FBX imports with the complete 20-bone skeleton | 1, 3 | `report()`: every bone, its parent and its joint position; the scale; not mirrored |
| 2 | All eight parts keep their appearance and materials | 1, 3, 4, 5 | `report()`: eight skinned MeshParts, the four maps on each textured part, Neon pupils; then by eye against the renders |
| 3 | Head, jaw, eye, arm and leg movement | 6 | `poses()`: all 33 test poses, each joint measured in Studio; each mesh's deformation measured where Studio allows; by eye against the pose sheets |
| 4 | The four clips import and play | 7, 8 | `clips()`: length, looping, priority, which bones, and every sample frame; then `GS17ClipTest` plays them |
| 5 | Its appearance at normal gameplay distances | 9 | `views()`: ten camera positions from 6 to 250 studs; then a play test |
| 6 | No gaps, broken joints, missing textures or deformation issues | 3 to 9 | all of the above, plus looking closely at the joints |

## What you need

- Roblox Studio, up to date.
- These folders from `green_stalker_v17_final/`:
  - `export/` - the character and the four clips;
  - `studio/GreenStalkerV17_Studio.rbxmx` - the kit;
  - `renders/` - to compare with;
  - `textures/` - only needed if a map goes missing.
- A new place: **File > New > Baseplate**. Save it, for example as `GreenStalkerV17_Test.rbxl`.
- These windows open, from the **View** tab: **Explorer**, **Properties**, **Output** and **Command Bar**.

## Reading the kit's output

The kit's functions are run from the **Command Bar**, one line at a time. Each line it prints starts with `[GS17]`
and a verdict:

| Verdict | Meaning |
|---|---|
| `PASS` | measured and right |
| `WARN` | works, but a setting is not as planned (the line says what to change); printed in orange |
| `FAIL` | wrong; the line says the likely cause and the fix; printed in orange |
| `INFO` | information only, such as which way it faces or what the importer added |

Each run ends with a summary line: `===== report: 35 passed, 0 warnings, 0 failed =====`.

Everything printed is also kept in a ModuleScript, `ServerStorage.GreenStalkerV17_Studio.GS17_Results`. Double-click
it to open the text, then select all and copy it to send back.

---

## Step 1 - import the character

1. **Avatar** tab (or **Home**) > **Import 3D**. Choose `export/GreenStalkerV17.fbx`.
2. In the importer's settings, set:

   | Setting | Set to | Studio's default | Why |
   |---|---|---|---|
   | Rig General > **Rig Type** | **Custom** | | it has its own 20 bones; it is not an R15 character |
   | File Geometry > **Scale Unit** | **Stud** | | the file is made in studs |
   | File Transform > **World Forward** / **World Up** | **Front** / **Top** | | the file is Z forward, Y up |
   | **Keep Zero Influence Bones** | **on** | off | the `Root` bone carries no skin weight, and without this Studio drops it; the clips need it |
   | **Merge Meshes** | **off** | off | keeps the eight MeshParts separate, each with its own maps |

3. The preview should show the creature standing on the grid, facing you, about **8.4 studs** tall. If the importer
   lists warnings, copy them down; they are worth sending back.
4. Click **Import**. Studio uploads the meshes and the 28 maps, so you need to be signed in. This takes a minute.

The Explorer should now hold a Model, `GreenStalkerV17`, in the Workspace. It contains:
- the eight MeshParts, `GreenStalkerV17_Head` to `GreenStalkerV17_RightLeg`;
- the bones, `Root > LowerTorso > UpperTorso > ...`, probably inside a part the importer adds (often called
  `RootPart`).

It may also hold an `AnimationController` and an `InitialPoses` folder. Leave `InitialPoses` where it is.

Move or turn the creature only as a whole Model, never part by part.

## Step 2 - add the check kit

Right-click **ServerStorage** > **Insert from File...** and choose `studio/GreenStalkerV17_Studio.rbxmx`.

ServerStorage now holds `GreenStalkerV17_Studio`, which contains:
- `GS17Check` and `GS17Data` - ModuleScripts;
- `GS17ClipTest` - a Script.

Nothing in it runs by itself. The ModuleScripts run only when you call them from the Command Bar, and a Script in
ServerStorage never runs.

The commands below are written out in full. A shorter form: run this line once,

```lua
GS = require(game.ServerStorage.GreenStalkerV17_Studio.GS17Check)
```

and then type `GS.report()`, `GS.poses()` and so on. If Studio later gives an error about `GS`, run that line again.

## Step 3 - `report()`: what the import made

```lua
require(game.ServerStorage.GreenStalkerV17_Studio.GS17Check).report()
```

It finds the creature by itself (or select it in the Explorer first) and checks:

- **bones**: all 20, with the names and parents of `docs/RIG_HIERARCHY.md`, and what `Root` hangs from;
- **scale** and **joints**: one stud per stud of the file, and every joint where the model has it (to 0.02 studs);
- **upright**, **facing** and **mirror**: standing straight, which way it faces, and that `LeftEye` and
  `LeftUpperArm` are on the creature's own left;
- **axes**: how the importer set the bones' own axes. This matters for importing the clips in step 7;
- **parts** and **mesh**: eight MeshParts, each skinned, each where its mesh should be;
- **maps** and **eyes**: a SurfaceAppearance with the colour, normal, roughness and metalness maps on each of the
  seven textured parts; the pupils Neon red;
- **height**: 8.406 studs, feet on the ground point;
- **animator**, **physics** and **render**: the AnimationController and Animator, anchoring, and RenderFidelity;
- **skin**: Studio may let a script read the uploaded meshes back. If so, it checks each mesh's triangles, its
  weights (which bones, at most four per vertex) and that the rest pose sits where the model has it. If Studio
  does not allow it, one `INFO` line says so. The deformation is then judged by eye in step 6, and the joints are
  still measured.

Before step 4, a few warnings are normal: the pupils not yet Neon, no Animator, and the parts not anchored. Any
`FAIL` is worth stopping for; see "If something is wrong".

## Step 4 - `setup()`: the Studio-side settings

```lua
require(game.ServerStorage.GreenStalkerV17_Studio.GS17Check).setup()
```

This does what `ROBLOX_IMPORT.md` steps 3 and 4 ask for:
- sets the pupils (`GreenStalkerV17_Eyes`) to Neon, colour (255, 3, 1), and removes any SurfaceAppearance the
  importer gave them, since it would hide the Neon;
- adds a red PointLight, `GS17_EyeGlow` (Brightness 1.5, Range 2.5, no shadows), to each eye bone, for the glow in
  the sockets;
- adds an `AnimationController` with an `Animator`, if the import did not;
- sets the Model's `PrimaryPart` to the part holding the bones;
- anchors every part, so nothing falls during testing.

It is one undo step (Ctrl+Z). Run `report()` again afterwards. It should end with **0 warnings, 0 failed**.

## Step 5 - look at it at rest

Put it beside `renders/gs17f_rest_game_vs_highdetail.png`. Look for:

- **the green crust** on the head, body and limbs, with its relief (the normal map), not flat colour;
- **the bone-coloured teeth**, the dark gums and mouth;
- **the dark eye sockets** with the small red pupils glowing inside;
- **no grey or white part anywhere.** A grey part has lost its maps;
- **no gaps or seams** where the parts meet: at the neck, the shoulders, the waist and the hips.

The baseplate's default lighting is enough. Studio's newer lighting (Lighting > Technology: Future) shows the
maps best.

## Step 6 - `poses()`: individual movement

```lua
require(game.ServerStorage.GreenStalkerV17_Studio.GS17Check).poses()
```

This shows all 33 test poses in turn, for 4 seconds each, which is about two and a half minutes. The poses are the
ones on the sheets in `renders/`: the head turning, nodding and tilting; the jaw partly and fully open; the eyes;
each arm and leg at the shoulder, elbow, wrist, hip, knee and ankle; the torso; and three combined poses.

The camera frames each one as its sheet does. The Output names each pose and the sheet to compare with. For each
pose it measures:
- **joints**: Studio's own posed bones against the model's (to 0.01 studs);
- **skin**: if Studio let it read the meshes in step 3, every mesh's deformation against the model's (its box,
  how far it moves, and how much its edges stretch).

The camera goes back where it was at the end.

- **Slower:** `poses(8)`.
- **One group:** `poses(6, {only = "jaw"})`. The groups are `head`, `jaw`, `eyes`, `arm`, `leg`, `torso` and
  `combined`.
- **One pose, held:**
  `require(game.ServerStorage.GreenStalkerV17_Studio.GS17Check).pose("LeftKneeBend")`. Orbit round it with the
  mouse. `...rest()` returns it to rest. Pose names are listed in `docs/RIG_AUDIT.md`, and `pose("x")` lists them
  all.

What to look for:
- **the jaw** opens down and forward, with the cheek walls stretching smoothly, as on
  `renders/gs17f_poses_head.png`;
- **the eyes** turn inside their sockets;
- **elbows and knees**: the rounded knuckles fill the outside of each bend, with no hole and no flat cut face
  (`renders/gs17f_joints_closeup.png`);
- **shoulders and hips** turn without opening a gap at the body;
- **nothing is left behind**: no spikes, no stretched strips, and no texture sliding over the surface.

Two small things are known and accepted (README, "Known issues"):
- a sliver of knuckle shows under the crust plate at the creature's left elbow, at rest;
- the knee knuckles look like smooth domes in the deepest crouch and stride.

## Step 7 - import the four clips

For each of the four files in `export/animations/`:

1. Select the creature, then open the **Animation Editor** (Avatar tab). If it asks, name a new animation
   `GreenStalkerV17_<Clip>`, for example `GreenStalkerV17_PoseTest`.
2. **...** (the editor's menu) > **Import** > **From FBX Animation**, and choose the file.
   - If it asks for a rig type, choose **Custom**.
   - If it offers **Imported Rig** or **Zeroed Rotations**, start with **Imported Rig**.
   - If it asks whether to use the FBX's rig or the selected one, choose the selected creature.
3. Set **Looping** on for `Idle` only.
4. Set the priority: **...** > **Set Animation Priority**:

   | Clip | Priority | Looping | Length |
   |---|---|---|---|
   | `PoseTest` | Action | off | 52.8 s |
   | `JawOpen` | Action2 | off | 4.0 s |
   | `HeadTrack` | Action2 | off | 7.0 s |
   | `Idle` | Idle | on | 6.0 s |

5. **...** > **Save** as `GreenStalkerV17_<Clip>`. Studio keeps saved clips in `ServerStorage.RBX_ANIMSAVES`.

Then check all four:

```lua
require(game.ServerStorage.GreenStalkerV17_Studio.GS17Check).clips()
```

For each clip it checks:
- the length, Looping and Priority;
- which bones it keys. `JawOpen` keys only the Jaw, and `HeadTrack` only the Neck, Head and eyes, so they layer
  over `Idle` without freezing the body;
- then, frame by frame, where every bone goes and how it turns, against the exported clip. That is 37 sample
  frames for `PoseTest`, 9 for `JawOpen`, 11 for `HeadTrack` and 7 for `Idle`.

**If a clip fails** with "the rotations did not import as exported", the Animation Editor read the bones' axes
the other way. Import that clip again with the other option (**Zeroed Rotations** instead of **Imported Rig**, or
the other way round). Save it over the old one and run `clips()` again. The `axes` line of `report()` says which
way the importer set them.

## Step 8 - watch the clips play

1. Drag `GS17ClipTest` from `ServerStorage.GreenStalkerV17_Studio` into **ServerScriptService**.
2. Press **Run** (F8). The Script plays, in order:
   - `Idle` on its own;
   - `JawOpen` over `Idle`;
   - `HeadTrack` over `Idle`;
   - `PoseTest`, naming each of its 33 poses as it holds it.

   It takes about 75 seconds, and on the server it measures the jaw at 18 and 40 degrees.
3. Press **Stop**. Drag `GS17ClipTest` back into `ServerStorage.GreenStalkerV17_Studio`.

The saved clips play through temporary IDs that work only inside Studio. For the game, publish each clip:
**...** > **Publish to Roblox**. Then paste its ID into the `IDS` table at the top of `GS17ClipTest`, which then
plays the published clips, also in Play (F5).

## Step 9 - `views()`: normal gameplay distances

```lua
require(game.ServerStorage.GreenStalkerV17_Studio.GS17Check).views()
```

The camera stops at ten places, 4 seconds each, and the Output says what to look for at each:

| Distance | Where the camera is | What to look for |
|---|---|---|
| 6 and 10 studs | in front, at a player's eye level | the face, the sockets, the red pupils and teeth, the crust |
| 15 studs | a third-person camera, from either front corner | the shoulders, arms and knuckled elbows; nothing missing or flipped |
| 25 studs | its side, then behind | the hunched profile; the back and the backs of the legs, with no holes |
| 40, 70 and 120 studs | the approach | the silhouette and the dark head still read; the eyes still show red at 40 |
| 250 studs | far off | where Roblox may switch to a lower level of detail |

Then press **Play** (F5) and walk round it. A default player is about 5 studs tall; the creature is 8.4 studs.

The MeshParts are on RenderFidelity **Automatic**, which keeps full detail within about 250 studs. If the head
looks coarse too soon, set the Head and Jaw to **Precise**, which always uses full detail but costs performance.

## Step 10 - what to send back

- The text of `ServerStorage.GreenStalkerV17_Studio.GS17_Results`: open it, then select all and copy.
- Any warnings the importer listed in step 1.
- A screenshot of anything that looks wrong, with the pose or view it was in.

---

## If something is wrong

| What you see | Likely cause | Fix |
|---|---|---|
| `FAIL bones ... missing: Root - ... Keep Zero Influence Bones` | Keep Zero Influence Bones was off | delete the model; import again with it on |
| `FAIL scale ... read as metres` (or `centimetres`) | Scale Unit was not Stud | import again with Scale Unit = Stud |
| `FAIL mirror`, or the creature lies down or faces away | World Forward / Up | import again with Front / Top (turning the whole Model is fine) |
| `FAIL parts ... was Merge Meshes on?` | Merge Meshes was on | import again with it off |
| `FAIL mesh ... NOT skinned` | Rig Type was No Rig | import again with Rig Type = Custom |
| `FAIL maps` or a grey part | the maps did not come through | add a SurfaceAppearance to that part and set its four maps from `textures/GreenStalkerV17_<Part>_*.png` (`ROBLOX_IMPORT.md` step 2) |
| `WARN eyes` | the pupils are not Neon yet | `setup()` |
| `WARN animator` / `WARN physics` | no AnimationController, or loose parts | `setup()` |
| `INFO skin ... did not let the script read the uploaded meshes` | Studio did not allow EditableMesh here; it may need the place published and the API allowed | nothing is wrong. Judge the deformation by eye in step 6; the joints are still measured. To measure it too, publish the place. If Game Settings > Security offers Allow Mesh / Image APIs, turn it on. Then run `report()` again |
| `FAIL ... rotations did not import as exported` (clips) | the Animation Editor read the bones' axes the other way | import that clip again with the other option (step 7) |
| `WARN ... also keys ...` (JawOpen, HeadTrack) | the editor added keys on other bones | delete those bones' tracks in the Animation Editor and save, so the clip layers over Idle |
| `FAIL error ... please send this line back` | the kit itself hit something unexpected | send the line; nothing in the place was changed |

If a fault survives a fresh import with the right settings, that is the first real issue with the files. Send the
report. Only then would the geometry, skeleton, weights or FBX be changed.

## Before it goes into OUT THERE

- **Clips:** publish the four clips and use their IDs. Load them with
  `model.AnimationController.Animator:LoadAnimation(...)`.
- **Collisions:** a skinned mesh collides with its rest shape, not its pose. Give the creature a simple invisible
  hitbox, welded to the part holding the bones. Turn CanCollide (and CanTouch) off on the eight MeshParts.
- **Anchoring:** `setup()` anchors everything for testing. The game's own movement code decides whether to
  unanchor it, or to keep it anchored and move it with `Model:PivotTo`.
- **Size:** to make it bigger or smaller, use `Model:ScaleTo` on the whole Model, so that the bones scale with the
  meshes.
- **Tidying up:** the kit (`ServerStorage.GreenStalkerV17_Studio`) and `ServerStorage.RBX_ANIMSAVES` are for
  testing. They never run in the game, and can be deleted from the shipping place.

## How the kit was tested

There is no Roblox Studio in the container this was made in. So the kit was run outside Studio, with Lune (an
open-source Luau runtime that has Roblox's data types and instance tree), by `studio/tests/run_tests.luau`. It
uses fixtures written from the game model by `src/gs17f_studio.py --fixtures <folder>`.

The test builds what the importer should make: a Model with a RootPart, the 20 bones with their rest CFrames from
the FBX, and the eight skinned MeshParts with their maps. It stands that model somewhere in the place, turned. It
builds it twice, once with each of the two ways an importer may set the bones' own axes, and it mocks the
EditableMesh read-back.

**All 115 checks passed:**
- **report()** passes a correct import, both ways.
- **report() catches each broken import** below, with the right fix:
  - no Root bone;
  - read as metres, or as centimetres;
  - a MeshPart missing, or one not skinned;
  - a map missing, or a tinted map;
  - plastic pupils;
  - mirrored, or tilted;
  - no AnimationController, or loose parts.
- **pose()** sets every bone's Transform to Blender's own pose for it, to 0.0001 studs. The deformation check
  agrees with the model on all 33 poses, and it flags a jaw whose weights were moved onto the wrong bone.
- **clips()** passes clips saved as exported, and fails the same clips on a rig whose bones' axes differ.
- **clips() catches wrong settings:** Looping, priority, extra keys, a clip cut short, a clip not saved.
- **setup(), poses(), views() and GS17ClipTest** run through. They change only what they say, and put the camera
  back. GS17ClipTest measures the jaw at 18 and 40 degrees.

What the test cannot show is Studio's own importer and renderer. That is what the steps above are for.
