# Green Stalker V3: concept analysis and how the model is built

**Source:** the approved sheet `reference/green_stalker_v3_concept_sheet.webp`, titled "GREEN STALKER v3 – FINAL CONCEPT":

- four views: front, three-quarter, side and rear;
- four detail panels: head, torso, arm and leg.

**Measurements:** `src/gs3_concept.py`, stored in `analysis/concept_measurements.json`. The silhouette comparison with the finished model is `src/gs3_silhouette.py`, stored in `analysis/silhouette.json`.

**Scope:**

- V3 is a new model in its own folder.
- Nothing is taken from ASTRA R08, and no ASTRA R08 file is read or changed.
- The earlier Green Stalker folders (`green_stalker/`, `green_stalker_v2/`, `green_stalker_v2_refined/`) are not changed.
- Generic tooling (the SDF and marching-cubes helpers, the studio, and the FBX export and read-back code) follows the earlier Green Stalker scripts. Every shape is new.

## 1. What the concept shows

| Feature | Concept | How the model builds it |
|---|---|---|
| Silhouette | A tall, hunched, blocky humanoid: <ul><li>a broad trunk;</li><li>heavy shoulders;</li><li>two thick column arms hanging a little away from the body;</li><li>two column legs on heavy plinth feet.</li></ul> Not a muscular human. | Signed-distance forms meshed with marching cubes. Each column is a chain of rounded-rectangle sections that taper and bow slightly (`gs3_body.Seg`, `Chain`). Slightly blocky (Roblox-like) but never a cuboid. |
| Posture | The head is thrust forward and low, about level with the tops of the shoulders, the face pitched a little down: watching, not lunging. | Built in this pose. The bind pose is the creature standing still and staring, so it reads correctly with nothing playing. |
| Head | A skull, not a helmet: <ul><li>a squarish, bumpy cranium;</li><li>two deep, arched sockets, each with a small red pupil far inside;</li><li>a long open maw with two rows of long, irregular, aged teeth.</li></ul> The face leans back and the upper jaw juts. | `gs3_head`: <ul><li>a squarish superellipsoid cranium, about 0.40 m across the temples, with a full occiput at the back;</li><li>a face block whose sides lean into temples (no brim);</li><li>brow ridges arched over each socket and cheekbones under them, running diagonally down to the corners of the upper teeth, so bone rings each socket;</li><li>squarish, tapering socket tunnels about 8 cm across (wider under the brow) with ragged rims stained dark round the opening, their outer corners lower (watching, not scowling), with emissive pupils;</li><li>a rounded U-shaped upper arch with gums and individual tapered, curved teeth 4 to 13 cm long, shortening toward the corners;</li><li>a separate mandible opened 36 degrees on its hinge;</li><li>cheek walls of fibre and plating set in between the jaws.</li></ul> |
| Surface | Weathered plating like bark: <ul><li>rows of lobed, leaf-like plates hanging over each other;</li><li>finer scaly plates, cracks, pits and flaking;</li><li>yellow-green moss on upward faces;</li><li>dark crevices.</li></ul> Not smooth, and not armour. | Rows of lobed plates (`Row`, `gs3_crust.leaf`), each standing proud at its edge and thinning upward. Over them: <ul><li>overlapping bark plates;</li><li>a finer layer of scale-plates;</li><li>cracks, pores, pits, chips and flaked layers (`gs3_crust.decay_bark`).</li></ul> |
| Exposed tissue | Dark burgundy, rope-like fibre bundles in every opening, running along the limbs and converging in the chest. | Twisted ropes in two layers under the plating (`gs3_crust.ropes`). They follow each limb and fan out from below the chest opening. |
| Openings | <ul><li>A large heart- or V-shaped opening on the chest.</li><li>Almond-shaped windows under the plate rows on the limbs and torso.</li><li>Large openings on the upper arms, forearms, thighs and shins.</li></ul> | <ul><li>`v_field`: the chest V.</li><li>`windows` / `window_list`: random and placed windows under each row's edge.</li><li>`Tear`: placed openings.</li></ul> Each opening is terraced through three layers of plating. |
| Arms | Equal length and thickness, curved, ending in blunt stumps: **no fingers**. | Mirrored exactly from one definition. A flat, slightly rounded stump at the wrist end. |
| Legs and feet | Thick columns with a gap between them; broad, heavy plinth feet. | Thigh and shin columns with a bow at the knee. The foot is a flared rounded block merged into the shin. |
| Things to avoid | Metal rods, handles, mushrooms, random protrusions, exaggerated limbs, a helmet or watermelon head. | None are modelled. The jaw hinge is hidden behind the cheek walls, and the skull's sides run into the cheekbones without a rim. |

## 2. Measured on the sheet (creature 2.35 m tall)

The silhouette is cut from each view: the creature's warm, saturated pixels against the near-black studio.

| View | Height (px) | Widest (m) | Shoulders (m) | Hips (m) |
|---|---|---|---|---|
| Front | 482 | 1.52 | 1.18 | 1.26 |
| Three-quarter | 477 | 1.34 | 1.02 | 1.25 |
| Side | 471 | 0.93 | 0.72 | 0.55 |
| Rear | 471 | 1.47 | 1.16 | 1.24 |

Widths in the front view at a ladder of heights (metres):

| z (m) | 2.25 | 2.10 | 1.95 | 1.80 | 1.65 | 1.50 | 1.35 | 1.20 | 1.05 | 0.90 | 0.75 | 0.60 | 0.45 | 0.30 | 0.15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Span | 0.39 | 0.39 | 0.92 | 1.13 | 1.16 | 1.28 | 1.38 | 1.46 | 1.47 | 1.49 | 1.47 | 0.76 | 0.81 | 0.88 | 0.92 |

- Above 1.95 m: only the head, about 0.39 m wide.
- From 1.95 m down to the hands (about 0.70 m): arms and trunk together.
- Below that: the two legs and feet.

The views do not agree perfectly with one another; the sheet is painted, not projected. Two examples:

- The three-quarter panel places the head further forward than the side view does.
- The side panel is turned a few degrees toward the front.

So the silhouette check sweeps the camera's azimuth around each view and keeps the best fit, and the three-quarter view counts less than the others.

Colour, measured on the creature's pixels (lit half: the brighter 50%):

| Panel | Hue (deg) | Saturation | Value | Burgundy share | Moss share |
|---|---|---|---|---|---|
| Front | 35.5 | 0.48 | 0.24 | 13% | 9% |
| Rear | 37.5 | 0.49 | 0.22 | 11% | 11% |
| Head detail | 33.5 | 0.46 | 0.31 | 9% | 9% |
| Torso detail | 34.3 | 0.47 | 0.28 | 23% | 10% |
| Arm detail | 33.1 | 0.42 | 0.29 | 15% | 10% |
| Leg detail | 35.1 | 0.48 | 0.25 | 14% | 7% |

The plating is a warm olive-khaki brown (hue about 34 degrees), not a bright green. Yellow-green moss covers about a tenth of the creature, and the burgundy fibres about an eighth (a quarter on the chest). The palette in `src/gs3_materials.py` is sampled from these panels.

## 3. Proportions used (metres; the creature faces −Y, its left is +X, Z up)

| Joint | Position |
|---|---|
| Pelvis / Spine / Chest | (0, 0.025, 1.13) / (0, 0.025, 1.33) / (0, 0.010, 1.56) |
| Neck base | (0, −0.08, 1.89) |
| Skull-base knuckle (Head pivot) | about (0, −0.17, 2.07) |
| Jaw hinge | under the cheekbones, about (0, −0.24, 2.03) |
| Shoulder / elbow / wrist / stump end | (0.42, 0.06, 1.77) / (0.53, 0.015, 1.32) / (0.57, −0.08, 0.975) / (0.59, −0.15, 0.70) |
| Hip / knee / ankle | (0.17, 0.03, 1.08) / (0.235, 0.012, 0.62) / (0.27, 0.04, 0.20) |

The left and right sides are exact mirrors, so both arms (and both legs) have the same length and thickness. Each arm leans out in one gentle line from shoulder to stump, as the arm edges measured on the front and rear views do; the forearm and stump are the thickest part of the arm.

## 4. Build order and checks

1. **High-detail source** (`gs3_highdetail.py`):
   - every piece meshed from its field: body voxels 2.5 mm, head 1.4 mm;
   - tagged per vertex (plating, fibre, gum, dark cavity; depth below the plating; torn walls);
   - decimated where the surface is flat;
   - saved as `model/green_stalker_v3_highdetail.blend`.
2. **Renders and comparison** (`gs3_render.py`, `gs3_silhouette.py`):
   - the concept's four views and four detail framings, from the same angles;
   - the sheet's panels above the model's;
   - silhouettes scored as IoU.
3. **Game model** (`gs3_game.py`), separate from the source:
   - eight MeshParts, each under 10,000 triangles (Head, Jaw, Eyes, Torso, LeftArm, RightArm, LeftLeg, RightLeg);
   - smart-projected UVs;
   - colour, normal, roughness and metalness baked from the high-detail model at 2048 px and delivered at 1024 px.
4. **Rig** (`gs3_rig.py`, `gs3_anim.py`, `gs3_audit.py`):
   - 23 bones in a Roblox-friendly hierarchy (Root > Pelvis > Spine > Chest > Neck > Head > Jaw and the eyes; Shoulder > UpperArm > LowerArm > Hand; UpperLeg > LowerLeg > Foot);
   - smooth skin weights, at most four bones per vertex;
   - test clips;
   - a deformation audit of every joint through its range.
5. **Export** (`gs3_export.py`): FBX with Roblox's settings, read back three independent ways.
6. **Previews, docs and package** (`gs3_preview.py`, `gs3_docs.py`, `gs3_package.py`).
