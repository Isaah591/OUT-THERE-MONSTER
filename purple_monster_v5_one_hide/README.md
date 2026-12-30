# Purple Monster V5: one hide from head to feet (preview, not approved yet)

The head and both hands now have the same hide as the body: the same creases and wrinkles, the same shine, the same drift of colour. Everything is on a **copy**. Nothing has been exported: there is no new Roblox file, no new texture and no new download.

**Your backups, all unchanged.** The version with the longer teeth and the old head and hands is `purple_monster_v5_long_teeth/` (commit a1730c9). The current Roblox model is `purple_monster_v5_r3/` (commit 351a0cf).

**Teeth.** "The longer teeth version" is taken as **B: Overgrown**, the longer of the two. The hide is also built with A: Long; sheet 7 shows both faces. It was grown once for each, so single creases fall a little differently.

## What was different, and what it is now

Head and hands came from an older, smooth and waxy surface. Measured over the whole surface:

| | Head before | Hands before | **Body** | Head now | Hands now |
|---|---|---|---|---|---|
| Roughness (smoothest tenth / middle / roughest tenth) | 0.80 / 0.94 / 0.95 | 0.77 / 0.93 / 0.95 | **0.85 / 0.90 / 0.93** | 0.87 / 0.90 / 0.93 | 0.86 / 0.90 / 0.93 |
| Average colour (red, green, blue, linear, times 1000) | 6.0 / 2.4 / 14.4 | 5.9 / 2.9 / 16.5 | **4.9 / 1.9 / 10.1** | 4.8 / 1.9 / 10.3 | 4.7 / 1.9 / 10.1 |
| How much light and dark vary | 0.63 | 0.73 | **0.56** | 0.49 | 0.48 |
| Light left in the hollows (1 = no shading in the creases) | 0.96 | 0.98 | **0.69** | 0.73 | 0.76 |

- **Surface detail:** grown with the body's own recipe, not an imitation: the same nets of creases in the same sizes, the same fine grain, cords and small swellings. The creases run up the neck and over the skull, and down the arms into the claws.
- **Colour variation:** the body drifts between blue-violet and burgundy in patches. Head and hands were one even, bluer tone. They now drift in the same way and over the same range. The bright chin and knuckles are gone.
- **The seams:** the strip of neck and forearm beside the old parts had been smoothed and tinted to meet the wax. It has its hide back, so there is no border left at the neck or the wrists.
- **The claws** have the hide too, but drawn tight: fine lines along their length instead of cross creases, so that they still read as claws. The hide runs out into them without a border.
- **Kept as they were:** the warm raw rim of the mouth, the black eye sockets, the dark split in the skull.

## What stayed the same

- Teeth, gums, mouth and eye sockets: compared point for point, nothing has moved and no colour has changed. The same goes for the body from 18.5 cm beyond the head and the hands.
- The head and the hands keep their shape. Only the skin's own relief is new: half of the points moved less than 0.5 mm, 95 % less than 1.6 mm, the furthest 3.6 mm (the bottom of a crease).
- Outline of head and arms from the front, the side and above: the size differs by 0.03 % at most. 95 % of the edge lies within 1 mm of the old one, the furthest spot 3 mm.
- No open edges, no loose piece. The relief runs out at the lips and is never deeper than about a fifth of the flesh under it, so that no crease can go through a thin flap.

## Worth knowing

- The drips and plates on the skull and the hands are still there, with the same shape. They stand out less, because the gloss that outlined them is gone and creases run across them.
- Light and dark vary a little less on head and hands than on the body (0.49 and 0.48 against 0.56): the body also has its scars and dark openings, and none of those were added to the head or the hands.

## Pictures (`renders/`)

- `1_full_body_day`: **the final full-body comparison**, before and after, from four sides in the same daylight
- `2_full_body_night`: the same by torchlight
- `3_head_day`, `4_hands_day`: head and hands close up, from all sides
- `5_head_night`, `6_hands_night`: the same by torchlight
- `7_teeth_a_or_b`: the new hide with each length of teeth

They show the detailed sculpts with the colours and shine of the Roblox version, not a Roblox file. Before and after have the same camera and the same light in every pair.

## After approval

This becomes the next game model (R4) in a folder of its own, with a new file name, new textures and all of R3's import checks repeated. Then the rig.

## Files

- `src/onehide.py`: grows the hide on the head, the hands and the strips beside them
- `check.py`: what changed and what did not
- `pictures.sh`, `sheets.py`: the pictures; `build.sh`: everything in order
