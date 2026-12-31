# Purple Monster V5 R4: why it looks navy and black in the game, and four colour tests

The model is not changed here. This folder holds the investigation, the test files and a small Studio kit for comparing them in the real game. R4 itself (`purple_monster_v5_r4/`) is untouched, and nothing here replaces it.

**Download:** `download/PurpleMonsterV5_R4_ColourTests.zip` (three test files, the kit, the guide). **Guide:** `docs/COLOUR_TESTS.md`.

## The cause

The hide colour is much too dark, and my earlier pictures hid that by being far too bright. The import did nothing wrong.

| Question | Finding |
|---|---|
| 1. Are the right maps and material settings in the Roblox file? | Yes. All 28 maps are inside the file, byte for byte the ones in the texture folder, connected in the same way as Green Stalker's. |
| 2. Are the imported colours darker than the sculpt? | No. 99 % of the points match the approved sculpt to within 1 % of the scale. The sculpt itself is that dark: its hide reflects **0.3 %** of the light. Green Stalker's hide reflects 2 to 3 %, ASTRA's about 3 %, coal about 4 %. |
| 3. Do Color3, Material or SurfaceAppearance change it? | By Roblox's documentation, the part's Color and Material do not show through these maps. `SurfaceAppearance.Color` would tint them if it is not white. R4's metalness maps make it worse when `Lighting.EnvironmentSpecularScale` is above 0: in the test light about two thirds of what is seen is then reflection and only one third the hide's own purple. The real values in the game can only be read there: `report()` does that. |
| 4. What does the night lighting do? | Moonlight and night ambient are usually bluish. On a hide this dark that pushes violet to navy. Contrast in the picture (Roblox's default look has more of it) presses the rest to black. The other two monsters stand in the same light and stay readable, so the lighting is not the fault. |
| 5. Were the comparison pictures too bright? | **Yes, this was my mistake.** A photographer's grey card in my night pictures would have come out almost white: 4.8 times too much light. Earlier in the project I had made the hide four times darker and the torch of my pictures stronger to make up for it, so the pictures kept looking purple while the real colour was nearly black. |

`renders/1_why.png` shows this in four pictures.

## The tests

Only the 7 colour maps and 7 metalness maps differ. Everything else is R4's own data.

| | What it is | Hide on screen, torch | weak torch | moonlight |
|---|---|---|---|---|
| look in my approved pictures | R4, 4.8 times too much light | (60, 49, 74) | | |
| **A** | R4 as imported | (24, 19, 32) | (11, 8, 18) | (5, 4, 11) |
| **B** | metalness off, colours unchanged | (36, 30, 44) | (19, 16, 27) | (9, 8, 18) |
| **C** | hide lifted half as much as D | (46, 37, 57) | (25, 21, 37) | (13, 12, 26) |
| **D** | hide lifted until it shows the approved colour in normal light | (59, 48, 74) | (34, 28, 49) | (20, 18, 37) |
| **E** | D with a little more red, against blue moonlight | (63, 48, 73) | (37, 29, 48) | (22, 18, 36) |

Values are the average of the whole hide on a 0 to 255 scale, in the test scene, without any brightening.

- **B** shows that the metalness is not the main cause: without it the hide gets greyer and flatter, not purple.
- **D** was not chosen by eye. It was fitted to the approved look: same lightness, same mutedness.
- Teeth, eye sockets and the inside of the mouth were lifted less than the hide. The sockets stay black. There is no glow map.
- The steps of brightness in the hide that carry the surface detail: 13 in A, 21 in C, 31 in D and E (torch).

Not in the download: B, because it does not solve the problem. Its maps are in `maps/B`.

## Checks

- `src/c_check.py`: 24 passed, 0 failed. Points, faces, normals and texture coordinates of all seven meshes are identical to R4 to the last bit; tangents, which every export recalculates, are equal up to rounding; the 7 normal and 7 roughness maps are identical.
- `studio/tests/run_tests.luau`: 28 passed, 0 failed (run with Lune, outside Studio).
- Not checked: nothing here has run in Roblox Studio, and the game's own lighting is unknown to me. The pictures come from a stand-in scene calibrated with a grey card.

Noticed on the way: a skin fold of about 0.04 studs on the right forearm can show as a tiny dark mark in close-ups. It is part of R4's approved shape and was left alone.

## Rebuilding

`c_bake.py` (own colours of the sculpt) → `c_maps.py` (maps of the tests) → `c_export.py C`, `D`, `E` → `c_check.py` → `c_pictures.sh`, `c_fit.py`, `c_sheets.py` → `c_studio.py`, `c_zip.py`. The FBX files are kept only inside the ZIP.
