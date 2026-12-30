# Purple Monster V5: closed hide and monstrous teeth (proposal, not approved yet)

Two hides and three sets of teeth, each on its own **copy** of R3. Nothing here has been applied: there is no new Roblox file, no new texture and no new download.

**Your backup.** `purple_monster_v5_r3/` (commit 351a0cf) is unchanged. Its Roblox file, textures and ZIP are still the current ones.

## The body

In R3 a fifth of the hide (20.4 %) lay open; below the knees it was a third (34 %). Both proposals keep R3's smoother form and its leathery creases, and close almost everything.

| | Open tissue | Openings over 20 cm² | Surface |
|---|---|---|---|
| R3 | 20.4 % | 45 | leather, torn open all over |
| **A: Healed over** | 1.6 % | 5: under the ribs on its right, the small of the back, left forearm, back of the left thigh, right shin | R3's leather. Where it was torn, thin puckered skin has grown over; old scars and claw marks remain, closed |
| **B: Veined** | 1.1 % | 3: under the ribs, the small of the back, right shin | shallower creases, with swollen, branching veins and a few swellings pressing up from below |

- The shoulders, the hips and the front of the thighs have no openings any more.
- The openings that stay run with the pull of the hide. The tissue in them is darker and less brown than in R3.
- Besides these, a few small dark spots (together about 50 cm²) remain at both wrists, where the hide meets the approved pincers. The pincers were left alone.

## The teeth

No tooth uses the outline of another: every one is cut from its own hand-drawn shape, then bent, leaned, chipped, cracked and stained. The hard pale shell of each tooth has flaked off in plates; the darker bone inside shows at the root, along the breaks and in patches.

| | Idea | Teeth | Shortest to longest |
|---|---|---|---|
| R3: Borrowed | teeth like a person's, too many of them | 24 | 10 to 48 mm |
| **1: Stretched** | R3's flat teeth pulled out to lengths no mouth should hold: crooked, slipped over each other, broken at the ends | 19 | 12 to 83 mm |
| **2: Forked** | teeth that kept growing: thick bodies that divide, hammer heads, one lying across the others | 16 | 14 to 65 mm |
| **3: Splintered** | as if something had burst in the mouth: broad broken plates with splinters driven in between | 13 | 20 to 78 mm |

Lengths are measured along the tooth from the gum, with the part the lip hides. The creature is 2.41 m tall.

Any teeth can go with either body, and single teeth can be swapped between sets.

## What stayed the same

- Skull, eye sockets, jaw, face and pincers: compared with the approved sculpt point for point, not one of the points kept has moved. Only the teeth and the gum directly round them were exchanged.
- Outline of the whole creature against R3: 0.6 to 1.1 % different with body A, 1.2 to 2.0 % with body B (the veins stand out a few millimetres).
- No open edges. Every tooth is rooted at least 4.8 mm deep in the gum, and no piece is loose. The new gum has no hole.
- Surfaces seen from behind (the cause of the first holes in Studio): in the mouth 3 mm² a view (R3: 2); on the whole body 64 mm² (A) and 117 mm² (B) against R3's 130 mm².

## Pictures (`renders/`)

- `1_body_day`, `2_body_sides`, `3_body_close`, `4_body_night`: R3 beside body A and body B
- `5_teeth_night`, `6_teeth_day`, `7_face_night`: R3 beside the three sets
- `8_together_night`: the whole creature by torch, R3 beside body A with each set

They show the detailed sculpts with the colours and shine of the Roblox version, not a Roblox file. Every picture on a sheet has the same light, and each column of a row the same camera.

## After approval

The chosen hide and teeth become the next game model (R4) in a folder of its own, with a new file name, new textures and all of R3's import checks repeated. Then the rig.

## Files

- `build.sh WORKFOLDER` builds everything again; what the work folder must hold is written at its top.
- `hide/src/closed.py`: the two hides. `mouth/src/shapes.py`: how a tooth is cut and coloured. `mouth/src/sets4.py`: the tables, one line per tooth.
- `check_parts.py`: compares head and pincers with the approved sculpt and measures how much hide lies open.
- The scripts use the tools of `purple_monster_v5_study/` and `purple_monster_v5_teeth_grotesque/` and only read them.
