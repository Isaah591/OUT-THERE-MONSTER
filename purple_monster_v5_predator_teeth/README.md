# Purple Monster V5: teeth of an old predator (proposal, not approved yet)

Four sets of teeth, each on its own **copy** of the same body. Nothing here has been applied: there is no new Roblox file, no new texture and no new download.

**Your backup.** `purple_monster_v5_r3/` (commit 351a0cf) is unchanged. Its Roblox file, textures and ZIP are still the current ones.

**The body in the pictures** is body A ("Healed over") from `purple_monster_v5_r4_study/`, exactly as it was shown there. Any of these teeth also fit body B ("Veined").

## The four sets

All of them are laid out like a living hunter's mouth: small front teeth, four big canines, then tearing teeth with several points at the corners. Every tooth has its own size, thickness, curve and lean, and left and right differ.

| | Idea | Teeth | Shortest to longest | Widest canine |
|---|---|---|---|---|
| **1: Old big cat** | four heavy, curved canines lead; small worn front teeth; three-pointed tearing teeth | 16 | 15 to 76 mm | 29 mm |
| **2: Bone crusher** | built like a hyena or an old bear: fewer, shorter and much thicker cones, the most cracks and tartar, one canine with its point broken off | 13 | 17 to 66 mm | 34 mm |
| **3: Starved wolf** | the gums have shrunk back and the long brown roots stand bare; the longest and slimmest canines; crowded, crooked front teeth | 16 | 25 to 83 mm | 23 mm |
| **4: Old survivor** | nothing matches any more: one great canine, its partner snapped to a stump, a gap in front, odd single teeth | 14 | 14 to 81 mm | 31 mm |

Lengths are measured along the tooth from the gum. The creature is 2.41 m tall.

## How they have aged

- **Points:** most canines still end in a real point. A few are ground blunt or broken, with the darker inside of the tooth showing.
- **Edges:** chips and nicks along the ridges, rough and uneven where the enamel has worn away and the darker inside shows.
- **Surface:** wandering cracks, fine crazing in patches, small decay pits, stained streaks.
- **Colour:** dirty ivory towards the point, yellow-brown in the middle, dark brown at the root and the gum. A few small teeth in each set are dead and greyer than the rest.

## What stayed the same

- Body, head, eye sockets, jaw and pincers: compared point for point, nothing has moved. Only the teeth and the gum directly round them were exchanged.
- The outline of the head without its teeth is the same from the front and from the side.
- The one side effect: thick canines need gum round their roots, so the gum is shaped a little differently there than round the current teeth: 95 % of the new gum lies within 3 to 4.5 mm of the present one, and the furthest spot is 11 to 14 mm away.
- No open edges. Every tooth is rooted at least 5 mm deep in the gum, and no piece is loose. The new gum has no hole.
- Surfaces seen from behind (the cause of the first holes in Studio): in the mouth 2 to 3 mm² a view, as with the current teeth (2).

## Pictures (`renders/`)

- `1_close_front_night`, `2_close_sides_night`: the four sets close up, from the front and from both sides
- `3_full_face_night`: the whole face, and head and shoulders, beside the current teeth
- `4_close_day`: the same close-ups in daylight, to judge shape, wear and colour
- `5_with_current_night`: close-ups beside the current teeth
- `6_distance_night`: the whole creature by torch

They show the detailed sculpts with the colours and shine of the Roblox version, not a Roblox file. The light and the torch are those of the earlier studies. Every picture on a sheet has the same light, and each view the same camera.

## After approval

The chosen teeth and the body become the next game model (R4) in a folder of its own, with a new file name, new textures and all of R3's import checks repeated. Then the rig.

## Files

- `build.sh WORKFOLDER` builds everything again; what the work folder must hold is written at its top.
- `src/fangs.py`: how a canine, a front tooth and a tearing tooth are shaped, aged and coloured. `src/tables.py`: the four mouths, one line per tooth, so single teeth can be changed or swapped between sets.
- `sheets.py`: the comparison sheets.
- The scripts use the tools of `purple_monster_v5_study/`, `purple_monster_v5_teeth_grotesque/`, `purple_monster_v5_teeth/`, `purple_monster_v5_face/` and `purple_monster_v5_r4_study/` and only read them.
