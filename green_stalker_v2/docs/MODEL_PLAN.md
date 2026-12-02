# Green Stalker v2: concept analysis and modelling plan

Written before modelling. Source: the approved concept sheet,
`reference/green_stalker_v2_concept_sheet.webp`. The measurements below come from
`src/reference.py` and are stored in `analysis/reference.json`; the annotated copy is
`reference/green_stalker_v2_concept_annotated.png`.

This is a new creature with its own folder (`green_stalker_v2/`):

- It is not built from the earlier Green Stalker in `green_stalker/` (a rebuild of the old Build A Boat model), and that folder is not changed.
- Nothing is taken from ASTRA R08 except generic tooling: the studio and render helpers and the FBX export and read-back code, copied in.

## 1. What the concept shows

| Feature | Concept | How it will be built |
|---|---|---|
| Silhouette | A massive block humanoid: columns for the arms and legs, a broad block torso, plinth feet. | The same block masses, with bevelled, slightly tapered and slightly curved forms in place of perfect boxes. |
| Posture | Hunched. The head hangs low and forward: its top is only 0.16 H above the shoulders, and the face is 0.12 H ahead of the chest. The jaw hangs in front of the upper chest. | Built in this pose. The bind pose is the creature's natural stance, so the model reads correctly with no animation playing. |
| Head | A skull 0.17 H wide with deep squarish sockets and a tiny red point in each. No nose. A tall open mouth with long peg teeth on both jaws. | A solid skull: a broad forehead, a horizontal brow line (not slanted), cheekbones, a short upper jaw and a separate, strong lower jaw. No overhanging cap, nothing drooping. |
| Surface | A thick crust of plating, olive and moss green, with dark crevices and small pits. The torn edges are jagged and layered. | The crust is three thin layers, torn back in steps. Moss on the upward faces, pits and cracks. Green dominant, as the brief asks: the sheet's colours lean khaki, so the palette is moved toward green. |
| Exposed tissue | Twisted, rope-like, dark red-brown tendons in the openings: running along the limbs, and converging diagonally on the chest. | Real cords with gaps between them, in two layers, twisted along each limb. |
| Openings | A large V on the chest; long openings on the outer upper arms, forearms, thigh fronts, shins and torso sides. | The same placements, kept to the scale of the sheet (red-brown stays secondary). |
| Arms | Thick columns from big shoulder blocks, hanging slightly away from the body. The hands are blunt block ends. | Upper arm and forearm with a gentle taper and bend, a defined elbow and wrist, and a blocky mitten hand with fused digits suggested by shallow creases. No fingers. |
| Legs and feet | Thick columns with a gap between them; the feet are wide plinths with a shelf on top. | Thigh and shin with a defined knee and ankle; the plinth feet are kept. |

### Measured proportions

Fractions of the total height H, from the front view:

| Feature | Fraction of H |
|---|---|
| Pupils | 0.896 |
| Upper gum line | 0.863 |
| Shoulder top | 0.838 |
| Chin | 0.764 |
| Crotch | 0.456 |
| Hand bottoms | 0.275 |
| Plinth top | 0.106 |

| Width | Fraction of H |
|---|---|
| Head | 0.171 |
| Neck | 0.144 |
| Shoulder span | 0.525 |
| Chest | 0.282 |
| Waist | 0.253 |
| Upper arm | 0.14 |
| Leg | 0.144 |
| Foot | 0.157 |
| Pupil spacing | 0.068 |
| Leg centres apart | 0.197 |

The sheet is a wide-angle perspective view, so the near limbs read a little wide; arm and leg widths are trimmed by about 10%.

## 2. Targets

Units are metres, Z up. The creature faces −Y and its left is +X; Roblox studs are 0.28 m.

| | Height (m) |
|---|---|
| Overall (head top) | 2.35 (8.4 studs) |
| Pupils | 2.10 |
| Upper gum line | 2.03 |
| Shoulder top | 1.97 |
| Chin | 1.80 |
| Crotch | 1.07 |
| Hand bottoms | 0.70 (a little above the sheet's 0.65, since the brief asks that the arms not be too long) |
| Plinth top | 0.25 |

- **Head:** 0.40 wide, about 0.43 deep, pitched down about 15° so that it looks at a standing player's face a few metres away.
- **Torso:** chest 0.66 wide by 0.46 deep; waist 0.60 wide.
- **Arms:** upper arm 0.29 thick, tapering to 0.25 at the wrist; hand 0.27; the two arms identical.
- **Legs:** thigh 0.31 thick; shin 0.29; foot plinth 0.36 wide by 0.46 deep; leg centres at X = ±0.21; the two legs identical.
- **Crust thickness:** 2.5–3 cm on the body, 2 cm on the skull.

## 3. Construction

### Signed-distance fields

Every rigid piece is a signed-distance field built in numpy and meshed with marching cubes (scikit-image). This gives sculpted, solid, closed forms: lumps, chips, cracks, layered tears and round cords with undercuts. A collection of primitive boxes could not do this.

Each piece is built in its own bone-aligned frame and then placed in the world. Within a piece:

- **Form F:** the bevelled block, tapered and bent, with broad lumps, chips and dents.
- **Crust:** what remains of the form after the tears. Each tear is a jagged region of the surface. The outer crust layer is torn widest and the inner layers progressively less, so every opening steps down in terraces. The tear outlines are stretched along the limb, which gives the hanging points seen on the sheet.
- **Core:** a base surface deep under the crust, plus two layers of round cords:
  - on the limbs, the cords run along the limb with a slow twist;
  - on the chest they fan diagonally down to the centre, and on the sides and back they run vertically.
  - Each cord carries spiral striations, like rope.
- **Result:** one closed solid, the form minus the tears, with the core added. There are no hidden inner walls, so no triangles are wasted.

The narrow band near the surface is evaluated at 2.5 mm voxels on the body and 1.5 mm on the head. Every vertex is tagged with its material (crust, tendon, gum, mouth, bone), its depth below the form and the tear walls, and these drive the shading.

### Pieces and joints

Each limb piece follows one bone rigidly, as plating does, so the textures never stretch. Where a piece meets its parent, it ends in a knuckle centred on the joint's pivot:

- a ball at the shoulders, wrists, hips, ankles, neck base and skull base;
- a cylinder at the elbows and knees.

The knuckle is wrapped in tendon cords and sits inside the parent's crust at rest, so a narrow band of dark tendon defines each joint. As the joint bends, the knuckle turns in place and fills the gap: no tearing, no stretching and no gaps through the whole range.

The torso (pelvis, spine and chest) is one continuous crust, skinned smoothly across wide bands, because its bends are small; the concept's torso has no visible joints. The neck is a short crust collar with tendons, on its own bone.

### Head

The skull is its own field:

- a broad, slightly domed cranium;
- a forehead with mild bossing and a straight, horizontal brow line;
- deep rounded-square sockets narrowing inward, with a tiny red pupil about 7 cm inside each;
- cheekbones running back to the temples;
- a short upper jaw with a gum ridge, a palate and a throat going back into the dark.

The mandible is separate geometry: a strong U-shaped jaw with a square chin, defined jaw angles and rami rising to a hinge under the cheekbones.

- **Bind pose:** the mouth is open about 14°, as on the sheet. It closes fully with the teeth interleaved and opens to about 50° in total.
- **Teeth:** 14 upper and 14 lower, each modelled individually as a tapered, slightly curved peg with its own length, thickness, lean and twist.
  - Decay: chipped and broken tips, cracks, brown stains toward the gum, and one gap.
  - The upper and lower teeth alternate, so they pass each other when the mouth closes.
- **Expression:** neutral. No grin, no slanted brows; the stare comes from the depth of the sockets and the stillness.

### Materials

Procedural Cycles materials drive the high-detail renders, and the game textures are baked from them.

| Material | Colours |
|---|---|
| Crust | Almost-black green in crevices, dark forest green and olive on the faces, deep moss on upward faces, pits, slightly paler torn edges. |
| Tendons | Dark red-brown, darker gaps. |
| Teeth | Yellowed bone, brown toward the gum. |
| Gums | Very dark red. |
| Pupils | Red emission. |

## 4. Rig

23 bones:

- Root > Pelvis > Spine > Chest > Neck > Head > Jaw, LeftEye, RightEye.
- Chest > (Left/Right)Shoulder > UpperArm > LowerArm > Hand.
- Pelvis > (Left/Right)UpperLeg > LowerLeg > Foot.

These are the bones the brief lists, plus two eye bones. They let the pupils drift while staring, and they anchor the red glow lights in Roblox (a Bone is an Attachment). Ranges and pivots are documented in `docs/SKELETON.md`.

## 5. Game model

The game meshes are built from the same fields with the fine detail turned down, at 5–6 mm voxels, then decimated. They are split into eight Roblox MeshParts so each region gets its own 1024 px textures:

| MeshPart | Contents |
|---|---|
| Head | Skull and upper teeth |
| Jaw | Mandible and lower teeth |
| Eyes | The two pupils |
| Torso | Pelvis, torso and neck |
| LeftArm, RightArm | One arm each |
| LeftLeg, RightLeg | One leg each |

- **Budget:** each part far below Roblox's 20,000-triangle limit, about 50,000 triangles in total.
- **Textures:** one UV map per mesh. Colour, normal (OpenGL), roughness and metalness (zero) are baked from the high-detail model.

## 6. Animation preparation

Test clips, not finished animation, with no gameplay logic:

- **Idle:** almost motionless.
- **SlowWalk:** deliberate and unusually slow.
- **HeadTrack:** slowly turning to the player.
- **Stare:** eye contact held.
- **HeadTilt:** small and unsettling.
- **PsychAttack:** a 10 s sequence that keeps eye contact.
- **JawOpen:** jaw only, for layering.

## 7. Checks

- **FBX read-back:** the meshes, skeleton, skin and every clip are read back through two independent FBX readers.
- **Joint audit:** every joint is swept through its range to show that the pieces stay interlocked and each bone moves only its own pieces.
- **Deformation renders:** posed renders of the major joints.
- **Previews:** front, side, rear and three-quarter renders, close-ups matching the concept's panels, and a side-by-side with the concept.

## 8. Changes made while modelling

These changes were made after the plan above, as the model was rendered and compared with the concept.

| Area | Change |
|---|---|
| Joints | The plan had a band of exposed tendon at each joint. It looked like coiled springs, so the joints became overlapping plating instead: each child piece has a domed top that turns inside a cuff on the parent (see `docs/SKELETON.md`). Tendons now show in the tears, the chest V and the cheeks. |
| Mouth | The plan had a 14° bind pose. It is now open 25°, which is closer to the concept's tall gape. The gum lines are level in the bind pose and droop slightly at the corners, and the arches are narrower, so the mouth never reads as a grin. Dark tendon cords and a membrane close the sides of the mouth. |
| Teeth | 17 upper (one lost) and 15 lower, against 14 and 14 in the plan. They are crowded at the front, staggered in two rows, and longest at the corners. |
| Sockets | The pupils sit about 6 cm inside rather than 7, so they still glow when the creature is seen from three-quarters. |
| Surface | Cracked plating (cells split by cracks, some plates flaked off), layered erosion, large chips on edges and broad undulation were added to the crust. Together they break up the blocky silhouette the way the concept's surface does. |
| Skull base | The neck runs into the underside of the skull. The head's pivot knuckle sits inside the skull rather than showing behind it. |
