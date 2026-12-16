# Green Stalker V13: the eyes, reassessed (proposal for approval)

This is an investigation, not a model. Nothing has been modelled for V13 yet, and V10 is untouched: its .blend's checksum is the same before and after.

The review asked for a step back. Compare the original concept directly against V10, find what makes the concept's stare sinister, and propose a direction to approve before anything is built. The concept remains the visual authority.

![The concept against V10](GreenStalkerV13_eye_review.png)

The sheet above (`GreenStalkerV13_eye_review.png`) has three sections:
1. The concept's head detail and V10 from the same angle, lined up by the pupils: as they are, and with the shadows lifted.
2. Both at the size a player sees the head in the game.
3. Diagnostic renders of V10's own geometry, with only its socket lining changed, in memory.

## The actual visual problem

**V10's eyes are holes cut in a mask, with lights behind them. The concept's are hollows in a skull, with something deep inside.**

The outlines and the overall size of the cavities are right. The difference is what is inside the outline.

V10 coats each socket in near-perfect black from the rim inward. The lit bone of the rim meets that black within a few millimetres, so the whole interior renders as one flat black shape with no visible depth. The pupils float in it at no particular point, like two LEDs on black card. That is the "two small glowing dots placed inside eye sockets" effect.

In the concept, the eroded bone carries on past the rim into each socket and sinks into shadow over 1 to 2 cm. That leaves a smaller pitch-black core round the eye. The eye reads that fall-off as depth, and the red eye sits at the bottom of it. That is why the concept's creature seems to be watching from inside its skull.

This is also why V12 could not work: it moved the pupils within an interior whose depth cannot be seen.

## The differences responsible for the expression

In order of how much they matter:

1. **The inside of the sockets.**
   - In the concept, the bone continues past the rim and fades into the dark over 1 to 2 cm. In V10, lit bone meets flat black at the rim.
   - This is the main cause. It makes V10's sockets read as flat cut-outs, and the concept's as deep hollows.
2. **The size of the pitch-black core.**
   - In the concept, the pitch black is a smaller core inside each socket, with dim walls round it. In V10, the black fills the whole opening.
   - V10 has 1.2 to 1.8 times the concept's pitch-black area, and a third to three-fifths of its dim walls.
3. **The walls themselves.**
   - V10's socket walls are smooth, box-like tunnels: a roof, a floor rising toward the back, and a back wall. The black lining hides them, so they were never meant to be seen.
   - Once the inside shows, they need the same broken, eroded surface as the rest of the skull.
4. **The pupils' colour.** V10's render as a pure, fully saturated red; the concept's are a duller, deeper red. Their size and place are not the problem.
5. **The line over each eye.**
   - Where the lit edge of the plate over each opening meets the flat black, it draws a crisp line along the top of the eye. It is the closest thing V10 has to a brow.
   - It comes from difference 1, not from the plates.

Two more differences shape the face but lie outside the eye region, in the mouth (see "Outside the eye region" at the end).

## What was measured

Everything below was measured round each eye, with V10's renders blurred to the concept's own resolution, so the concept's softness is not mistaken for anything else. Brightness is measured against the bone round the eyes, on the green and blue channels only, so the red pupils' glow does not count.

**The darkness inside the cavities**

| V10's area against the concept's (the creature's right eye, then its left) | From the front | 14° round |
|---|---|---|
| Pitch black (under 2 % of the bone's brightness) | 1.2 and 1.3 times | 1.4 and 1.8 times |
| Dimly lit walls (2 to 10 % of the bone's brightness) | 0.34 and 0.60 times | 0.36 and 0.40 times |
| The whole dark area (both together) | 0.8 and 1.0 times | 1.0 and 1.1 times |

**How quickly the bone fades to black**
- This is measured going in toward the eye, from 10 % to 2 % of the bone's brightness, and averaged over four directions round each eye.
- The concept: about 1 cm, and up to 2 cm below the eye. Its left eye from the front is left out, because its blacks never go below 2 %.
- V10: about 0.4 cm. It is under 0.3 cm for both eyes from the front and for the left eye 14° round.

**What is inside V10's sockets** (sheet, section 3)
- V10's sockets are deep: the pupils are 8.3 cm behind the face's front.
- Their lining is `GS7_socket`, which reflects 0.1 % of the light.
- With the same lining in plain grey, under the same lights and cameras, the floors and walls show clearly. The light does reach them; the black lining hides them.
- A first test, with no change to the geometry: the lining became a dark bone colour, fading to black toward the eye between 8 cm and 3 cm from it.
  - Pitch black went from 1.2–1.8 times the concept's area to 0.5–1.2 times.
  - Dim walls went from 0.34–0.60 times the concept's to 0.8–1.2 times.
  - This was an untuned stand-in, but it shows that the direction moves V10 toward the concept's measurements.
- **The skull's own bone material can make this fade.**
  - It darkens toward black by a 'shade' value at each point. That is how V10 fades each opening's rim into the dark.
  - Inside the sockets, V10 sets that value to full black at 89 % of the points (0.4 % on the rest of the bone).
  - So simply giving the walls the bone material turns them black again, as an early test of mine did.

**At gameplay distance** (sheet, section 2)
- The concept's front view draws the head at the size it would appear about 4 m away (1080p, a 70° field of view).
- At 3 to 4 m, a pupil (3.4 mm across) covers 0.7 to 0.9 of a pixel. At that size, the stare has to come from the sockets.
- The concept's sockets read as large, soft-edged hollows. V10's read as two hard-edged black shapes, each with a red pixel in it.

## Your six questions

1. **Are the eye cavities the correct shape and proportions?**
   - Yes, at the face. V10's outlines follow the concept's openings, and the whole dark area round each eye is 0.8 to 1.1 times the concept's.
   - What is wrong is inside the outline: one flat pitch-black shape, with almost none of the dim, receding walls that fill the concept's sockets.

2. **Is the surrounding skull geometry framing the cavities incorrectly?**
   - **Inside the rim: yes.** The socket walls are smooth tunnels, coated in black from the rim in, so they were never meant to be seen. In the concept, the bone continues into the socket, eroded, and fades into the dark.
   - **Below: partly, but outside the eye region.**
     - A smooth band about 4 to 5 cm tall, the top of the upper jaw, separates the sockets from the teeth. In the concept, the fangs hang almost straight from the bone under the sockets.
     - The band reads as cheeks or a muzzle. It belongs to the mouth, so it is not in this proposal (see the end).
   - **Above and between: no.** There is no brow ridge or ledge, and the plates and the bridge frame the openings as the concept's do. The one issue above the eyes is a line, not a shape (question 4).

3. **Are the pupils too small, too deeply hidden, or positioned incorrectly?**
   - **Not too small.**
     - The concept's head detail draws each red eye about 3 pixels across, at about 1.7 mm per pixel. That is about 5 mm, close to the smallest the image can show.
     - V10's are 3.4 mm across, so as far as the concept can tell, they are the same size.
   - **Not wrongly placed.** On the face, V10's pupils sit on the concept's front-view spots.
   - **Not too deep.** They are already 8.3 cm behind the face's front, deep inside the socket.
   - **What does make them read as dots:**
     - they float in flat black, with nothing round them leading the eye in;
     - they render as a pure, fully saturated red (RGB about 255, 15, 6). The concept's are a duller, deeper red: its head detail peaks at about RGB 116–137, 40–44.

4. **Is the forehead creating an unintended human-like eyebrow appearance?**
   - Not an eyebrow. V10 has no ridge, ledge or slant over the eyes; they were taken out in V6 and have stayed out.
   - The one brow-like cue is the sharp, lit edge of the plate over each opening meeting flat black directly. That draws a crisp line along the top of each eye.
   - Once dark bone shows inside the socket, falling away under that edge, the line becomes a shadow rather than a drawn edge, as in the concept. The plates themselves do not need to change.

5. **Is the darkness and depth of the sockets sufficient?**
   - The darkness is more than enough. The depth is there in the geometry but cannot be seen, because everything inside the rim is the same black.

6. **Does the gaze look focused and deliberate from a normal gameplay viewing distance?**
   - No. At 3 to 4 m the pupils are under a pixel, so the stare has to come from the sockets.
   - At that size, V10's sockets read as flat cut-outs. The concept's read as deep hollows, and its stare holds even though its red eyes barely show there.

## Proposed solution for V13

Built from V10, with V10 untouched, and only inside the eye sockets:

1. **Show the inside of each socket.**
   - The skull's own bone continues past the rim and darkens toward the eye.
   - Dim, barely lit walls fill the outer 1 to 2 cm. A pitch-black core surrounds the eye, so each pupil sits in the darkest part.
   - **How:**
     - The socket walls take the skull's own bone material in place of V10's black lining.
     - The bone's existing 'shade' value grades from part-dark just inside the rim to full black round the eye, instead of full black everywhere.
     - The faces deepest in, round and behind each eye, keep V10's black lining.
   - The fade is tuned to the concept's numbers above, from the front and 14° round. Section 3c of the sheet is a rough stand-in for the look.
   - The darkness stays dominant: the walls stay very dark (2 to 10 % of the face's brightness), not lit bone.

2. **Erode the inner walls.**
   - The walls are smooth tunnels now. They get the same broken, layered erosion as the rest of the skull, stepping down into the dark, so the newly visible walls read as eroded bone.
   - The rims and outlines stay exactly V10's: the erosion starts inside them.
   - The floors catch the most light (section 3b shows it). Their edges stay broken and dim, so they never read as lower lids.

3. **The pupils: no change to size or place.**
   - They sit within their sockets' black cores, and the dim walls round them lead the eye in.
   - Optional: in the previews I would also show them in a duller, deeper red, closer to the concept's, so you can choose by eye. That would be the only change to a material. It is your call.

**For the game:** the fade is in the surface's own colour (the 'shade' values), not left to the lighting, so it can be baked into the game model's colours at export. The game's lighting alone would not produce Blender's soft fall-off.

**How V13 would be checked:**
- with the measurements used here (pitch-black core, dim walls and fade, from the front and 14° round), against the concept, aiming at 0.8 to 1.2 times the concept's areas and a fade of 1 to 2 cm;
- with the game-size comparison;
- with V10's existing checks: every carried-over object identical, and the jaw clearances.

## How this preserves the concept

- **The cavities are V10's at the face:**
  - the same outlines, size and broken, eroded rims;
  - the same plates over their tops;
  - the same overall dark area, already 0.8 to 1.1 times the concept's.

  Nothing is narrowed, lowered, covered or reshaped there.
- **Nothing is added to the face:** no eyebrows, no lids, no ridge, no plating brought over the eyes, no angled lines, nothing human. The change is behind the rim, inside the skull.
- **The tiny red pupils keep their size and their place,** which is the concept's front-view spots. The surrounding darkness stays dominant.
- **It moves V10 toward the concept, not away from it.** The targets are the concept's own measurements: bone sinking into darkness over 1 to 2 cm, round a black core with the red eye in it.
- **Everything else is V10's:**
  - the mouth, teeth and jaw;
  - the body and its proportions;
  - every material. The socket walls switch from one of V10's materials to another (the black lining to the skull's bone) and use the bone's existing 'shade' value, so no material is added or edited. The only possible exception is the pupils' duller red, if you choose it.
  - the rig and its jaw actions.

## Outside the eye region (not proposed)

Two other differences shape the expression. They belong to the mouth, which you asked me not to change, so they are noted here for your decision only:
- **The band under the eyes.** A smooth band of bone about 4 to 5 cm tall separates the sockets from the upper teeth. In the concept, the fangs hang almost straight from the bone under the sockets, which helps the face read as a skull rather than a muzzle.
- **The mouth at rest.** With the jaw at rest, the teeth form a wide, closed grin. The concept only ever shows the mouth gaping, so judging the stare at rest makes V10 look friendlier than the concept.

## How the review was done

- **The concept:** the head detail and front views from `green_stalker_v3/reference/green_stalker_v3_concept_sheet.webp`.
- **V10:** its own eye close-ups, `green_stalker_v10/renders/eyes/V10_front.png` and `V10_off_front.png` (1000 px, 64 samples, V4's studio lighting).
- **Matching:**
  - The concept's front view was laid on V10's front camera by the head's width at eye level, its middle and the top of its crown, as V10's own concept check does.
  - The head detail was laid on V10's 14° view by its two pupils.
  - V10's renders were blurred to each view's resolution before measuring: 15 render pixels to one of the concept's from the front, and 5 for the head detail.
- **Brightness:** measured against the bone round the eyes (its 75th percentile), on the green and blue channels only, within 6.8 cm of each pupil.
- **Diagnostic renders:**
  - They used a scratch copy of V10's file, with the socket lining swapped in memory only and never saved.
  - They used V10's cameras and lights, at 600 px and 48 samples; the plain-grey control was at 400 px and 24 samples.
  - The 'shade' values were read from the same copy.
