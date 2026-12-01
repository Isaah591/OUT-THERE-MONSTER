# Green Stalker - analysis and modelling plan

Written before any modelling.  Reference: the old game's screenshot
(`reference/green_stalker_old_game_screenshot.webp`); measurements and colours from
`src/reference.py` (`analysis/reference.json`, `reference/green_stalker_reference_annotated.png`).
This project is separate from ASTRA R08: its own folder, scripts, files and names; nothing of
ASTRA's is read or changed except generic helper code that was copied in (studio lighting, render
and FBX-check helpers).

## 1. What the reference shows

The screenshot shows the head, the torso and the tops of the arms from slightly above and left of
the front.  The legs, the hands and the back are out of frame.

| Feature | In the screenshot | Measured |
|---|---|---|
| Build | Blocky, R6-like humanoid: a drum head on a wide, shallow box torso; box arms hanging beside it | arm width 0.39 x torso width |
| Head | A vertical cylinder, faceted into vertical staves; flat top with a thin rim; overhangs the front of the torso | diameter 0.77 x torso width; as tall as it is wide |
| Face stave | The stave between the eyes stands slightly proud and runs down into a stepped upper lip | - |
| Eye sockets | Dark vertical rectangles about a third of the way down; a dark slanting bar on each socket's top reads as an angry brow | socket width 0.14 x head diameter, top at 0.26 and bottom at 0.46 of the head height |
| Pupils | One glowing red point deep in each socket, each placed on its own (the creature's right one a little lower) | about 32 degrees either side of the face centre, at 0.37 of the head height |
| Tear streaks | A dark vertical streak from each socket's inner bottom down to the mouth | - |
| Mouth | A wide jack-o-lantern grin wrapping about 115 degrees round the drum; both edges stepped like a staircase; the lower edge a deep U; pitch black inside | corners at 0.51, top edge centre at 0.62, bottom centre at 0.84 of the head height |
| Gums | A dark-red ledge along both edges of the grin, stepped with them | - |
| Teeth | Chunky, irregular cuboids (no fangs), each its own size and tilt | about 12 upper, 14 lower |
| Chest | A deep, dark cavity (elongated octagon) in the middle of the torso front, with three pairs of sand-coloured planks slanting down to the middle over it - a ribcage of chevrons that stop short of meeting | cavity 0.52 x torso width; planks 0.39 x 0.11 x torso width, pairs 0.29 apart, 21 degrees |
| Surface | Corroded metal: olive-black with brown and rust-brown blotches (Roblox's CorrodedMetal look); planks and teeth like weathered wood / bone | body `#222114` / `#392D1A` / rust `#482C1B`; teeth `#8B6E39`; planks `#846630`; gums `#300E0D`; eyes `#FF1007` |

## 2. Decisions for what the screenshot does not show

- **Legs**: R6-like - two heavy square legs under the torso, as long as the torso is tall, each
  half its width; split at the knee; heavy block feet that stick forward, with a toe block.
- **Hands**: the old arms were plain blocks.  The arm keeps its block silhouette down to the hips;
  below it a blocky palm and four digits (three long fingers and a thumb, two segments each, blunt
  chipped tips).  The fingertips hang to mid-thigh - a little longer than a person's, which suits
  a creature that stands still and watches.
- **Back**: plain corroded plates, riveted seams; no features.
- **Scale**: 2.22 m (7.9 studs) tall - taller than a player, short enough to pass a large door.
  Scale it in Studio with `Model:ScaleTo` if the game needs another size.

## 3. Proportions (metres; the creature faces -Y, its left is +X, Z up)

| Part | Size | Position |
|---|---|---|
| Torso | 0.74 wide, 0.40 deep, 0.82 tall | z 0.84 - 1.66 |
| - pelvis block | 0.71 x 0.38, 0.26 tall | z 0.84 - 1.10 |
| - chest block | 0.74 x 0.40, 0.59 tall (overlaps the pelvis block) | z 1.07 - 1.66 |
| Head (drum) | radius 0.29, 0.56 tall, 24 staves | z 1.66 - 2.22 |
| Arms | 0.29 x 0.34 section, beside the torso | centres at x = +-0.525 |
| - shoulder cap / upper arm / forearm | 0.12 / 0.34 / 0.30 long | z 1.66 - 1.54 - 1.20 - 0.90 |
| - palm / fingers | 0.13 / 0.16 long | to z 0.61 |
| Legs | 0.34 x 0.38 section | centres at x = +-0.19 |
| - thigh / shin / foot | 0.34 / 0.37 long / 0.13 tall, 0.50 long | hip z 0.90, knee 0.50, ankle 0.16 |

## 4. Construction (high-detail model)

The creature is built the way its look suggests - an iron puppet of heavy blocks - and every
block is a separate, closed piece:

- **Head**: a 24-stave drum.  The grin is cut through the staves (each half-stave is one step of
  the staircase outline), 0.22 m deep, so the steps of the old model come out of the construction.
  The face stave stands proud.  Sockets are rectangular pits with heavy brow plates slanting down
  toward the middle; the tear streaks are grooves.  Each pupil is its own glowing piece, placed
  separately.  The **jaw** is the lower part of the drum, split along the grin's lower edge at
  the front and a level line at the sides and back; it hinges near the back of the head, so the
  whole lower drum can drop open.  Gums are dark-red ledges along both stepped edges; the teeth
  are 26 individual cuboids, each with its own size, tilt, chips and wear.
- **Torso**: a pelvis block and a chest block of riveted corroded plates.  The chest has a deep
  octagonal cavity with a dark interior; six planks with splintered ends are nailed across it in
  three chevrons.
- **Arms**: shoulder cap, upper arm, forearm, palm, three fingers and a thumb (two segments each).
- **Legs**: thigh, shin, foot, toe block.
- **Joints**: where a piece meets its parent it ends in a rounded knuckle (a dome for ball joints,
  a cylinder for hinges) centred on the joint and hidden inside the parent at rest, so a bent joint
  shows the knuckle instead of a gap - the geometry never stretches.
- **Surface detail**: bevelled, chipped edges, dents, pitting, plate seams and rivets in the
  geometry; rust, grime and wear in procedural materials.

## 5. Game-ready model

- Meshes for Roblox: `GreenStalker_Body` (torso, arms, hands, legs), `GreenStalker_Head` (skull,
  jaw, gums, teeth, mouth and socket interiors), `GreenStalker_Eyes` (the two pupils) - each well
  under 20,000 triangles.
- The game meshes are the same blocks with small bevels and no displacement; UV-unwrapped and
  packed per mesh; colour, normal, roughness and metalness maps (1024 px for Roblox, 2048 masters)
  baked from the high-detail model.

## 6. Rig

40 bones: Root > Pelvis > Chest > Neck > Head > Jaw, LeftEye, RightEye; per arm Shoulder >
UpperArm > LowerArm > Hand > Thumb1/2, Index1/2, Middle1/2, Ring1/2; per leg UpperLeg > LowerLeg >
Foot > Toes.  Every piece follows one bone (weight 1), so nothing stretches; the knuckles keep
the joints closed.  The jaw and each eye are their own bones.

## 7. Animation preparation

Test clips that exercise the rig for the animations to come (not gameplay): Idle (still), slow
walk, head tracking, subtle stare, a psychological-attack sequence, and a jaw-only layer.

## 8. Export and checks

Roblox's Blender settings (studs, Z Forward, Y Up, textures embedded, no leaf bones, one clip per
file); every file read back and checked (triangles, bones per vertex, Root unweighted, skeleton and
bind pose shared by all clips, textures linked, root placement); joint ranges measured.
