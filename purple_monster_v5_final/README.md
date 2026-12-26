# Purple Monster V5: Roblox version

The approved original Purple Monster, with the fuller upper arms, prepared for Roblox Studio.

| Stage | State |
|---|---|
| 1. Find and verify the approved model, store a backup | done |
| 2. Game model for Roblox | done |
| 3. Export file and import guide | done here; **the import in Studio is the next step** |
| 4. Skeleton, skin weights, pose tests, rigged file | after the import is confirmed |

**Download:** [`download/PurpleMonsterV5_Roblox_ImportTest.zip`](https://github.com/Isaah591/OUT-THERE-MONSTER/raw/claude/stoic-cori-ek3skf/purple_monster_v5_final/download/PurpleMonsterV5_Roblox_ImportTest.zip). Start with `docs/ROBLOX_IMPORT.md` inside it.

![Game model against the approved sculpt](renders/game_1_body.png)

## 1. Which model this is

Source: the sculpt `x_arms` from `purple_monster_v5/` (commit `c14ed2f`), md5 `7e09be3c340371f9d85807885c8af07c`. The scripts here refuse any other sculpt.

- **Fuller upper arms are in it.** Against the version before, the upper arms' cross-section is 34 % larger on its right and 26 % larger on its left.
- **Nothing else moved.** Head, torso, waist, hips, legs, feet, pincers, elbows, forearms and shoulder caps are point for point the same as in the refined original.
- **It is not the Stoop** or any other variant. All six were compared and differ. The Stoop is 3.07 m tall; this creature is 2.41 m.

The untouched original is stored without loss in `backup/`. To restore it, from `src/`:

```bash
python pmf_backup.py restore approved_sculpt.npz
```

The result is identical to the original, byte for byte.

## 2. What was changed for Roblox

The sculpt has 2,411,988 triangles in one piece. Roblox allows fewer than 20,000 per MeshPart.

| MeshPart | Triangles |
|---|---:|
| Head | 18,728 |
| Jaw | 9,842 |
| Torso | 19,982 |
| LeftArm | 17,742 |
| RightArm | 17,648 |
| LeftLeg | 17,036 |
| RightLeg | 17,034 |
| **Together** | **118,012** (Green Stalker: 110,136) |

- **Shape:** half of all points lie within 0.15 mm of the sculpt on the face and jaw, and within 0.5 mm on the body; 99 % lie within 0.8 mm and 2 mm.
- **Closed parts:** the parts meet point for point. Each is closed with a hidden surface inside the body, as in the two earlier monsters. Where such a surface shows by a hair in a thin spot, it has the colour of the skin beside it.
- **Textures:** Color, Normal, Roughness and Metalness per part, 1024 px, baked from the sculpt.
- **Metalness:** this differs from the earlier monsters, whose maps are black. Roblox gives every non-metal the same grey highlight, and on a hide this dark it washed out the purple and the red tears. Partial metalness lowers that highlight, and the colour map is brighter to match. It needs `Lighting.EnvironmentSpecularScale` at 1; at 0 the hide keeps its hue but looks lighter.

## 3. Size and facing

1 stud = 0.28 m, as for ASTRA (10.30 studs) and the Green Stalker (8.41 studs). This creature is **8.61 studs** tall, 5.60 wide and 4.44 deep. All three files have the same axes and units and face Roblox's front.

The exported file was read back and passed every check (`analysis/check_file.json`, `analysis/check_scale.json`). The hidden closing surfaces were also looked for from 40 directions (`analysis/caps_seen.json`): at most 13 mm² show in one view, too little to see. **Roblox Studio itself cannot run here**, so the import is still untested.

## Folders

| Folder | Contents |
|---|---|
| `backup/` | the approved sculpt, lossless |
| `model/` | the game model for Blender, in studs |
| `export/` | `PurpleMonsterV5_Static.fbx`, no skeleton yet |
| `textures/` | the 28 maps, also inside the FBX |
| `studio/` | the check for Studio, its source and its tests |
| `renders/` | comparisons with the approved sculpt |
| `analysis/` | results of the checks |
| `docs/` | the import guide |
| `src/` | the scripts |
| `download/` | everything needed in Studio, as one ZIP |
