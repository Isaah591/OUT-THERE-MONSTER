# Purple Monster V5: the outer row grown long (preview, not approved yet)

The same single outer row, with much longer teeth. **No tooth and no row has been added.** Two lengths are shown beside the present version, each on its own **copy** of the same creature. Nothing has been applied: there is no new Roblox file, no new texture and no new download.

**Your backups, all unchanged.** The present outer row is `purple_monster_v5_predator_teeth/` (commit 343cc04, set 3 "Starved wolf"). The current Roblox model is `purple_monster_v5_r3/` (commit 351a0cf). The body is body A, "Healed over", from `purple_monster_v5_r4_study/`.

## The two lengths

| | Now | **A: Long** | **B: Overgrown** |
|---|---|---|---|
| Upper canines | 83 and 77 mm | 117 and 110 mm | 141 and 133 mm |
| Lower canines | 71 and 70 mm | 110 and 105 mm | 133 and 125 mm |
| Longest of the smaller teeth | 43 mm | 85 mm | 114 mm |
| Shortest tooth | 25 mm | 33 mm | 44 mm |
| All 16 teeth | | 1.3 to 2.7 times as long | 1.6 to 3.7 times as long |
| Longest upper and longest lower tooth pass each other by | 7 mm | 79 mm | 120 mm |

Lengths are measured along the tooth, from the gum to the point. The upper row stands in front of the lower one, so the teeth cross without touching: the nearest upper and lower teeth stay 29 mm (A) and 22 mm (B) apart.

What makes them look old and not neat: every tooth leans, bends and hooks its own way, and short ones stand beside long ones. The points are ground off, a lower canine is snapped (in B an upper tooth too), and the edges have chips and larger old breaks. There are long cracks, bare brown roots, tartar and stains. Each tooth became a little thicker as well, so that none turned into a needle.

## How covered the mouth looks

Share of the open mouth in the close-ups by torchlight:

| | Now | A | B |
|---|---|---|---|
| **Teeth, from the front** | 31 % | 48 % | 62 % |
| Flesh lit by the torch, from the front | 47 % | 32 % | 24 % |
| Black, from the front | 22 % | 19 % | 14 % |
| **Teeth, from its left / its right** | 34 / 32 % | 50 / 49 % | 60 / 58 % |

## What stayed the same

- Body, head, eye sockets, jaw, lips and pincers: compared point for point, nothing has moved and no colour has changed.
- Every tooth grows from exactly the same spot (0.0 mm off).
- The outline of the head without its teeth is the same from the front and from the side.
- The one side effect: the gum closes round the slightly thicker roots. 95 % of it lies within 1.3 mm of the present gum, the furthest spot 3 mm.
- No open edges, no loose piece, every tooth rooted more than 5 mm deep, no hole in the new gum. No point runs into the lips, the cheeks or the jaw.
- Surfaces seen from behind (the cause of the first holes in Studio): in the mouth 3 mm² a view, the same as now.

## Pictures (`renders/`)

- `1_full_face_night`: the whole face by torchlight
- `2_close_front_night`, `3_close_sides_night`: the mouth close up, from the front and from both sides
- `4_shoulders_night`: head and shoulders
- `5_distance_night`: the whole creature by torch
- `6_close_day`: the teeth in daylight, to judge shape and wear

They show the detailed sculpts with the colours and shine of the Roblox version, not a Roblox file. Every picture on a sheet has the same light, and each view the same camera. Under strong magnification a fine beaded line can be seen along the point of a long canine. It comes from the grid the teeth are sculpted on and will be smoothed when the game model is made.

## Worth knowing before choosing

The longer the teeth, the less the mouth can close later. In the present pose the mouth is wide open. When the jaw gets its bone, the long teeth will pass in front of and behind each other like a trap, but the points of B reach the opposite gum sooner than those of A. This has not been tested yet; it belongs to the rig.

## After approval

The chosen teeth and the body become the next game model (R4) in a folder of its own, with a new file name, new textures and all of R3's import checks repeated. Then the rig.

## Files

- `build.sh WORKFOLDER` builds everything again; what the work folder must hold is written at its top.
- `src/long.py`: the two lengths, one line per tooth.
- `sheets.py`: the comparison sheets.
- The scripts use the tools of `purple_monster_v5_predator_teeth/`, `purple_monster_v5_study/`, `purple_monster_v5_teeth_grotesque/`, `purple_monster_v5_teeth/`, `purple_monster_v5_face/`, `purple_monster_v5_r4_study/` and `purple_monster_v5_layered_teeth/` (`src/cover.py`) and only read them.
