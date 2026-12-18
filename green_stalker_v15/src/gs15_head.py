"""Green Stalker V10 - the head: V9's, with the eye openings and the gaze reworked.

V10 is a pass on the eyes, with the concept sheet's front and head detail the authority.  V9's openings
(V7's trace of the concept-front, smoothed to its first harmonics) read as two clean, rounded holes,
side by side - wide-eyed and friendly.  The concept's are irregular breaks in an ancient skull, eroded
rather than sculpted, black almost to their broken edges, the plating of the forehead lying over their
tops, the tiny red pupils far inside them.  V10 changes their geometry to that, and keeps the face
without expression - no brow, no frown, no lid, nothing raised over either eye:

* the openings (OPEN_POLY): angular, uneven polygons drawn over the concept's head detail (laid on its
  front by the pupils) - straight, broken edges meeting at corners, bites and points of bone along their
  lower edges, each its own: the creature's right one the larger, peaked in the middle of its top where
  a crack runs up into the bone, its inner side straight down the bridge, its lower outer side running
  on down and out; the left one a narrower wedge, its top highest at its inner corner and stepping down
  outward.  Their edges are jagged at two small scales (OPEN_JAG), and the polygons, not a smooth trace,
  are the cut;
* the turn (TURN): the head detail shows the head about 14 degrees round to its right, so what was drawn
  over it is turned back to the front - each opening moved and scaled across (the right one 14 mm in
  toward the bridge, the left one 12 mm out), plates, points and cracks with it.  From the front the
  openings are then where the concept-front's are, the bone between them on the face's centre line; from
  14 degrees round each opening's dark has the head detail's size, place and extent;
* the plates (EYE_PLATES, plate_lift): broken plates of the forehead's bone lie over the top of each
  opening, lifted up to about 1 cm off the face, their broken lower edges the opening's top as seen, the
  cavity running on up behind them (OPEN_POLY 'cav', PLATE_T), their tops running back into the bone
  with no step (no brow).  Each side its own: the creature's right one in two pieces, over the middle
  and inner part of its top and over its outer part; the left one over its outer part and on down its
  outer side.  The top edges are broken off sharp, not rolled (ROUND, RECESS), and the small plates
  over and between the openings keep more of their broken steps (EASE), the bone round the openings
  rougher and worn deeper (RIM_FILL);
* the cut (RIM_W): each socket's taper and its turn toward its eye begin at the rim, 1-4.5 cm behind
  the face's front (V7 to V9 began them at the front, which cut each opening 7-13 % smaller than its
  outline and 2-5 mm off its centre), so the opening as cut is its outline;
* the darkness (SHADE edge, soot): black from the cut's own edge - its points, bites and cracks
  included - fading out within 1-4 mm of it, so the broken edges read, not a soft round blur; the stain
  round each opening narrower, and mostly gone over its top, so the plates are lit up to their edges.
  Measured from 14 degrees round beside the head detail, the light round the openings (lit just above,
  dark below) is the head detail's (gs10_eye_check);
* the gaze (EYE): the pupils where the concept's are, seen from the front - 2 cm apart in height, as
  its openings are - so each sits in its dark as the concept's do, from the front as in its front view
  and from 14 degrees round as in its head detail, with dark all round it, from the player's eye height
  too.  They are V5's tiny, dim red points, unchanged in size, colour and strength; no glow round them
  (a faint halo was tried: it made them look larger).

The mouth, the teeth, the jaws, the forehead's silhouette, the rest of the skull, the body, the hinge
and the jaw actions are V9's: gs10_build carries every other object over from V9's file unchanged and
rebuilds only the skull and the eyes.  V9's notes follow.

Green Stalker V9 - the head: V8's, with the mouth's proportions, the teeth and the lower jaw reworked.

V9 is a second pass on the mouth, with the concept sheet the authority, V7's mouth the preferred
proportions and construction, and V8's organic detail kept where it helped.  V8 went too far: its
mouth was stretched tall (a narrow V lower jaw hanging 12 degrees open under very long teeth), its
teeth crowded, its sides long red strips, and its lower jaw read as a tray hung under them.  V9:

* the proportions: the upper arch nearly V7's width, the lower jaw a U again (V7's construction, a
  little narrower, well inside the upper) - from the front the mouth is about as wide as the
  concept's - and the jaw at rest only slightly parted (REST_OPEN), so the mouth rests rather than
  gapes, and opening it shows its depth;
* the teeth (tooth_specs): fewer and placed deliberately - each side of each jaw its own, never a
  mirror image, but spaced so each tooth's silhouette reads (no crowding, no overlaps): the upper the
  long, downward teeth of the concept, a mixture of lengths and thicknesses, slight differences of
  angle and spacing, a fang or two; the lower fewer, stout, irregular, rising from the jaw's rim,
  shorter at the front and longest at the corners, as the concept's are.  V8's tooth shapes and
  ageing (tooth_mesh, aged) are kept;
* the organic tissue: V8's dark burgundy kept but less of it shows - the cheek walls' ropes fewer,
  thinner and darker (gs10_materials.GS9_sinew), the walls plated in the skull's crust over most of
  their length and swelling at the back into a muscle mass (CHEEK_MASS) that runs from the upper jaw
  down onto the lower jaw's angle, so the jaw reads as held to the skull; the gums thinner, their
  edges broken by the bone;
* the lower jaw (mandible_shape, mandible_field, MAND): substantial but in proportion - V7's
  construction: its U and depth, its solid chin (a little rounder, no keel), its plating (V8's deep
  slabs and the pit under its chin ate the chin away), a broad ramus rising to the hinge (unchanged),
  and the lower teeth following its rim;
* the upper jaw's edge (upper_lip, maxilla): V8's torn plating and broken bone, with shorter shards,
  so the teeth's lengths read.

The eyes, the forehead, the skull above the mouth, the body, the hinge, the bones and the jaw actions
are V7's (and V8's), unchanged.  V8's notes follow.

Green Stalker V8 - the head: V7's, with the mouth and the lower jaw rebuilt.

V8 is a pass on the mouth, to the concept sheet's front and head detail (the visual authority).  V7's
mouth read as friendly: a wide, horizontal opening, two neat rows of like cones set in clean, fleshy
bands of gum over and under them - a set of dentures.  The concept's is a deep, tall opening in the
skull, black inside, its teeth long, pale and each its own, coming out of dark bone.  V8 rebuilds it
so, and keeps the face calm: at rest the jaw hangs a little open, without expression - no grin, no
snarl, no scream; the horror is in the anatomy.

* the opening: tall, not wide - the lower arch (LOA, a TArch) a V narrowing to the front, well inside
  the upper one, the mouth's lower corners drawn in (cheek_quad), and the jaw hanging REST_OPEN
  degrees open at rest.  It is modelled so: the rig's hinge, bones and actions are V7's, so the rig's
  neutral is this rest and it opens 18 and 40 degrees further from it, and from the front the mouth
  is a dark gap between two jaws held apart, not a row of teeth across the face (V4's note below,
  that the mouth is modelled closed, no longer holds);
* the dark: the palate, the jaw's floor, the inside of its lip and the throat's curtain black
  (GS9_mouth; MOUTH_MAT on the skull), the walls' membrane near-black burgundy, and the bone round the
  upper teeth's roots shaded dark (MOUTH_SHADE), so the teeth come out of the dark, not from under a
  lit lip;
* the teeth (tooth_specs, tooth_mesh): no two alike and neither jaw a mirror image - laid down walking
  out from the middle, crowded at the front, some overlapping, pushed out of the line or into it, a
  few lost; their lengths scattered round each jaw's profile (a few fangs, a few snapped, many worn
  blunt), each its own thickness, taper, lean, splay, twist, curve and fluting, and aged one by one;
* the gums (gum_band): no fleshy roll - a thin, dark band along each jaw's edge, its margin torn and
  drawn back unevenly, sunk into a dark pocket round each tooth, strands hanging from the upper one;
  the lower one down in a dark slot behind the jaw's lip;
* the jaws' edges (maxilla, upper_lip, lower_lip): broken into points hanging between and over the
  upper teeth's roots and rising between the lower ones, so the teeth come out of the bone at
  different heights, not from under one level edge;
* the lower jaw (mandible_shape, MAND): a long, narrow, bony U - deepest at the chin, which narrows
  down to a keel (no squared human chin), plated in large, irregular, tilted slabs over smaller ones;
  each side a gonial angle hooked down and a ramus rising to V7's condyle at the hinge;
* the sides of the mouth (cheek_quad): the walls come further forward and follow the narrower lower
  jaw in at the bottom, but stand clear of the upper teeth all the way down (CHEEK_OUT; less tissue
  inside their line, WALL); their ropes a matte dark red (gs10_materials.GS9_sinew), their plating on
  the back half only (CHEEK_PLATES), so the sides read as dark tissue with red strands.

The eyes, the forehead, the head's silhouette above the mouth and the body are V7's: on the skull V8
changes only the upper jaw, below the eyes (gs8_mouth_check compares the rest with V7's), and
gs8_build carries the eyeballs, the pupils, the body and the rig over from V7's file unchanged.  V7's
notes follow.

Green Stalker V7 - the head: V6's, with the eye openings and the face round them rebuilt to the concept's front.

V7 is a pass on the face round the eyes, to the concept sheet's front panel ("concept - front").  V6's
sockets were deep and dark, but from the front they read as two neat round holes of a size, side by
side under a plated forehead.  The concept's are large cavities in eroded bone, black almost to their
edges, each its own irregular shape, the forehead running down into them through broken, pitted bone,
and the tiny red pupils far inside.  V7 rebuilds them to it:

* the openings (OPEN): traced from the concept's front view - the dark round each pupil - and set on
  the head at the same size and place relative to its width at the eyes and the top of its crown;
  each its own outline, neither round nor the other's mirror image: the creature's right one the
  larger, its top peaked toward the bridge, its lower outer side running on down and out; the left
  one smaller and higher, its outer top cut back on a slant.  A few small points and bites of bone
  break their edges (POINTS, CRACKS) without shaping them;
* the sockets: V6's narrowing tunnels, each running from its opening straight back to its eye
  (open_axis; EYE: the eyeballs a little in toward the bridge, as the concept's pupils are), the
  pupils V5's tiny, dim red points (PUPIL_R), small beside the black round them;
* the darkness (SHADE): the skull's 'shade' attribute, which gs10_materials' GS7_skull_crust mixes to
  the sockets' matte black (GS7_socket, blacker than V6's, so the openings stay black where light
  falls into them).  It grades from the bone round each opening into it smoothly (tagging whole
  triangles black, as V6 did, gives a sawtoothed edge), so the cavities are black from their outline
  in and the bone round them goes into shadow - its pits and cracks more than its surface; the
  forehead's holes, the pocks' floors and the stains under the eyes darken the same way;
* the bone round the openings (RIM_FILL): no deeper than 1-2 cm behind the face's front, and worn no
  more than 1.3 cm, so it is lit right up to the black (V6's wear sank it 3-7 cm in places, in troughs
  whose shadow ran each opening's dark on 1-1.5 cm past its outline); sinking into each opening
  (RECESS; less on the side toward the bridge, so the bridge stays lit), rounded over the top (ROUND)
  with nothing hanging over it;
* the forehead: no brow, no ledge - V6's easing of the plating's edges (EASE) carried on up over the
  forehead, so no plate's edge runs across it as a visor or a brow; the bone all round the openings
  and between them eaten into a honeycomb of pits (POCKS), smaller next to the rims and never
  breaking through into a socket (which added lobes to the openings); two holes through it (CAVITY_SPECS): a large round one on the left of the dome, turned to face
  forward (TEAR_FACE), and a tall one up and outside the left opening, a bar of bone (ORBIT_BAR)
  between them;
* the bridge: lit, from the forehead down to the muzzle, as the concept's is (no nasal hollow).

The eye region is no longer mirror-symmetric (V6's SYM is gone): the concept's openings are not.  The
head's silhouette and proportions, the jaw, hinge, teeth, gums, mouth and body are V6's (gs7_build
carries the other objects over from V6's file unchanged); V7's changes stay in the face round the eyes
and over them, fading out behind the face as V6's did (face_zone).  V6's notes follow.

Green Stalker V6 - the head: V5's, with the brow ridges taken out and the eye sockets set deeper.

V6 is an eye-socket and upper-face pass on V5.  V5's two layered slabs of bone over the sockets read
as eyebrows - with the plating's edges over them they gave the face an angry, expressive look.  V6
takes them out.  The face is meant to be hard to read: the eyes unsettle by their depth and darkness
and their fixed gaze, not by an expression.

* the upper face (upper_face, LEAN): one mass of bone across both sockets and between them - no shelf
  over each socket, no notch over the bridge - its front leaning back further and further going up,
  so it runs on into the forehead in one curve: no ridge, no ledge, no raised shape over either eye;
* the bridge between the sockets (BRIDGE): given a core, so it is worn about as deep as the bone over
  the eyes and that bone runs on down between them into the muzzle (worn as V5 wore it, the bridge
  sank into a hollow just under that bone, which made the bone read as one long brow over both eyes);
* the plating over the eyes (EASE): the plates there are worn to more even depths with lower tilts,
  so their edges are low steps rather than ledges across the face (one deep plate under a shallow
  one ran a step over both sockets that read as a brow); the forehead's plating is V5's;
* the sockets: set back into the face (RECESS: the bone round each opening sinks toward it, mostly at
  its sides), the rim rounded along its top so the face rolls on into the socket (ROUND), the roof
  running on in from it rather than hiding behind a thin lip (SOCK['under_top']); dark from the rim
  and matte black a little way in (SOCKET_MAT: gs6_materials.GS6_socket, no sheen), so V5's tiny
  red pupils are two points of light deep in black holes;
* symmetry (SYM): the eye region is mirror-symmetric - the creature's right the mirror image of its
  left - so the two sockets and the bone round them match, neither eye is hooded, and both sockets
  have the left's whole outer rim (V5's right socket had lost most of its own); a strip down the
  middle, the bridge, keeps its own wear, so no small mark there meets its mirror image as a pair.

The head's silhouette and proportions, the forehead above the eyes, the jaw, hinge, teeth, gums and
body are V5's (gs6_build carries the other objects over from V5's file unchanged).  V6's changes stay
round the eyes - they fade out above the brow, at the temples, below the sockets and, behind the face,
between 6 and 10 cm deep (face_zone, EASE, SYM) - so the rest of the skull is V5's (and V4's, where
V5 kept it).  V5's notes follow.

Green Stalker V5 - the head: V4's, with the eye sockets, the brow and the bone round them rebuilt.

V5 is an eyes-only pass on V4.  V4's eyes read as two large round holes with red lights in them -
goggles.  Here the sockets are cut as cavities worn into the eroded skull rather than holes punched
in it:

* the sockets: cut after the bone's erosion, into the worn surface, so their rims are the broken bone
  itself; an irregular, slightly asymmetric outline (no circle), broken points of bone leaning into
  the opening along the top and outer edges, cracks running out from the rim, an undercut just
  inside it, and a deep narrowing tunnel whose walls darken with depth until the inside is lost;
* the brow: two broken, layered slabs of bone over each socket, level - no angry slant, no frown -
  overhanging the opening and thinning out towards its outer end, plus rough relief round the
  sockets and an uneven fade of the muzzle's guard, so no straight ledge runs between the eyes;
* the eyes: a matte black eyeball far down the tunnel and a very small, dim red pupil on it
  (GS5_pupil, gs6_materials), visible from the front and the three-quarter view, not a lamp.

Everything else - the skull's proportions, the jaw, hinge, teeth, gums, mouth and body - is V4's
(gs6_build carries those objects over from V4's file unchanged).  On the skull itself V5's changes
stay round the eyes: they fade out between 6 and 10 cm behind the face (face_zone), and deeper in the
head V4's own socket tunnels are kept as V4 cut them, with V4's easing of the wear along them
(v4_tunnel_cut, v4_keep_deep) - V4's reached on along the sockets' lines through the head, to the
temples' holes and the back of the skull, and without them those would change.  V4's notes follow.

A dedicated head pass on the V3 model, built to the concept sheet's head-detail panel and the head in
its front, three-quarter and side views (outline measured on the sheet: about 0.40 m wide at the
sockets, 0.52 m from the face to the back of the skull, the crown at 2.35 m).  The anatomy is
rebuilt rather than exaggerated:

* the braincase: an egg-shaped dome, wide over the ears and narrower at the forehead, highest a
  little behind the middle and full at the back, where it comes down over the top of the neck (no
  brim, no rim: a skull, not a helmet); its outer plating eroded in layers and broken through in
  ragged holes - a big one in each temple, behind the socket, as the concept's side view shows;
* the brow: a heavy, uneven ridge over each socket, swelling out of the forehead and overhanging the
  opening, its outer end turning down into the socket's outer rim; a bony bridge between the sockets;
* the sockets: deep, narrowing tunnels with ragged rims, dark far inside, where a dark eyeball
  carries a tiny red pupil;
* the cheekbones: a mass under each socket's outer half, the zygomatic arch running back from it to
  its root above the jaw hinge, a hollowed temple above the arch;
* the upper jaw: the face draws in under the cheekbones to a forward-set muzzle; under it the jaw's
  bone, a U-shaped ridge along the dental arch, comes down into the upper gum and holds a wide,
  rounded U of teeth, a vaulted palate behind them; plating hangs over the teeth's roots in shards;
* gums: a thick fleshy band along each jaw over the bone's edge - the bone runs into it, so gum and
  teeth are held by the jaw, not hung under it - standing proud of the roots, wrapped round each
  tooth in a swollen sleeve, drawn back in places (separate pieces);
* the lower jaw: a heavy U-shaped mandible - deep, squarish chin, plated outer faces whose ragged top
  edge rises round the teeth's roots, its top running up into the lower gum, a gonial angle and a
  broad ramus each side rising to the condyle at the hinge; a dark floor and a tongue inside it;
* teeth: irregular and aged on both jaws - the upper front ones the longest, long canines at the
  corners, shorter along the sides; some leaning, some cracked or snapped, one lost; stained brown
  up from the gum and in streaks, some darker than others;
* the sides of the mouth: walls of stretched fibre and plating between the jaws, and a curtain of the
  same tissue across the throat; they are skinned from the head (top) to the jaw (bottom).

The mouth is modelled closed - the neutral, resting position: the jaws together, the upper teeth
hanging outside the lower ones and the lower teeth rising behind them, so the teeth interlock and
nothing gapes.  The jaw opens about the hinge (JAW_POSES: neutral, partly open, fully open).

Head frame: origin at the cranium's centre, +x = the creature's left, -y = front, +z = up; placed in
the body by gs3_body.head_to_world (as in V3: x widened by HEAD_SX, pitched POSE_PITCH degrees, moved
to HEAD_T), so the head sits on the unchanged neck.

    build(h, detail, only) -> {piece: (V, F, attributes)} in the head frame, neutral pose
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
V3SRC = os.path.join(os.path.dirname(os.path.dirname(HERE)), "green_stalker_v3", "src")
if V3SRC not in sys.path:
    sys.path.insert(0, V3SRC)
import numpy as np
from scipy.spatial import cKDTree
import gs3_sdf as S
import gs3_crust as C
import gs3_head as H3                       # V3 helpers: the dental arch, the tooth generator, spheres
import gs15_explorations as X               # V15: the explorations' parameters (V10's when not given)
EXPLORATION = os.environ.get("GS15_EXPLORATION", "V10")
XP = X.params(EXPLORATION)

POSE_PITCH = H3.POSE_PITCH                   # the head's pitch in the body's pose (V3's), degrees
DOWN_H = H3.DOWN_H

# ----------------------------------------------------------------------------- measurements
VAULT = dict(c=(0.0, 0.030, -0.014), r=(0.204, 0.218, 0.178), p=2.25, pitch=12.0)   # the braincase: an egg, tipped forward
FACE = dict(y0=-0.256, z0=0.0, tilt=23.0, curve=2.4)   # the face's front: leans back a little, curves back at the sides
TAN_FT = math.tan(math.radians(FACE["tilt"]))
# V5 rebuilt the sockets as irregular cavities worn into the skull (V4's were near-round openings with
# a smooth rolled rim, which read as goggles); V6 took the brow away over them.  V7: the openings are
# the concept-front's (OPEN) - traced from the concept sheet's front view (the dark of each opening
# round its pupil) and set on the head at the same size and place relative to the head's width at the
# eyes and the top of the crown: large, each its own irregular outline (neither round nor the other's
# mirror image), the creature's right one the larger, its top peaked, its lower outer side running on
# down and out; the left one a little smaller and higher, its outer top cut back on a slant, its inner
# side straight.  Going in, each socket is V6's: a tunnel narrowing toward the eye (depth, taper), the
# cavity opening wider behind the rim so its walls are out of sight (under; less so along the top,
# under_top, where the roof runs on in from the rim)
SOCK = dict(depth=0.125, taper=0.40, under=0.20, under_top=0.05)
# V10: the openings' rims stand 1-4.5 cm behind the face's front (face_y); each socket's taper and its turn
# toward the eye begin this far back, so at the rim the cut is its outline, at its centre.  (V7 to V9 began
# them at the face's front, so each opening was cut 7-13 % smaller than its outline and 2-5 mm off its
# centre, toward its eye.)
RIM_W = 0.040
# per side (+1 = the creature's left): the opening's centre at the face (x, z, m); its outline as traced -
# the distance from the centre to the edge every 10 degrees, from outward (0) through up (90), toward the
# bridge (180) and down (270), mm; the seed of its small-scale wear
OPEN = {
    -1: dict(c=(-0.0768, -0.0177), seed=3,
             R=(42, 37, 33, 31, 31, 31, 36, 44, 46, 52, 50, 46, 46, 46, 49, 61, 45, 41,
                41, 39, 40, 39, 39, 41, 39, 40, 37, 39, 42, 46, 51, 52, 54, 55, 48, 46)),
    1: dict(c=(0.0633, 0.0089), seed=7,
            R=(43, 41, 36, 31, 30, 30, 33, 34, 39, 44, 43, 46, 43, 41, 42, 42, 35, 35,
               33, 34, 36, 37, 40, 41, 40, 37, 37, 36, 37, 38, 38, 39, 40, 41, 44, 43)),
}
OPEN_HARMONICS = 9           # the trace (from a 150-pixel picture) smoothed to its first harmonics (6 lost
                             # the right one's peak toward the bridge, at 150 degrees, re-traced at 61 mm)
OPEN_SCALE = 1.0             # the cut's outline as a share of the traced dark
# V10: each opening's outline is an angular polygon (OPEN_POLY), no longer V7's smoothed trace (OPEN['R'],
# kept for the record), which read as two clean, rounded holes - wide-eyed.  Drawn over the concept's head
# detail (laid on its front by the pupils): straight, broken edges meeting at corners, bites and points of
# bone along the lower edges, each side its own - the creature's right one peaked in the middle of its top,
# where a crack runs up, its inner side straight down the bridge, its lower outer side running on down and
# out; the left one a narrower wedge, its top highest at its inner corner and stepping down outward.  Along
# the top of each, plates of the forehead's bone hang over the opening (EYE_PLATES), broken off in jagged
# edges: 'open' is the opening as seen (its top the plates' edges), 'cav' the cavity behind, which
# runs on up behind the plates.  Vertices (u, v) mm about OPEN[sx]['c'] (u outward, v up), in order round
# the opening, star-shaped about that centre
OPEN_POLY = {
    -1: dict(
        open=[(45.0, 6.5), (36.0, 14.5), (29.0, 27.0), (27.5, 39.0), (20.0, 42.0), (13.0, 44.5), (11.5, 57.5), (9.5, 55.0),
              (7.0, 41.5), (2.0, 40.0), (-6.0, 35.5), (-13.0, 37.0), (-28.5, 34.5), (-33.0, 29.5), (-28.5, 21.0), (-31.0, 2.0),
              (-29.5, -7.4), (-31.9, -11.6), (-28.5, -13.9), (-28.5, -14.0), (-19.6, -23.4), (-13.9, -19.9), (-16.7, -29.0), (-15.5, -31.5),
              (-10.5, -34.2), (-6.9, -39.0), (-1.9, -35.7), (0.0, -36.0), (6.7, -34.3), (7.2, -27.0), (11.6, -33.8), (17.0, -34.8),
              (24.1, -38.6), (24.9, -31.9), (27.5, -29.5), (34.2, -33.1), (32.5, -27.2), (42.7, -31.1), (44.0, -30.5), (45.0, -29.2),
              (51.0, -27.1), (50.3, -21.4), (49.0, -16.9), (40.7, -10.2), (50.0, -7.9), (51.5, -3.5)],
        cav=[(45.0, 6.5), (36.0, 14.5), (31.0, 35.0), (27.5, 47.0), (20.0, 51.0), (13.5, 51.0), (11.5, 57.5), (9.5, 55.0),
             (6.5, 51.0), (2.0, 50.5), (-6.0, 49.5), (-13.0, 49.0), (-29.0, 44.0), (-33.0, 29.5), (-28.5, 21.0), (-31.0, 2.0),
             (-29.5, -7.4), (-31.9, -11.6), (-28.5, -13.9), (-28.5, -14.0), (-19.6, -23.4), (-13.9, -19.9), (-16.7, -29.0), (-15.5, -31.5),
             (-10.5, -34.2), (-6.9, -39.0), (-1.9, -35.7), (0.0, -36.0), (6.7, -34.3), (7.2, -27.0), (11.6, -33.8), (17.0, -34.8),
             (24.1, -38.6), (24.9, -31.9), (27.5, -29.5), (34.2, -33.1), (32.5, -27.2), (42.7, -31.1), (44.0, -30.5), (45.0, -29.2),
             (51.0, -27.1), (50.3, -21.4), (49.0, -16.9), (40.7, -10.2), (50.0, -7.9), (51.5, -3.5)]),
    1: dict(
        open=[(38.3, 3.4), (39.1, 6.9), (34.1, 9.1), (31.5, 12.5), (24.0, 17.5), (14.5, 20.0), (7.0, 27.0), (3.5, 33.0),
              (-3.0, 38.5), (-12.0, 40.0), (-20.0, 46.0), (-29.0, 50.5), (-38.0, 47.5), (-43.0, 37.0), (-46.0, 30.0), (-49.9, 23.2),
              (-50.3, 18.3), (-46.1, 12.4), (-46.0, 12.0), (-44.0, 1.0), (-46.0, -7.5), (-41.0, -17.5), (-39.2, -19.1), (-31.3, -18.1),
              (-34.7, -23.4), (-33.0, -25.0), (-22.5, -23.0), (-22.3, -23.1), (-20.9, -26.8), (-16.0, -25.7), (-14.0, -26.5), (-6.0, -21.0),
              (-0.4, -21.9), (2.3, -26.2), (4.4, -22.5), (10.0, -22.5), (8.4, -15.9), (14.1, -22.5), (17.0, -22.5), (23.0, -20.0),
              (29.3, -20.5), (28.4, -15.7), (30.0, -13.4), (26.3, -9.6), (38.1, -10.9), (43.0, -6.0)],
        cav=[(41.2, 3.6), (43.5, 7.7), (39.7, 10.6), (34.0, 22.0), (26.0, 28.0), (15.5, 31.0), (8.0, 35.0), (4.0, 38.0),
             (-3.0, 38.5), (-12.0, 40.0), (-20.0, 46.0), (-29.0, 50.5), (-38.0, 47.5), (-43.0, 37.0), (-46.0, 30.0), (-49.9, 23.2),
             (-50.3, 18.3), (-46.1, 12.4), (-46.0, 12.0), (-44.0, 1.0), (-46.0, -7.5), (-41.0, -17.5), (-39.2, -19.1), (-31.3, -18.1),
             (-34.7, -23.4), (-33.0, -25.0), (-22.5, -23.0), (-22.3, -23.1), (-20.9, -26.8), (-16.0, -25.7), (-14.0, -26.5), (-6.0, -21.0),
             (-0.4, -21.9), (2.3, -26.2), (4.4, -22.5), (10.0, -22.5), (8.4, -15.9), (14.1, -22.5), (17.0, -22.5), (23.0, -20.0),
             (29.3, -20.5), (28.4, -15.7), (30.0, -13.4), (26.3, -9.6), (38.1, -10.9), (43.0, -6.0)]),
}
# V10: the concept's head detail, over which OPEN_POLY, EYE_PLATES, POINTS and CRACKS were drawn (laid on its
# front by the pupils), shows the head turned about 14 degrees to its right.  Seen from 14 degrees round
# (gs10_render's off_front), V9's openings, which match the concept-front, line up with it: their middles
# within 5 mm of its, against 1-1.3 cm seen from the front.  Its silhouette and mouth also stand to one side
# of its bridge.  Drawn as a front view, the openings were the turned view's: from the front the bone
# between them stood 2 cm to the creature's right of the face's centre line, and from 14 degrees round the
# right pupil sat against its opening's inner edge, turned twice.  TURN takes the drawing back to the front.
# Per side, the drawn u is scaled and moved across (u' = a u + b, mm), by how far the 14-degree view moves
# each opening's inner and outer edges against the pupils (V9's, measured): the right one 14 mm in toward
# the bridge and a little wider, the left one 12 mm out and narrower.  From the front they are then where
# the concept-front's are, the bone between them on the face's centre line; from 14 degrees round, where
# the head detail's are.  (a, b) per side; OPEN_C: each opening's centre, so moved
TURN = {-1: (1.026, -14.1), 1: (0.908, 12.3)}
OPEN_C = {sx: (OPEN[sx]["c"][0] + sx * TURN[sx][1] / 1000.0, OPEN[sx]["c"][1]) for sx in OPEN}


def _turned_deg(sx, at):
    """V10: an angle round side sx's opening as drawn (degrees: 0 = outward, 90 = up), as TURN scales it."""
    a = math.radians(at)
    return math.degrees(math.atan2(math.sin(a), TURN[sx][0] * math.cos(a)))


# V10: the broken edges' small-scale jag: (its size as a share of the radius, the mean spacing of its
# knots in degrees), at two scales
OPEN_JAG = ((0.045, 9.0), (0.018, 3.0))
# V10: the plates over the openings are this thick below the worn surface (m; the cut follows 'open'
# within it and 'cav' behind it), going over within the second figure
PLATE_T = (0.0060, 0.0040)
# V7: the eyeballs, deep in the openings, a little in toward the bridge from each opening's middle as the
# concept's pupils are; each socket's tunnel runs from its opening straight back to its eye.  at: the
# eyeball's centre seen from the front (x, z, m).  V10: the pupils where the concept's are, seen from the
# front - 2 cm apart in height, as its openings are (V7 to V9: 1 cm; the right eye 5 mm down, the left
# 5 mm up), so each sits in its dark as the concept's do (gs10_eye_check)
EYE = dict(depth=XP["eye_depth"], r=XP["eye_r"], at=XP["eye_at"])      # (V15: XP; V10: 0.096, 0.014, V10_EYE_AT)


def _ps(v, sx):
    """V15: a value given for both sides, or per side ({-1: the creature's right, 1: its left})."""
    return v[sx] if isinstance(v, dict) else v
EYE_V9_AT = {-1: (-0.0690, -0.0108), 1: (0.0525, -0.0010)}       # V7's to V9's (for the record, and V9's measures)
PUPIL_R = 0.0017                             # V5: a tiny red point (V4: 3 mm)
SOCKET_MAT = 6                               # V6: 'mat' tag of the sockets' matte black walls (gs10_materials: GS7_socket)
MOUTH_MAT = 7                                # V8: 'mat' tag of the skull's palate (gs10_materials: GS9_mouth)
# V7: the shading to black (the skull's 'shade' attribute, read by gs10_materials' GS7_skull_crust):
# full: inside an opening's outline from this share of its size in; rim: fading out by this share -
# along the top, plus this much more round the sides and below, give or take this much (noise) -
# there, on the bone's worn surface only `surface` of that (its pits and cracks take all of it); back:
# not deeper behind the face than this (m: out at the back of the skull the openings' lines come out);
# under: the stain under the eyes at most this dark; tears: the forehead holes (by seed) at most
# this dark inside, from 6 mm down to 3 cm; pocks: the pocks' floors at most this dark (from 1.2 cm down)
SHADE = dict(full=1.03, rim=(1.08, 0.08, 0.05), surface=0.4, back=0.17, under=0.55,
             tears={1: 0.92, 2: 0.92}, pocks=0.55,
             edge=(0.0012, 0.0028, 0.0012), soot=(0.010, 0.012), soot_top=0.85)
# V10: the openings go black at the cut's own edge (across: its points, cracks and wear included - by the
# polygon's rho the bone points inside it were black, unseen) and fade out within edge mm of it: (along the
# top, this much more round the sides and below, give or take this much (noise)); the stain round them
# (soot) reaches (this, give or take this much) and is mostly (soot_top) gone over their tops, so the
# plates there are lit up to their broken edges
class TArch(H3.Arch):
    """V8: a dental arch narrowing to the front - its straight sides closing in toward a small round
    front (radius rc), not running parallel as H3.Arch's (a rounded rectangle) do - so the lower jaw
    comes to a narrow, rounded point.  A is its half-width at the back ends (y = yb).  The shape is the
    hull of the front circle and a large circle far behind (sdf), open at the back as H3.Arch is."""

    def __init__(self, A, yf, yb, rc, z, slope=H3.SLOPE, droop=0.0, far=1.0):
        self.A, self.yf, self.yb, self.rc, self.z, self.slope, self.droop = A, yf, yb, rc, z, slope, droop
        self.y1, self.h = yf + rc, far
        lo, hi = rc, rc + 0.999 * far
        for _ in range(80):                                     # the far circle's radius: sides through (+-A, yb)
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if self._half(mid, yb) < A else (lo, mid)
        self.r2 = 0.5 * (lo + hi)
        b = (rc - self.r2) / far
        a = math.sqrt(1.0 - b * b)
        self._ab = (a, b)
        ty = self.y1 + rc * b                                   # where the sides meet the front circle
        t0, t1 = math.atan2(b, -a), math.atan2(b, a)
        pts = [(-self._half(self.r2, y), y) for y in np.linspace(yb, ty, 80, endpoint=False)]
        pts += [(rc * math.cos(t), self.y1 + rc * math.sin(t)) for t in np.linspace(t0, t1, 60, endpoint=False)]
        pts += [(self._half(self.r2, y), y) for y in np.linspace(ty, yb, 80)]
        self.P = np.array(pts)
        seg = np.linalg.norm(np.diff(self.P, axis=0), axis=1)
        self.s = np.concatenate([[0.0], np.cumsum(seg)])
        self.L = float(self.s[-1])
        P3 = np.concatenate([self.P, (z + slope * (self.P[:, 1] - yf) + droop * (self.P[:, 0] / A) ** 2)[:, None]], 1)
        self.tree = cKDTree(P3)

    def _half(self, r2, y):
        b = (self.rc - r2) / self.h
        return (self.rc - b * (y - self.y1)) / math.sqrt(1.0 - b * b)

    def sdf(self, x, y, inset=0.0):
        a, b = self._ab
        px, py = np.abs(np.asarray(x, float)), np.asarray(y, float) - self.y1
        k = -b * px + a * py
        d = np.where(k < 0.0, np.hypot(px, py) - self.rc,
                     np.where(k > a * self.h, np.hypot(px, py - self.h) - self.r2, a * px + b * py - self.rc))
        return d + inset

    def inside(self, x, y, inset=0.0):
        return self.sdf(x, y, inset)


HINGE = np.array([0.0, 0.045, -0.120])       # the jaw hinge; axis along x
CONDYLE_X = 0.118
GUM_UP_Z, GUM_LO_Z = -0.086, -0.198          # gum lines at the front, the mouth closed
# V8: both arches narrower - the teeth's span from the front a quarter less than V7's (the concept's
# upper row is about 1.45 times the eyes' spacing, V7's was 1.9) - the upper a round U (V7: A=0.098,
# rc=0.074), its ends dropping a little more at the sides (droop), so from the front its roots arch over
# the mouth instead of running straight across it; the lower a narrow V closing in to a small round
# front well inside the upper (TArch; V7: a rounded rectangle, A=0.076, rc=0.060)
# V9: the upper arch nearly V7's width again (V8: A=0.076), its ends dropping a little at the sides;
# the lower a U again, as V7's (V8's narrow V made the mouth tall and the jaw a tray under it), a
# little narrower than V7's (A=0.076) so the upper teeth hang well clear outside it
UPA = H3.Arch(z=GUM_UP_Z, **XP["upa"])     # upper teeth (V15: XP; V10: A=0.086, yf=-0.272, yb=0.010, rc=0.072, slope=-0.03, droop=-0.008)
LOA = H3.Arch(z=GUM_LO_Z, **XP["loa"])     # lower teeth (V15: XP; V10: A=0.068, yf=-0.246, yb=0.010, rc=0.056, slope=0.08, droop=-0.004)
JAW_POSES = {"Neutral": 0.0, "PartlyOpen": 18.0, "FullyOpen": 40.0}    # degrees about the hinge (the rig's)
# V8: the jaw's rest pose - the Jaw bone's rest, the Neutral position - hangs REST_OPEN degrees open from
# closed: the lower jaw's pieces are modelled closed and turned this far about the hinge before they are
# skinned (gs10_head.build), so at rest the jaws stand apart with the dark of the mouth between them;
# the rig, its hinge and its actions are V7's, so PartlyOpen and FullyOpen are REST_OPEN + 18 and + 40
# from closed
REST_OPEN = XP["rest_open"]  # V9: slightly parted, 8 (V8: 12, which held the mouth open at rest); V15: XP
CHEEK_BUILD = JAW_POSES["PartlyOpen"]        # the cheek walls are modelled here (from the rest) and skinned


def arch_inside(arch, x, y, inset):
    """Like Arch.inside, but the inset may vary point by point."""
    if hasattr(arch, "sdf"):
        return arch.sdf(x, y, np.asarray(inset, float))
    far = arch.yb + 1.0
    yc, hy = (arch.yf + far) / 2, (far - arch.yf) / 2
    inset = np.asarray(inset, float)
    return S.rrect2(x, y - yc, arch.A - inset, hy - inset, np.maximum(arch.rc - inset, 0.004))


_TREES2 = {}


def arch_s(arch, x, y):
    """Arc length along the arch of the arch point nearest each (x, y)."""
    t = _TREES2.get(id(arch))
    if t is None:
        t = _TREES2[id(arch)] = cKDTree(arch.P)
    i = t.query(np.stack([x, y], 1), workers=4)[1]
    return arch.s[np.clip(i, 0, len(arch.s) - 1)]


def face_y(z, x=0.0):
    """The face's front at height z, across at x: it leans back and curves back toward the sides."""
    return FACE["y0"] + (np.asarray(z, float) - FACE["z0"]) * TAN_FT + FACE["curve"] * np.asarray(x, float) ** 2


def jaw_rotation(deg):
    return S.rot_x(math.radians(deg))


def to_open(V, deg):
    """Jaw-frame points (modelled closed) turned `deg` degrees open about the hinge."""
    R = jaw_rotation(deg)
    return (np.asarray(V, float) - HINGE) @ R.T + HINGE


def to_closed(V, deg):
    R = jaw_rotation(deg)
    return (np.asarray(V, float) - HINGE) @ R + HINGE


def _blend_ab(w, deg):
    """A linear blend of the head (weight 1 - w) and the jaw turned `deg` (weight w) acts in the y-z
    plane as a scaled rotation [[a, -b], [b, a]] about the hinge (x is untouched)."""
    t = math.radians(deg)
    w = np.asarray(w, float)
    return (1.0 - w) + w * math.cos(t), w * math.sin(t)


def blend_open(V, w, deg):
    """Points skinned to the head (1 - w) and the jaw (w), the jaw turned `deg` degrees open."""
    a, b = _blend_ab(w, deg)
    Q = np.asarray(V, float) - HINGE
    out = Q.copy()
    out[:, 1] = a * Q[:, 1] - b * Q[:, 2]
    out[:, 2] = b * Q[:, 1] + a * Q[:, 2]
    return out + HINGE


def blend_unopen(V, w, deg):
    """The inverse of blend_open: points posed with the jaw `deg` open back to the rest pose."""
    a, b = _blend_ab(w, deg)
    Q = np.asarray(V, float) - HINGE
    k = 1.0 / (a * a + b * b)
    out = Q.copy()
    out[:, 1] = k * (a * Q[:, 1] + b * Q[:, 2])
    out[:, 2] = k * (-b * Q[:, 1] + a * Q[:, 2])
    return out + HINGE


# ----------------------------------------------------------------------------- the cranium

_VR = S.rot_x(math.radians(VAULT["pitch"]))


def vault(P):
    """The braincase: an egg, narrower at the forehead than over the ears, tipped forward so the
    forehead slopes down to the brow and the crown and the back stand high."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    Q = (P - np.asarray(VAULT["c"])) @ _VR
    k = 1.0 - 0.10 * S.sstep(0.0, -0.21, Q[:, 1])
    D = H3.superellipsoid(np.stack([Q[:, 0] / k, Q[:, 1], Q[:, 2]], 1), (0.0, 0.0, 0.0), VAULT["r"], VAULT["p"]) * np.minimum(k, 1.0)
    return D - 0.010 * np.exp(-((y - 0.06) / 0.12) ** 2 - (x / 0.12) ** 2) * S.sstep(0.06, 0.16, z)


TEMPLE = dict(c=(0.240, -0.104, -0.012), r=(0.070, 0.088, 0.064))


def temple_hollows(P):
    """The temples: hollowed behind the sockets, above the zygomatic arches."""
    D = None
    for sx in (-1, 1):
        c = TEMPLE["c"]
        d = S.ellipsoid(P, (sx * c[0], c[1], c[2]), TEMPLE["r"])
        D = d if D is None else np.minimum(D, d)
    return D


# V5.  Bone points left standing on each opening's rim where it broke away, mostly along the top and
# the outer side, so the opening is ragged and partly hidden rather than a clean hole: (angle - 0 =
# outward, 90 = up, 180 = toward the bridge -, half-widths before and after it (degrees; unequal, so
# the points lean), how far in (share of the radius), how far in from the worn surface they reach
# (m)).  The points are as thick as the rim at the edge and thin out going in, so behind them the
# cavity opens wider than the opening.
# V7: small and few - the traced outline is the opening's shape; the points only break its edge - and
# each side its own; none hang from the top edge
POINTS = {
    -1: [(-22, 9, 8, 0.10, 0.014), (-106, 12, 10, 0.08, 0.012), (-150, 8, 12, 0.07, 0.010)],
    1: [(14, 8, 8, 0.08, 0.012), (-40, 10, 9, 0.10, 0.014), (-132, 12, 12, 0.07, 0.010)],
}
# ... and cracks running out from the opening into the bone round it (the dark reaches out between
# the points): (angle, half-width (degrees), how far out (share of the radius)).  V7: out to the side
# and down, and along the top a few short, broad bites up into the bone over the opening, so its upper
# edge is broken unevenly rather than running in one line (no long cracks up: they read as lines on a brow)
# V10: the points and cracks fewer, on the outer and lower sides only (the polygon has its own corners
# and cracks, and along the top the plates' broken edges are the break)
CRACKS = {
    -1: [(-62, 3, 0.16), (-118, 4, 0.10)],
    1: [(-80, 3, 0.14), (-150, 4, 0.10)],
}


def _periodic(th, seed, ks):
    """Smooth noise of the angle round the opening (periodic, so the outline closes), about [-1, 1]."""
    rng = np.random.default_rng(seed)
    out = np.zeros_like(th)
    tot = 0.0
    for k in ks:
        a = rng.uniform(0.6, 1.0) / k ** 0.7
        out = out + a * np.cos(k * th + rng.uniform(0.0, 2.0 * math.pi))
        tot += a * a
    return out / math.sqrt(2.0 * tot)


def _peak(th, at, hw0, hw1, power):
    """A pointed bump in the angle th (radians) at `at` degrees, hw0 / hw1 degrees wide before / after."""
    dt = (th - math.radians(at) + math.pi) % (2.0 * math.pi) - math.pi
    hw = np.where(dt < 0.0, math.radians(hw0), math.radians(hw1))
    return np.clip(1.0 - np.abs(dt) / hw, 0.0, 1.0) ** power


_POLY = {}


def _poly(sx, which):
    """V10: side sx's polygon (OPEN_POLY[sx][which], turned to the front by TURN): (its vertices' angles,
    ascending; the vertices (u, v) about OPEN_C[sx], m)."""
    p = _POLY.get((sx, which))
    if p is None:
        uv = np.asarray(OPEN_POLY[sx][which], float) / 1000.0
        uv[:, 0] *= TURN[sx][0]
        a = np.arctan2(uv[:, 1], uv[:, 0])
        o = np.argsort(a)
        p = _POLY[(sx, which)] = (a[o], uv[o])
    return p


_JAG = {}


def _jag(sx, th):
    """V10: the broken edge's jag at the angle th, a share of the radius: piecewise-linear noise of the angle
    through random knots (OPEN_JAG's two scales; periodic, so the outline closes)."""
    k = _JAG.get(sx)
    if k is None:
        rng = np.random.default_rng(500 + OPEN[sx]["seed"])
        k = []
        for amp, sp in OPEN_JAG:
            at = np.cumsum(rng.uniform(0.5, 1.5, int(720.0 / sp)) * math.radians(sp))
            at = at[at < 2.0 * math.pi]
            k.append((at, amp * rng.uniform(-1.0, 1.0, len(at))))
        _JAG[sx] = k
    t = np.mod(np.asarray(th, float), 2.0 * math.pi)
    out = np.zeros(t.shape)
    for at, val in k:
        out = out + np.interp(t, at, val, period=2.0 * math.pi)
    return out


def poly_r(sx, th, which="open"):
    """V10: the distance (m) from side sx's opening's centre to its polygon (OPEN_POLY[sx][which]) along
    the angle th (radians; 0 = outward, pi/2 = up): its straight edges, without the jag."""
    a, uv = _poly(sx, which)
    t = np.mod(np.asarray(th, float) + math.pi, 2.0 * math.pi) - math.pi
    n = len(a)
    i = np.searchsorted(a, t) % n
    p0, p1 = uv[(i - 1) % n], uv[i]
    e = p1 - p0
    num = p0[..., 0] * e[..., 1] - p0[..., 1] * e[..., 0]
    den = np.cos(t) * e[..., 1] - np.sin(t) * e[..., 0]
    return num / den


def outline_r(sx, th):
    """The distance (m) from side sx's opening's centre to its outline at the angle th (radians; 0 =
    outward, pi/2 = up).  V10: the polygon as seen - the plates' broken edges along its top - jagged
    (V7: the concept-front's traced outline, smoothed)."""
    return poly_r(sx, th, "open") * (1.0 + _jag(sx, th))


def cavity_r(sx, th):
    """V10: the distance to the cavity's outline behind the plates (the outline itself elsewhere)."""
    return poly_r(sx, th, "cav") * (1.0 + _jag(sx, th))


def open_axis(sx, w):
    """V7: side sx's socket's axis (x, z) at the depth w behind the face: from the opening's centre at the
    face straight back to its eye (EYE['at'] at EYE['depth']), and on past it.  V10: from OPEN_C."""
    cx, cz = OPEN_C[sx]
    AX = XP["socket_axis"] or EYE                               # V15: an exploration may move the eyes, not the sockets
    ex, ez = AX["at"][sx]
    k = np.clip(np.asarray(w, float) - RIM_W, 0.0, None) / (_ps(AX["depth"], sx) - RIM_W)      # V10: from RIM_W back
    return cx + (ex - cx) * k, cz + (ez - cz) * k


def open_polar(P, sx):
    """V7: (rho, vn, th) of the points P about side sx's opening at the face: rho = the distance from its
    centre over the outline's radius that way (1 on the outline), vn = the height above the centre over
    that radius, th = the angle (0 = outward, pi/2 = up).  V10: about OPEN_C."""
    cx, cz = OPEN_C[sx]
    uo = sx * (P[:, 0] - cx)
    v = P[:, 2] - cz
    th = np.arctan2(v, uo)
    R = outline_r(sx, th)
    return np.hypot(uo, v) / R, v / R, th


FACE_ZONE = (0.060, 0.100)    # the changes round the eyes (V5's, V6's) fade out between these depths behind the face (m)


def face_zone(P):
    """1 at the face, down to FACE_ZONE[0] behind it, fading to 0 at FACE_ZONE[1]: V5's changes to the
    bone round the eyes stop there, so deeper in the head - and out at the back of the skull, where the
    sockets' lines come out - the skull is V4's."""
    return S.sstep(FACE_ZONE[1], FACE_ZONE[0], P[:, 1] - face_y(P[:, 2], P[:, 0]))


def rim_zone(P):
    """V5: (0..1 within about 2.5 cm of each socket's opening, 0..1 below its middle) - where the bone
    round the openings is given more relief and is worn as deep as elsewhere.  Only at the face
    (face_zone), not on along the sockets' line through the head."""
    near = np.zeros(len(P))
    low = np.zeros(len(P))
    w = P[:, 1] - face_y(P[:, 2], P[:, 0])
    fz = face_zone(P)
    for sx in (-1, 1):
        rho, vn, _ = open_polar(P, sx)                  # V7: round each traced opening
        n = S.sstep(1.75, 1.20, rho) * S.sstep(-0.060, -0.030, w) * fz
        near = np.maximum(near, n)
        low = np.maximum(low, n * S.sstep(0.0, -0.45, vn))
    return near, low


# V6: the bone round each opening sinks toward it, so the face runs down into the socket and the opening
# sits back in it: (from how far out it starts (share of the radius), how deep it is at the rim (m), the
# share of that below the opening (less there: a slope up to the light under the eye would be a lit shelf)
# and above it (less there too: a slope down to the rim faces down, so it lies in shadow and read as a
# ceiling over the eye, its top edge as a visor - over the eye the face runs on down and rolls into the
# socket instead, ROUND))
# V7: and less on the inner side, toward the bridge (inner: the share there), so the bridge is broad and
# lit between the openings, as the concept's is (sunk, its slopes face away from the light and ran a dark
# band down each opening's inner side)
RECESS = dict(out=1.55, depth=0.011, low=0.40, top=0.10, inner=0.30)   # V10: top 0.10 (V7: 0.30) - the plates flat, not bent into the hole


# V7: the bone round each opening stands no deeper than this behind the face's front (RIM_FILL: depth,
# give or take rough (two scales, m)) - filled up to it, and its wear held to `wear` (m) - within
# ring[0] times the opening's radius, fading out by ring[1]; over the top (65-115 degrees) only `top` of
# that, so the forehead still breaks off at the opening.  Worn as deep as the rest (V6's), the bone
# there sank 3-7 cm behind the face in troughs - under the right opening, at the left one's outer top
# corner (where the form itself is sunk), along its side toward the bridge - which lay in shadow, so
# from the front each opening's dark ran on 1-1.5 cm past its outline there; the concept's bone is lit
# up to the edge of the black.  (rough: fbm at two scales and ridges (m); low: it fades out going down
# between these heights (m: above the gum); back: it reaches no deeper than this (m))
RIM_FILL = dict(depth=0.010, rough=(0.010, 0.006, 0.004), ring=(1.30, 1.70), top=0.35, k=0.008, wear=0.018,   # V10: rougher, worn 1.8 cm (V7: 1.3)
                low=(-0.085, -0.068), back=0.095)


def rim_ring(P):
    """V7: 0..1 - 1 within RIM_FILL['ring'][0] times either opening's radius (any depth, at the face:
    face_zone), fading out by ring[1]; less over the top."""
    g = np.zeros(len(P))
    for sx in (-1, 1):
        rho, vn, th = open_polar(P, sx)
        k = 1.0 - (1.0 - RIM_FILL["top"]) * S.sstep(0.82, 0.95, np.sin(th))
        g = np.maximum(g, k * S.sstep(RIM_FILL["ring"][1], RIM_FILL["ring"][0], rho))
    return g * face_zone(P) * S.sstep(RIM_FILL["low"][0], RIM_FILL["low"][1], P[:, 2])


def rim_fill(P, g=None):
    """V7: distance-like field of the bone filled up to RIM_FILL['depth'] behind the face's front round
    the openings (rim_ring); no effect beyond the ring."""
    g = rim_ring(P) if g is None else g
    w = P[:, 1] - face_y(P[:, 2], P[:, 0])
    ro = RIM_FILL["rough"]
    d = (RIM_FILL["depth"] + ro[0] * S.fbm(P, 22.0, 2, seed=191) + ro[1] * S.fbm(P, 55.0, 2, seed=193)
         + ro[2] * S.ridged(P, 34.0, 2, seed=195) ** 2 + 0.05 * (1.0 - g) + 0.30 * S.sstep(0.08, 0.0, g))
    return np.maximum((d - w) * math.cos(math.radians(FACE["tilt"])), w - RIM_FILL["back"])


def recess(P):
    """V6: how far the bone round the openings is sunk (m, >= 0): nothing from RECESS['out'] times the
    radius out, the full depth at the opening's outline; at the face only (face_zone)."""
    out = np.zeros(len(P))
    w = P[:, 1] - face_y(P[:, 2], P[:, 0])
    fz = face_zone(P) * S.sstep(-0.060, -0.030, w)
    for sx in (-1, 1):
        rho, vn, th = open_polar(P, sx)                 # V7: round each traced opening
        k = RECESS["depth"] * (1.0 - (1.0 - RECESS["low"]) * S.sstep(-0.2, -0.8, vn)
                               - (1.0 - RECESS["top"]) * S.sstep(0.2, 0.8, vn))
        k = k * (1.0 - (1.0 - RECESS["inner"]) * S.sstep(0.3, 0.8, -np.cos(th)))
        out = np.maximum(out, k * S.sstep(RECESS["out"], 1.0, rho) ** 1.5)
    return out * fz


# V4's socket tunnels (gs4_head.sockets, with V4's measurements), kept for one thing only.  V4 eased the
# wear along its tunnels (gs4_head.skull_field's `keep`), and that easing ran on past the sockets'
# ends, along their lines through the head and out at the back of the skull.  Deep in the head V5
# keeps it exactly as V4 had it (skull_field), so there the skull is V4's; at the face V5's sockets
# replace it.
SOCK_V4 = dict(x=0.079, z=-0.018, hx=0.045, hz=0.046, r=0.028, depth=0.125, taper=0.42, conv=0.10,
               tilt=6.0, slant=-6.0, flare=0.06)


def v4_tunnels(P, w):
    """gs4_head.sockets' first two values, unchanged: (the distance to V4's tunnels, the distance
    across their outline)."""
    tilt = math.tan(math.radians(SOCK_V4["tilt"]))
    out = across = None
    for sx in (-1, 1):
        wc = np.clip(w, 0, None)
        u0 = P[:, 0] - sx * (SOCK_V4["x"] - SOCK_V4["conv"] * wc)
        v0 = P[:, 2] - (SOCK_V4["z"] - wc * tilt)
        a = sx * math.radians(SOCK_V4["slant"])
        u = u0 * math.cos(a) + v0 * math.sin(a)
        v = -u0 * math.sin(a) + v0 * math.cos(a)
        t = np.clip(w / SOCK_V4["depth"], 0, 1)
        sh = 1 - SOCK_V4["taper"] * t ** 1.1
        hz = SOCK_V4["hz"] * sh
        u = u / (1.0 + SOCK_V4["flare"] * np.clip(v / hz, -1.0, 1.0))
        d2 = S.rrect2(u, v, SOCK_V4["hx"] * sh, hz, SOCK_V4["r"] * sh)
        d2 = d2 + 0.0090 * S.fbm(P * np.array([1.0, 0.4, 1.0]), 8.0, 2, seed=61 + sx)
        d2 = d2 + 0.0035 * S.fbm(P * np.array([1.0, 0.4, 1.0]), 20.0, 2, seed=63 + sx)
        stripe = S.fbm(np.stack([u * 60.0, v * 4.0, w * 3.0 + sx * 3.1], 1), 1.0, 2, seed=71 + sx)
        upper = S.sstep(0.15, 0.85, v / hz)
        d2 = d2 + 0.008 * upper * S.sstep(0.05, 0.45, stripe)
        d = S.smax(d2, w - SOCK_V4["depth"], 0.024)
        out = d if out is None else np.minimum(out, d)
        across = d2 if across is None else np.minimum(across, d2)
    return out, across


V4_CUT_ZONE = (0.100, 0.115)  # V4's tunnels' cut is kept from here (behind the eyeballs) inwards (m)


def v4_tunnel_cut(P, D):
    """D with V4's tunnels cut into it (as gs4_head.skull_shape did) where it is deeper in the head
    than the back of the eyeballs (V4_CUT_ZONE), D itself in front of that.  V4's cut reached on
    past its tunnels' ends: the bone along their lines, deep in the head, was held to their
    distance, and the holes eaten into the skull (carve_holes) go down to a fixed depth in it - so
    without the cut the temples' holes would end differently inside.  With it, the skull is V4's
    there."""
    w = P[:, 1] - face_y(P[:, 2], P[:, 0])
    tw = S.sstep(V4_CUT_ZONE[0], V4_CUT_ZONE[1], w)
    # the cut can only change D where D < 0.010 - (the depth past the tunnels' ends)
    m = (tw > 0.0) & (D < 0.010 - (w - SOCK_V4["depth"]))
    if not m.any():
        return D
    out = D.copy()
    sd = v4_tunnels(P[m], w[m])[0]
    out[m] = D[m] + tw[m] * (S.smax(D[m], -sd, 0.010) - D[m])
    return out


def v4_keep_deep(P):
    """V4's wear guard along its socket tunnels (gs4_head.skull_field's `keep`, unchanged), where it
    is deeper in the head than face_zone reaches (0 at the face)."""
    w = P[:, 1] - face_y(P[:, 2], P[:, 0])
    deep = 1.0 - face_zone(P)
    out = np.zeros(len(P))
    tilt = math.tan(math.radians(SOCK_V4["tilt"]))
    wc = np.clip(w, 0, None)
    near = np.zeros(len(P), bool)
    for sx in (-1, 1):      # only near the tunnels' lines (keep is 0 more than about 9 cm from them)
        near |= (np.abs(P[:, 0] - sx * (SOCK_V4["x"] - SOCK_V4["conv"] * wc)) < 0.13) & (np.abs(P[:, 2] - (SOCK_V4["z"] - wc * tilt)) < 0.13)
    m = (deep > 0.0) & near
    if m.any():
        Q, wq = P[m], w[m]
        below = S.sstep(-0.5, -1.0, (Q[:, 2] - SOCK_V4["z"]) / SOCK_V4["hz"])
        keep = S.sstep(0.030, 0.006, v4_tunnels(Q, wq)[1]) * S.sstep(-0.004, 0.010, wq) * (1.0 - 0.6 * below)
        out[m] = keep * deep[m]
    return out


def zygomatic(P):
    """Cheekbones and zygomatic arches: a mass under each socket's outer half, standing forward of
    the face's sides; the arch runs back from it, flat and deep, to its root above the hinge."""
    D = None
    for sx in (-1, 1):
        body = S.ellipsoid(P, (sx * 0.126, -0.200, -0.050), (0.038, 0.034, 0.023))
        a1 = H3.bar(P, (sx * 0.140, -0.186, -0.046), (sx * 0.166, -0.112, -0.060), (0.015, 0.010), (0.013, 0.009), 0.006, (sx, 0, 0))
        a2 = H3.bar(P, (sx * 0.166, -0.112, -0.064), (sx * 0.160, 0.012, -0.082), (0.013, 0.009), (0.017, 0.012), 0.006, (sx, 0, 0))
        d = S.smin(S.smin(body, a1, 0.016), a2, 0.012)
        D = d if D is None else np.minimum(D, d)
    return D


def sockets(P, wl=None, parts=False):
    """(distance to the socket cavities, distance to their outline across the cavity - negative inside
    it, at any depth, the depth behind the face).

    V5: each cavity is irregular - a rounded opening, flatter along the top under the level brow, its
    outline wandering, broken into bone points along the top and the outer side and cracked out
    between them (POINTS, CRACKS); the points thin out going in, and behind the rim the cavity opens
    wider than the opening (so its walls are out of sight, in the brow's shadow), then narrows and
    converges going deep.  The two sides differ a little (SIDE).

    wl: how far each point is below the worn surface the sockets are cut into (skull_field passes it;
    without it the face's front stands in).  The rim's points, its cracks and the widening behind it go
    by it, so the points are the worn outer bone itself, broken off; the cavity's depth, taper and axis
    go by the depth behind the face.  parts=True also returns the outline without the points and
    cracks (`base`) and, per point, how far it is inside a bone point (`spike`, 0..1)."""
    w = P[:, 1] - face_y(P[:, 2], P[:, 0])
    m = (np.abs(P[:, 0]) < 0.20) & (P[:, 2] > -0.13) & (P[:, 2] < 0.10) & (w > -0.06) & (w < 0.16)
    res = dict(sd=np.full(len(P), 0.2), across=np.full(len(P), 0.2), w=w, base=np.full(len(P), 0.2), spike=np.zeros(len(P)))
    if m.any():
        r = _sockets(P[m], w[m], None if wl is None else np.asarray(wl)[m], parts)
        for k, v in r.items():
            res[k][m] = v
    if parts:
        return res
    return res["sd"], res["across"], w


def _sockets(P, w, wl, parts):
    out = across = base = spike = None
    wc = np.clip(w, 0, None)
    wl = wc if wl is None else np.clip(wl, 0, None)
    t = np.clip((w - RIM_W) / SOCK["depth"], 0, 1)                      # V10: from RIM_W back
    taper = 1.0 - SOCK["taper"] * t ** 1.1
    rough = 0.0045 * S.fbm(P * np.array([1.0, 0.4, 1.0]), 9.0, 2, seed=61) + 0.0020 * S.fbm(P, 24.0, 2, seed=63)
    rough = rough * (0.25 + 0.75 * S.sstep(0.004, 0.020, wl))          # V10: a quarter at the rim (it bent the straight edges)
    for sx in (-1, 1):
        op = OPEN[sx]
        ax, az = open_axis(sx, wc)                                               # V7: straight back to the eye
        uo = sx * (P[:, 0] - ax)                                                 # + = outward
        v = P[:, 2] - az
        th = np.arctan2(v, uo)
        Ro, Rc = outline_r(sx, th), cavity_r(sx, th)                             # V10: the opening as seen
        R0 = Ro + (Rc - Ro) * S.sstep(PLATE_T[0], PLATE_T[0] + PLATE_T[1], wl)   # ... and behind the plates
        vn = v / R0
        top = S.sstep(0.0, 0.6, vn)                                              # V6: 0 below the middle, 1 at the top
        under = SOCK["under"] + (SOCK["under_top"] - SOCK["under"]) * top
        rm = R0 * taper * (1.0 + under * S.sstep(0.003, 0.022, wl))
        # the edge's small-scale wear (V7: the outline itself is traced, so only the finer wobble).  V10: none -
        # the outline's own jag (outline_r) is the wear, and a smooth wobble bent the polygon's straight edges
        wobble = 0.0
        pts = np.zeros_like(th)
        for at, hw0, hw1, hgt, reach in POINTS[sx]:                             # each point thins out going in
            pts = pts + hgt * _peak(th, _turned_deg(sx, at), hw0, hw1, 1.25) * S.sstep(reach, reach - 0.010, wl)
        cracks = np.zeros_like(th)
        for at, hw, hgt in CRACKS[sx]:
            cracks = cracks + hgt * _peak(th, _turned_deg(sx, at), hw, hw, 1.6)   # V10: as drawn, turned (TURN)
        cracks = cracks * S.sstep(0.030, 0.012, wl)
        d0 = np.hypot(uo, v) - rm * (1.0 + wobble) + rough
        d2 = d0 + (pts - cracks) * rm
        # streaks hanging down the roof inside
        stripe = S.fbm(np.stack([uo * 60.0, v * 4.0, w * 3.0 + sx * 3.1], 1), 1.0, 2, seed=71 + sx)
        d2 = d2 + 0.006 * S.sstep(0.15, 0.85, vn) * S.sstep(0.05, 0.45, stripe) * S.sstep(0.010, 0.024, wl)
        d = S.smax(d2, w - SOCK["depth"], 0.024)
        out = d if out is None else np.minimum(out, d)
        across = d2 if across is None else np.minimum(across, d2)
        if parts:
            sp = S.sstep(0.004, -0.004, d0) * S.sstep(-0.003, 0.003, d2)       # inside the opening's outline, outside the cavity
            base = d0 if base is None else np.minimum(base, d0)
            spike = sp if spike is None else np.maximum(spike, sp)
    r = dict(sd=out, across=across)
    if parts:
        r.update(base=base, spike=spike)
    return r


# V10: broken plates of the bone lying over the top of each opening (EYE_PLATES), so the plating partly
# overlaps its upper edge, as the concept's does.  Each is the worn bone's outer layer lifted off it: its
# lower edge broken off over the opening (within PLATE_T of the surface the cut follows OPEN_POLY 'open',
# so the plate's edge is the opening's top as seen), the cavity running on up behind it ('cav'), its sides
# broken off short, and its top running back into the bone (no step there: a step across the forehead over
# an eye reads as a brow).  Each side its own, neither over the whole top of its opening - the creature's
# right one in two pieces, over the middle and inner part of its top and over its outer part; the left
# one over its outer part and on down its outer side.  (per plate: its outline (u, v) mm about
# the opening's centre (u outward, v up) - the lower edge a few mm below the opening's top, for the cut to
# break off; how far it stands off the bone at its lower edge (m); the heights (v, mm) it rises from 0 at
# to all of that at)
EYE_PLATES = {
    -1: [
        dict(poly=[(-34.0, 30.0), (-28.5, 31.0), (-13.0, 33.0), (-6.0, 31.5), (2.0, 36.0), (8.0, 37.5), (9.5, 50.0), (10.0, 62.0),
                  (4.0, 66.0), (-6.0, 63.0), (-14.0, 69.0), (-24.0, 66.0), (-31.0, 60.0), (-35.5, 47.0)],
             lift=0.0090, rise=(66.0, 46.0)),
        dict(poly=[(12.0, 38.0), (20.0, 38.0), (27.5, 35.0), (28.0, 24.0), (34.0, 30.0), (36.5, 41.0), (33.0, 52.0), (25.0, 58.0),
                  (17.0, 60.0), (12.5, 56.0)],
             lift=0.0055, rise=(60.0, 44.0)),
    ],
    1: [
        dict(poly=[(2.0, 29.0), (6.0, 23.0), (14.5, 16.0), (24.0, 13.5), (31.5, 8.5), (37.0, 0.0), (41.5, -1.0), (46.0, 8.0),
                  (46.5, 22.0), (41.0, 33.0), (33.0, 41.0), (22.0, 46.0), (12.0, 46.5), (4.0, 43.0), (1.0, 36.0)],
             lift=0.0090, rise=(47.0, 30.0)),
    ],
}


def poly_sdf2(Q, V):
    """V10: the signed distance (negative inside) from the points Q (n, 2) to the closed polygon V (m, 2)."""
    Q = np.asarray(Q, float)
    V = np.asarray(V, float)
    d = np.full(len(Q), np.inf)
    inside = np.zeros(len(Q), bool)
    for i in range(len(V)):
        a, b = V[i - 1], V[i]
        e = b - a
        w = Q - a
        t = np.clip((w @ e) / float(e @ e), 0.0, 1.0)
        d = np.minimum(d, np.hypot(w[:, 0] - e[0] * t, w[:, 1] - e[1] * t))
        c1 = Q[:, 1] >= a[1]
        c2 = Q[:, 1] < b[1]
        c3 = e[0] * w[:, 1] > e[1] * w[:, 0]
        flip = (c1 & c2 & c3) | (~c1 & ~c2 & ~c3)
        inside ^= flip
    return np.where(inside, -d, d)


def plate_lift(P):
    """V10: how far (m) the worn surface is lifted off the bone by the plates over the openings (EYE_PLATES):
    nothing outside a plate's outline (its sides broken off sharp), rising from its top to all of it toward
    its lower edge, a little uneven; at the face only (not on through the head)."""
    out = np.zeros(len(P))
    w = P[:, 1] - face_y(P[:, 2], P[:, 0])
    m = (w < 0.090) & (w > -0.030)                 # (the bone over the openings stands 1-4.5 cm behind the face's front)
    if not m.any():
        return out
    Q = P[m]
    lift = np.zeros(len(Q))
    for sx, plates in EYE_PLATES.items():
        cx, cz = OPEN_C[sx]
        uv = np.stack([sx * (Q[:, 0] - cx) / TURN[sx][0], Q[:, 2] - cz], 1) * 1000.0     # V10: as drawn (TURN)
        for pl in plates:
            d2 = poly_sdf2(uv, pl["poly"])
            g = S.sstep(0.8, -0.8, d2) * S.sstep(pl["rise"][0], pl["rise"][1], uv[:, 1])
            lift = np.maximum(lift, pl["lift"] * g * (1.0 + 0.25 * S.fbm(Q, 30.0, 2, seed=611 + sx)))
    out[m] = lift * S.sstep(0.090, 0.075, w[m])
    return out


def mouth_cavity(P):
    """Inside the upper jaw: the palate, vaulting up behind the teeth, closed behind."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    inside = np.maximum(UPA.inside(x, y, 0.014), (UPA.yf + 0.034) - y)     # solid bone behind the front teeth
    palate = UPA.zat(y) + 0.006 + 0.040 * S.sstep(-0.20, -0.08, y) - 0.012 * S.sstep(-0.04, 0.03, y)
    return np.maximum(np.maximum(inside, z - palate), y - 0.030)


def plate_edge(s, E, sg):
    """V15: a jaw's plated edge broken into straight pieces at different heights (XP['upper_edge'] or
    ['lower_edge']): each piece E['seg'] long along the jaw and a little tilted, meeting the next in a sharp
    step, with a fine jag and, here and there, a shard hanging from it (upper) or rising (lower).  Returns
    its height (m) over the roots' line, + up (sg: -1 the upper jaw, +1 the lower)."""
    rng = np.random.default_rng(E["seed"])
    lo, hi = E["range"]
    n = 90
    b = -0.10 + np.concatenate([[0.0], np.cumsum(rng.uniform(E["seg"][0], E["seg"][1], n))])
    h = rng.uniform(lo, hi, n + 1)
    t = rng.normal(0.0, E.get("tilt", 0.12), n + 1)
    i = np.clip(np.searchsorted(b, s, side="right") - 1, 0, n - 2)
    a0, a1 = b[i], b[i + 1]
    piece = lambda j: h[j] + t[j] * (s - 0.5 * (b[j] + b[j + 1]))
    hh = piece(i)
    soft = E.get("soft", 0.0015)
    wl = 0.5 * S.sstep(soft, 0.0, s - a0)
    wr = 0.5 * S.sstep(soft, 0.0, a1 - s)
    out = E["up"] + hh + wl * (piece(np.maximum(i - 1, 0)) - hh) + wr * (piece(i + 1) - hh)
    for c0, c1, rise, st in E.get("breaks", ()):        # V15: a stretch broken away higher, in steps at its ends
        a = S.sstep(c0 - st, c0, s) * S.sstep(c1 + st, c1, s)
        stairs = np.where(s < 0.5 * (c0 + c1), S.sstep(c0 - st, c0 - 0.6 * st, s), S.sstep(c1 + st, c1 + 0.6 * st, s))
        out = out + rise * (0.55 * stairs + 0.45 * a)
    out = out + 0.0018 * S.vnoise(np.stack([s * 55.0, np.full(len(s), 3.1 + sg), np.zeros(len(s))], 1), E["seed"] + 3)
    sh = C.shards(s, E.get("shard", 0.010), scale=36.0, seed=E["seed"] + 5, short=0.5, fine=0.25)
    keep = S.sstep(0.30, 0.55, S.vnoise(np.stack([s * 9.0, np.full(len(s), 7.7 + sg), np.zeros(len(s))], 1), E["seed"] + 7))
    return out + sg * sh * keep


def upper_lip(P):
    """Plating hanging over the upper teeth's roots: a sheet just outside the dental arch, from the
    muzzle down past the gum to a torn edge of shards (torn back to the gum in places).  V8: torn
    back further over longer stretches and hanging in longer shards elsewhere, so the teeth come out of
    the dark under it at different heights, not from under one level edge."""
    out = np.full(len(P), 1.0)
    m = (P[:, 2] > GUM_UP_Z - 0.060) & (P[:, 2] < GUM_UP_Z + 0.050) & (P[:, 1] < 0.010)
    if not m.any():
        return out
    x, y, z = P[m, 0], P[m, 1], P[m, 2]
    zg = UPA.zat(np.minimum(y, 0.0), x)
    s = arch_s(UPA, x, y)
    flare = 0.0 if XP["upper_edge"] is None else 0.15 * np.maximum(zg - z, 0.0)   # V15: flaring out a little over the teeth below the gum
    shell = np.abs(arch_inside(UPA, x, y, -0.0175 - flare) + 0.0015 * S.fbm(P[m], 30.0, 2, seed=405)) - 0.0034
    if XP["upper_edge"] is not None:
        # V15: a plate, not a sheet.  Over the teeth it hangs 9 mm thick; from just above the gum it is solid
        # back past the teeth's line into the upper jaw's bone, its front leaning back going up (1 cm in 2) into
        # the face.  (The thin sheet stood 1-2 cm in front of the face worn back above it, and the wear cut it
        # loose along the gum: a strip hanging in front of the teeth, the teeth showing over it.)
        lb = 0.5 * np.maximum(z - zg + 0.004, 0.0)
        f = -0.0175 - flare - 0.0045 + lb                                  # (insets: its front, its back)
        b = -0.0175 - flare + 0.0045 + 0.0255 * S.sstep(zg - 0.006, zg - 0.001, z)
        shell = np.abs(arch_inside(UPA, x, y, 0.5 * (f + b)) + 0.0015 * S.fbm(P[m], 30.0, 2, seed=405)) - 0.5 * (b - f)
    hang = C.shards(s, 0.026, scale=34.0, seed=401, short=0.30, fine=0.25)       # (V9: up to 2.6 cm; V8: 4.4)
    patch = S.fbm(np.stack([s * 7.0, np.full(len(s), 4.1), np.zeros(len(s))], 1), 1.0, 2, seed=403)
    hang = hang * (0.35 + 0.65 * S.sstep(-0.30, 0.15, patch))        # ragged everywhere, torn back or long in places
    edge = zg + 0.004 - hang + 0.004 * S.vnoise(np.stack([s * 40.0, np.full(len(s), 1.7), np.zeros(len(s))], 1), 409)
    if XP["upper_edge"] is not None:                                   # V15: broken plates, not shards
        edge = zg + plate_edge(s, XP["upper_edge"], -1.0)
    top = zg + 0.024 + 0.014 * S.fbm(np.stack([s * 9.0, np.full(len(s), 6.7), np.zeros(len(s))], 1), 1.0, 2, seed=407)
    d = np.maximum(S.smax(shell, edge - z, 0.0015), z - top)              # (V8: its edge rounded a little)
    out[m] = np.maximum(d, y - 0.000)
    return out


# V7: nothing stands over the eyes.  V6's upper face - one rounded mass of bone across both sockets,
# out to the face's front - and V5's bars down each socket's outer side are gone (with the sockets cut
# under it, what was left of the mass read as a brow ridge, and the bars as posts framing the eyes, a
# mask).  Over each opening the forehead runs on down to it as it is, a little back from the face's
# front, and the openings' tops reach up into it.  Beside each opening is the side of the face
# (ORBIT_SIDE): a broad mass, its front the face's front at the middle of the opening's height, curving
# back above into the forehead and below into the cheekbone and round into the temple - the opening's
# outer side, not a bar.  (centre: across, behind the face's front, height (m); half-sizes (m); the
# superellipsoid's power; the blend)
ORBIT_SIDE = dict(c=(0.130, 0.048, -0.008), r=(0.044, 0.054, 0.060), p=2.2, k=0.026)
# V7: the bridge's bone runs on up out of the bridge, leaning back, into the forehead (V6's stopped at
# the sockets' tops, which left a knob there): (its top's height and depth behind the face's front (m))
BRIDGE_UP = (0.085, 0.022)
# V7: on the creature's left, a bar of bone along the opening's upper outer edge, from the forehead down
# to the side of the face, a little out from the opening: the concept-front has one there, lit, between
# the opening and the hole beside it (forehead hole B); without it the forehead and the side of the face
# met in a dark crease there that ran into the opening.  (side; the angles round the opening it runs
# between (degrees: 0 = outward, 90 = up); how far out (share of the opening's radius); its radius and
# how far behind the face's front its axis lies (m) - it is worn back 2-3 cm, as the bone round it is)
ORBIT_BAR = dict(sx=1, at=(72.0, 12.0), out=1.38, r=0.016, back=0.000)


def orbit_sides(P):
    """V7: the side of the face beside each opening (ORBIT_SIDE)."""
    D = None
    c = ORBIT_SIDE["c"]
    for sx in (-1, 1):
        d = H3.superellipsoid(P, (sx * c[0], float(face_y(c[2], c[0])) + c[1], c[2]), ORBIT_SIDE["r"], ORBIT_SIDE["p"])
        D = d if D is None else np.minimum(D, d)
    b, ends = ORBIT_BAR, []                               # ... and the bar on the left (ORBIT_BAR)
    cx, cz = OPEN_C[b["sx"]]                              # V10: with its opening (TURN)
    for a in b["at"]:
        th = math.radians(a)
        R = float(outline_r(b["sx"], th)) * b["out"]
        x, z = cx + b["sx"] * R * math.cos(th), cz + R * math.sin(th)
        ends.append((x, float(face_y(z, x)) + b["back"], z))
    D = np.minimum(D, S.capsule(P, ends[0], ends[1], b["r"]))
    return D + 0.0030 * S.fbm(P, 16.0, 2, seed=103)


# V6: above the sockets the face's front leans back further and further going up (LEAN: from the
# sockets' top, by A * (height above it)^2 m; across the face, fading out at the temples), so the bone
# over the sockets curves on back into the forehead - one surface, no flat band standing out under
# it, no ridge.  It stops where it meets the forehead (zf), which it leaves as it is.
LEAN = dict(z0=0.021, A=XP["lean_A"], zf=(0.078, 0.095), x0=0.120, x1=0.170)


def lean(z, x):
    z = np.asarray(z, float)
    dz = np.clip(z - LEAN["z0"], 0.0, None)
    return (LEAN["A"] * dz * dz * S.sstep(LEAN["zf"][1], LEAN["zf"][0], z)
            * S.sstep(LEAN["x1"], LEAN["x0"], np.abs(np.asarray(x, float))))


def maxilla(P):
    """The upper jaw's bone along the dental arch: a U-shaped ridge from the face down into the gum,
    thick enough to hold the upper teeth's roots (its front 15 mm outside their line at the gum,
    leaning out as it rises into the face; 16 mm inside it), ending behind the last teeth, clear of
    the jaw's coronoid process.  The gum covers its lower edge.  (In front, skull_form trims it back
    to the face's line, so it runs up into the face rather than standing out under the sockets; the
    untrimmed volume is also where skull_field keeps the erosion shallow.)"""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    u = UPA.inside(x, y, 0.0)
    v = z - UPA.zat(np.minimum(y, 0.0), x)
    outer = 0.0150 + 0.12 * np.clip(v, 0.0, 0.05)
    edge = -0.007 + 0.004 * S.fbm(P, 40.0, 2, seed=417)          # its lower edge, ragged, inside the gum
    # V8: ... and broken into points hanging between and over the teeth's roots, up to 1.4 cm, so the
    # teeth come out of the bone at different heights, not under one level edge
    edge = edge + 0.005 - C.shards(arch_s(UPA, x, y), 0.010, scale=38.0, seed=431, short=0.35, fine=0.3)   # (V9: 1 cm)
    if XP["maxilla_up"]:                                                # V15: up inside the gum, so the gum shows
        edge = edge + XP["maxilla_up"]
    d = np.maximum(np.maximum(u - outer, -0.016 - u), np.maximum(edge - v, v - 0.055))
    return S.smax(d, y + 0.022, 0.010)


def skull_form(P):
    """The skull's mass before anything is carved out of it."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    D = vault(P)
    # the occiput: the back of the skull full and low, coming down over the top of the neck
    D = S.smin(D, S.ellipsoid(P, (0.0, 0.118, -0.064), (0.160, 0.130, 0.122)), 0.045)
    # the skull base: broad behind the mouth, down to the neck
    D = S.smin(D, S.rbox(P, (0.0, 0.105, -0.115), (0.132, 0.100, 0.060), 0.050), 0.040)
    # the temples, hollowed behind the sockets
    D = S.smax(D, -temple_hollows(P), 0.030)
    # the face: a rounded mass under the forehead holding the sockets and, under them, the upper jaw;
    # its sides curve back into the temples
    kz = 1.0 - 0.24 * S.sstep(-0.030, -0.100, z)
    fm = H3.superellipsoid(np.stack([x / kz, y, z], 1), (0.0, -0.180, -0.046), (0.152, 0.102, 0.064), 2.4) * kz
    D = S.smin(D, fm, 0.045)
    # the forehead sweeps up from the brow into the dome
    D = S.smin(D, S.ellipsoid(P, (0.0, -0.142, 0.050), (0.150, 0.076, 0.060)), 0.040)
    # V7: nothing over the eyes (V6's upper face and V5's outer bars are gone): the forehead runs down to
    # the openings as it is; beside each the side of the face
    D = S.smin(D, orbit_sides(P), ORBIT_SIDE["k"])
    # the bridge between the sockets, down into the upper jaw - V7: and up, leaning back, into the forehead
    D = S.smin(D, S.capsule(P, (0.0, float(face_y(0.030)) + 0.004, 0.030), (0.0, float(face_y(-0.066)) + 0.002, -0.066), 0.024), 0.016)
    D = S.smin(D, S.capsule(P, (0.0, float(face_y(0.030)) + 0.006, 0.030),
                            (0.0, float(face_y(BRIDGE_UP[0])) + BRIDGE_UP[1], BRIDGE_UP[0]), 0.020), 0.016)
    # the face's front: leaning back, curving back toward the sides
    D = S.smax(D, (face_y(z, x) - y - 0.002) * math.cos(math.radians(FACE["tilt"])), 0.030)
    # V6: ... and above the sockets curving back on into the forehead (lean; a tight blend, so it does
    # not round the surface back further than that)
    ln = lean(z, x)
    D = D + S.sstep(0.0, 0.002, ln) * (S.smax(D, (face_y(z, x) + ln - y - 0.002) * math.cos(math.radians(FACE["tilt"])), 0.008) - D)
    # under the cheekbones the face draws in to the upper jaw: the muzzle follows the dental arch
    lower = S.sstep(-0.036, -0.074, z) * S.sstep(-0.02, -0.10, y)
    margin = 0.020 + 0.050 * S.sstep(-0.084, -0.040, z)
    snout = arch_inside(UPA, x, y, -margin)
    D = S.smax(D, snout * 0.9 - 0.20 * (1.0 - lower), 0.014)
    # the alveolar bone round the upper teeth (the gum covers its edge)
    alv = S.smax(UPA.inside(x, y, -0.017), np.maximum(UPA.zat(y) - 0.002 - z, z - (UPA.zat(y) + 0.040)), 0.010)
    D = S.smin(D, S.smax(alv, y - 0.020, 0.010), 0.014)
    # underside: the gum line in front; behind the upper teeth the skull base, stepping down past the
    # hinge toward the neck; outside the jaw the face's lower edge runs up under the cheekbones
    bot = UPA.zat(np.minimum(y, 0.0)) + 0.002 - 0.040 * S.sstep(0.03, 0.12, y) - 0.035 * S.sstep(0.12, 0.22, y)
    bot = bot + 0.038 * S.sstep(0.100, 0.155, np.abs(x)) * S.sstep(0.06, -0.04, y)
    if XP["upper_edge"] is not None:      # V15: the face's lower edge over the teeth is the plates' broken edge
        ua = UPA.inside(x, y, 0.0)
        near = S.sstep(0.070, 0.040, ua) * S.sstep(-0.040, -0.020, ua) * S.sstep(0.000, -0.030, y)
        bot = bot + near * np.maximum(plate_edge(arch_s(UPA, x, y), XP["upper_edge"], -1.0) - 0.002, 0.0)
    D = S.smax(D, bot - z, 0.010)
    # the upper jaw's bone, down into the gum all along the arch (so the gum and the teeth are held
    # by bone, not hung under it)
    D = S.smin(D, maxilla(P), 0.012)
    # below the sockets nothing stands out in front of the face's front, which leans back: the jaw's
    # bone runs up into the face instead of making a shelf under the sockets
    ahead = (face_y(z, x) - y) * math.cos(math.radians(FACE["tilt"]))
    # (V5: the limit's top wanders up and down along the face instead of running straight across
    # under the sockets, which made a level ledge between the openings' lower edges)
    zl = 0.012 * S.fbm(np.stack([x * 22.0, np.full(len(P), 5.3), np.zeros(len(P))], 1), 1.0, 2, seed=423)
    lim = 0.004 + 0.003 * S.fbm(P, 30.0, 2, seed=421) + 0.5 * S.sstep(-0.040 + zl, -0.020 + zl, z)
    D = S.smax(D, ahead - lim, 0.008)
    # the plating hanging over the teeth's roots
    D = S.smin(D, upper_lip(P), 0.009)
    # the cheekbones and the arches stand out under the face's edge
    return S.smin(D, zygomatic(P), 0.014)


def skull_shape(P):
    """The skull's smooth form with the mouth cut out.  V5: the sockets are not cut here - skull_field
    cuts them into the worn surface, after the plating and the decay, with tight edges (V4 cut them
    here and rolled the bone round each opening down into it, a smooth rim that read as a frame)."""
    D = v4_tunnel_cut(P, skull_form(P))          # (deep in the head only: there the skull is V4's)
    return S.smax(D, -mouth_cavity(P), 0.008)


# ragged holes eaten into the skull: (a point near the surface, the outline's long axis, half-sizes,
# seed, depth scale)
CAVITY_SPECS = [
    ((-0.174, -0.080, 0.050), (0.0, 1.0, 0.15), 0.058, 0.042, 9, 1.15),     # right temple, behind the socket
    ((0.176, -0.076, 0.044), (0.0, 1.0, 0.05), 0.054, 0.040, 10, 1.15),     # left temple
    ((-0.094, -0.126, 0.128), (1.0, 0.0, 0.6), 0.060, 0.044, 1, 1.25),      # forehead, creature's right (V7: larger, deeper)
    ((0.129, -0.171, 0.079), (-0.28, 0.0, 1.0), 0.036, 0.025, 2, 1.2),      # forehead, creature's left (V7: down beside the opening)
    ((0.012, 0.000, 0.192), (1.0, 0.2, 0.0), 0.030, 0.024, 3, 0.8),         # the crown
    ((-0.152, 0.040, 0.118), (0.0, 1.0, 0.5), 0.046, 0.032, 4, 1.0),        # right side of the crown
    ((0.160, 0.090, 0.090), (0.0, 1.0, 0.4), 0.042, 0.032, 5, 1.0),         # left side, behind
    ((-0.040, 0.205, 0.100), (1.0, 0.0, 0.3), 0.044, 0.032, 6, 1.0),        # the back, high
    ((0.070, 0.238, -0.010), (0.0, 0.3, 1.0), 0.040, 0.030, 7, 0.9),        # the back, low
]
# V7: the two forehead holes as the concept-front's (A over the right eye, B beside the left one's upper
# outer corner): A larger and deeper; B moved down beside the opening, tall, leaning in at the top as
# the concept's does, with a bar of bone left between it and the opening.  A is on the top of the
# dome, which faces up: its outline is laid out on a plane turned this far (TEAR_FACE, by seed) toward
# the front, so from in front it is a hole, not a sliver.  Both are shaded dark inside (SHADE).
TEAR_FACE = {1: 0.6}
CAV_DEPTHS = (0.010, 0.030, 0.080)
CAV_TAUS = (0.0, 0.007, 0.016)
_CAVITIES = None


def cavities():
    global _CAVITIES
    if _CAVITIES is None:
        out = []
        for c, u, a, b, sd, dk in CAVITY_SPECS:
            p, n = H3.on_surface(skull_form, c)
            if sd in TEAR_FACE:
                k = TEAR_FACE[sd]
                n = (1.0 - k) * np.asarray(n, float) + k * np.array([0.0, -1.0, 0.0])
                n = n / np.linalg.norm(n)
            t = C.Tear(p, n, u, a, b, jag=0.007, shards=0.012, seed=sd, reach=0.11 * dk, down=DOWN_H, wobble=0.32, p=2.4)
            t.depth_scale = dk
            out.append(t)
        _CAVITIES = out
    return _CAVITIES


def carve_holes(P, F, tears, depths, taus):
    """Each tear eats down into F in terraces: level k goes depths[k] (times the tear's scale) deep."""
    out = F
    for k, (dep, tau) in enumerate(zip(depths, taus)):
        T = None
        for t in tears:
            f = t.field(P, k) - tau
            f = np.minimum(f, F + dep * t.depth_scale)
            T = f if T is None else np.maximum(T, f)
        out = np.maximum(out, T)
    return out


def carve_cavities(P, F):
    return carve_holes(P, F, cavities(), CAV_DEPTHS, CAV_TAUS)


# V6: just above the sockets the plates are worn to more even depths, so their edges there are low
# steps rather than ledges: one deep plate under a shallow one ran a step across the face over both
# sockets, which read as a brow.  Elsewhere the plating is exactly V5's (ease = 0).
# (per layer: how far each plate's depth is drawn to the middle of the range, its tilt lessened, its
# raised rim lessened - the large plates' steps and rims nearly gone, as one of their edges runs a long
# line over each socket; the small plates' steps halved and their rims kept, so the bone over the eyes
# is plated and worn like the forehead it runs down from)
# V7: up to 12 cm above the eyes' middles (fading out by 16 cm) and out to 16.5 cm either side (20.5): V7's
# openings reach 2-3 cm higher than V6's sockets, and a large plate's lower edge ran across the forehead
# 3-4 cm over them - a straight step from temple to temple that read as a visor over the eyes - and
# out to 14 cm either side (18: the sides of the orbits keep their plates).  V10: the small plates' steps
# eased by a fifth, not halved, so the bone over and between the openings is broken plating, as the
# concept's is (the large plates' steps stay nearly gone: no line across the face, no brow)
EASE = dict(z=(0.000, 0.015, 0.120, 0.160), x=(0.140, 0.180), to=0.5, big=(0.9, 0.85, 0.85), small=(0.2, 0.2, 0.0))   # V10: small 0.2 (V6: 0.5)


def plate_ease(P):
    """0..1: how far the plates' depths are evened out (1 over the sockets, 0 from the forehead up)."""
    z = P[:, 2]
    e = S.sstep(EASE["z"][0], EASE["z"][1], z) * S.sstep(EASE["z"][3], EASE["z"][2], z)
    return e * S.sstep(EASE["x"][1], EASE["x"][0], np.abs(P[:, 0])) * face_zone(P)


def plates_eased(P, ease, scale=8.0, depth=0.010, seed=0, warp=0.024, tilt=0.05, rim=0.0022, layer="big"):
    """gs3_crust.plates, each plate's depth drawn toward the middle of the range by ease * k, its tilt and
    its raised rim lessened by ease * kt and ease * kr ((k, kt, kr) = EASE[layer]), so neighbours meet
    in low steps; where ease is 0 it is gs3_crust.plates exactly."""
    ek, ekt, ekr = EASE[layer]
    W = np.stack([S.fbm(P, 7.0, 2, seed=seed + 31), S.fbm(P, 7.0, 2, seed=seed + 32), S.fbm(P, 7.0, 2, seed=seed + 33)], 1)
    W = W + 0.40 * np.stack([S.fbm(P, 21.0, 2, seed=seed + 34), S.fbm(P, 21.0, 2, seed=seed + 35), S.fbm(P, 21.0, 2, seed=seed + 36)], 1)
    F1, F2, cid, D = C.cells_fp(P + warp * W, scale, seed=seed)
    k = (cid * 1e6).astype(np.int64)
    dv = np.stack([S.hash01(k, seed + 11), S.hash01(k, seed + 12), S.hash01(k, seed + 13)], 1) - 0.5
    dv /= np.maximum(np.linalg.norm(dv, axis=1, keepdims=True), 1e-6)
    e = 0.5 * (F2 - F1)
    c = np.where(ease > 0.0, cid + ease * ek * (EASE["to"] - cid), cid)
    return (depth * (0.12 + 0.88 * c) + tilt * (1.0 - ekt * ease) * (D * dv).sum(1)
            - rim * (1.0 - ekr * ease) * np.exp(-(e / 0.0045) ** 2))


def strata(P, F):
    """Layered, eroded plating: the outer bone in sheets a few millimetres thick whose edges are worn
    back unevenly, so the surface steps down in irregular terraces (strongest on the vault)."""
    n = S.fbm(P, 4.5, 3, seed=207) + 0.35 * S.fbm(P, 11.0, 2, seed=208)
    lv = (F + 0.016 * n) / 0.0065
    frac = lv - np.floor(lv)
    step = 0.0024 * S.sstep(0.55, 0.95, frac)
    return F + step * (0.5 + 0.5 * S.sstep(-0.10, 0.06, P[:, 2]))


# V7: the bone round and between the openings is pocked - shallow, bowl-shaped, ragged pits a
# centimetre or more across, eaten into the worn surface, all round each opening (fewer well below it)
# and thinning out up the forehead and down the cheeks, so the bone round the dark is broken and
# uneven (the concept-front's honeycomb) rather than smooth.  Near each rim they are smaller, and they
# stop short of the socket behind it (clear): where they broke into it they added lobes to the outline
# that the concept's openings do not have.  (cells per metre across the face; the share of cells
# holding one; radius (m); depth at most (m); out to this many times the openings' size, fading from
# the first; near the rim - from this share of the size out to this one - this share of their size;
# how close to a socket cavity a pit may come (m))
POCKS = dict(scale=24.0, share=0.75, r=(0.009, 0.020), cap=0.013, reach=(1.28, 1.95), near=(1.28, 1.60, 0.45),
             clear=0.006)


def pock_zone(P):
    """V7: 0..1 - where the pocks are: all round each opening, from its outline out to POCKS['reach']
    (fewer well below it), and between the two, at the face; smaller nearer the opening (near: from
    this share of the radius out to that one, from this share of their size).  (pocks keeps them clear
    of the socket behind the rim.)"""
    out = np.zeros(len(P))
    for sx in (-1, 1):
        rho, vn, _ = open_polar(P, sx)
        nr = POCKS["near"]
        size = nr[2] + (1.0 - nr[2]) * S.sstep(nr[0], nr[1], rho)
        out = np.maximum(out, S.sstep(POCKS["reach"][1], POCKS["reach"][0], rho) * S.sstep(-1.25, -0.55, vn) * size)
    return out * face_zone(P)


def cells_face(P, scale, seed=0, jitter=0.85):
    """V7: cellular noise across the face - in (x, z) only, so every cell's point is on the face, whatever
    the depth: (distance to the nearest point (m), a random number in [0, 1) for its cell)."""
    Q = np.stack([P[:, 0], P[:, 2]], 1) * scale
    i = np.floor(Q).astype(np.int64)
    f = Q - i
    F1 = np.full(len(Q), 1e9)
    cid = np.zeros(len(Q))
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            cx, cz = i[:, 0] + dx, i[:, 1] + dz
            hx = S._u01(S._hash(cx, cz, 0, seed))
            hz = S._u01(S._hash(cx, cz, 0, seed + 101))
            d2 = (dx + 0.5 + jitter * (hx - 0.5) - f[:, 0]) ** 2 + (dz + 0.5 + jitter * (hz - 0.5) - f[:, 1]) ** 2
            closer = d2 < F1
            F1 = np.where(closer, d2, F1)
            cid = np.where(closer, S._u01(S._hash(cx, cz, 0, seed + 303)), cid)
    return np.sqrt(F1) / scale, cid


def pocks(P, F, sd=None):
    """V7: the pocks (POCKS), as a field to take from F: in a share of the cells of a pattern across the
    face (cells_face), a bowl-shaped pit eaten into the worn surface, sized by pock_zone.  (A pattern in
    space, as gs3_crust.bites', put most cells' points away from the surface, so few pits opened.)

    sd: the distance to the socket cavities (sockets()); a pit stops POCKS['clear'] short of them.  Each
    cavity opens wider behind its rim than at it, so the bone round an opening is a thin shell over a
    hollow: a pit eaten through it opened a window into the socket, which read as a lobe on the
    opening's outline (one at each opening's upper inner corner) - the pits now break the bone round
    the openings without breaking through it."""
    out = np.ones(len(P))
    z = pock_zone(P)
    m = z > 0.06
    if not m.any():
        return out
    Q = P[m]
    F1, cid = cells_face(Q, POCKS["scale"], seed=171)
    r = POCKS["r"][0] + (POCKS["r"][1] - POCKS["r"][0]) * S.hash01((cid * 1e6).astype(np.int64), 172)
    r = r * (0.30 + 0.70 * S.sstep(0.06, 0.55, z[m])) * (1.0 + 0.50 * S.fbm(Q, 40.0, 2, seed=173))
    cap = POCKS["cap"] * (0.45 + 0.55 * cid / POCKS["share"])
    d = -F[m]                                                    # how far below the worn surface
    bowl = r * np.sqrt(np.clip(1.0 - (np.clip(d, 0.0, None) / cap) ** 2, 0.0, 1.0))
    chip = np.maximum(F1 - bowl, d - cap)
    if sd is not None:                                           # never within `clear` of a cavity
        chip = np.maximum(chip, POCKS["clear"] - sd[m])
    out[m] = np.where(cid < POCKS["share"], chip, 1.0)
    return out


# V6: each socket's rim is cut with a tight edge (k, m) except along its top, where it is rounded (k + top):
# the face over the eye rolls on down into the socket rather than ending in a sharp lip.  V7: along the
# top the rounding comes and goes (ragged: the share of `top` where the noise is low and high), so the
# forehead rolls down into the opening in places and is broken off short in others - an uneven, damaged
# edge, not one smooth roll
# (V7: rounded less - 5 mm, not 10 - and in places not at all, so it does not read as a smooth lid)
# V10: along the top only 1.5 mm, so the plates' edges are broken off sharp, not rolled
ROUND = dict(k=0.003, top=0.0015, ragged=(0.0, 1.0))


def rim_top(P):
    """V6: 0..1 - 1 along the upper part of each socket's rim, at the face (where ROUND['top'] applies)."""
    w = P[:, 1] - face_y(P[:, 2], P[:, 0])
    out = np.zeros(len(P))
    for sx in (-1, 1):
        rho, vn, _ = open_polar(P, sx)                  # V7: round each traced opening
        out = np.maximum(out, S.sstep(0.15, 0.65, vn) * S.sstep(1.45, 1.0, rho))
    lo, hi = ROUND["ragged"]
    return out * S.sstep(0.060, 0.035, w) * (lo + (hi - lo) * S.sstep(-0.25, 0.35, S.fbm(P, 22.0, 2, seed=141)))


def smax_k(a, b, k):
    """gs3_sdf.smax with a blend radius k (> 0) that may vary from point to point."""
    h = np.clip(0.5 + 0.5 * (a - b) / k, 0.0, 1.0)
    return b + (a - b) * h + k * h * (1.0 - h)


# V6: a core of bone along the bridge between the sockets, from just under the bone over the eyes down
# to the sockets' middles, so the bridge is worn about as deep as that bone.  The skull's mass there is
# thin - a rod down the middle of the face, its field shallow behind it - so the same wear cut 1-1.5 cm
# deeper than over the eyes: a hollow right under the bone over them which, in shadow and with the
# sockets either side, ran a dark band across the face and made that bone read as one long brow.  With
# the core the face over the eyes runs on down between them into the muzzle, worn like the rest.
# (the core's axis from z0 to z1 (m) at depth w behind the face, its radius, its width across as a
# share of that, and how smoothly it joins the skull)
BRIDGE = dict(z0=-0.004, z1=0.034, w=0.033, r=0.024, wide=1.25, k=0.010)


def bridge_core(P):
    """V6: the core of bone along the bridge (BRIDGE) - a rod, a little wider than deep."""
    Q = np.asarray(P, float) * np.array([1.0 / BRIDGE["wide"], 1.0, 1.0])
    a = (0.0, float(face_y(BRIDGE["z1"], 0.0)) + BRIDGE["w"], BRIDGE["z1"])
    b = (0.0, float(face_y(BRIDGE["z0"], 0.0)) + BRIDGE["w"], BRIDGE["z0"])
    return S.capsule(Q, a, b, BRIDGE["r"])


# V15: cracks through the face's plating (XP['fissures']): each a polyline on the face, seen from the front
# ((x, z) m, head frame), broken into short straight pieces that zig-zag (a crack, not a cut), wider where it
# leaves an opening (w: half-widths at its two ends, m), cut down from the worn surface to FISSURE_DEPTH
# (plus a little, unevenly), its walls and floor the burgundy fibre under the plating (skull_tags)
FISSURE_DEPTH = 0.009                  # (nominal: the worn field runs about half speed here, so cracks come out ~1.5-2 cm deep)
_FISS = {}


def _fissure_lines():
    if "lines" not in _FISS:
        lines = []
        for k, fs in enumerate(XP["fissures"]):
            rng = np.random.default_rng(fs.get("seed", 900 + k))
            pts = np.asarray(fs["pts"], float)
            out = [pts[0]]
            for a, b in zip(pts[:-1], pts[1:]):
                L = float(np.linalg.norm(b - a))
                n = max(2, int(L / fs.get("step", 0.007)))
                nrm = np.array([-(b - a)[1], (b - a)[0]]) / L
                for i in range(1, n + 1):
                    q = a + (b - a) * i / n
                    if i < n:
                        q = q + nrm * rng.uniform(-1.0, 1.0) * fs.get("zig", 0.0028)
                    out.append(q)
            P2 = np.array(out)
            seg = np.linalg.norm(np.diff(P2, axis=0), axis=1)
            t = np.concatenate([[0.0], np.cumsum(seg)])
            lines.append((P2, t / t[-1], fs))
        _FISS["lines"] = lines
    return _FISS["lines"]


def fissures(P, F):
    """V15: the cracks (XP['fissures']) as a field (negative inside): within each crack's width of its
    line, seen from the front, from the worn surface (F) down to its depth."""
    out = np.full(len(P), 1.0)
    w = P[:, 1] - face_y(P[:, 2], P[:, 0])
    m = (w > -0.05) & (w < 0.08)
    if not m.any():
        return out
    Q = P[m][:, [0, 2]]
    wl = -np.asarray(F)[m]
    best = np.full(len(Q), 1.0)
    for P2, tt, fs in _fissure_lines():
        a, b = P2[:-1], P2[1:]
        e = b - a
        ee = np.einsum("ij,ij->i", e, e)
        d2 = np.full(len(Q), np.inf)
        tq = np.zeros(len(Q))
        for i in range(len(a)):
            u = np.clip(((Q - a[i]) @ e[i]) / ee[i], 0.0, 1.0)
            di = np.hypot(Q[:, 0] - a[i, 0] - u * e[i, 0], Q[:, 1] - a[i, 1] - u * e[i, 1])
            take = di < d2
            d2 = np.where(take, di, d2)
            tq = np.where(take, tt[i] + u * (tt[i + 1] - tt[i]), tq)
        w0, w1 = fs["w"]
        hw = (w0 + (w1 - w0) * tq) * (1.0 + 0.25 * S.vnoise(np.stack([Q[:, 0] * 300.0, Q[:, 1] * 300.0, np.full(len(Q), 3.3)], 1), 907))
        dep = FISSURE_DEPTH * fs.get("depth", 1.0) * (1.0 - 0.45 * tq) * (1.0 + 0.3 * S.vnoise(np.stack([Q[:, 0] * 90.0, Q[:, 1] * 90.0, np.full(len(Q), 5.1)], 1), 911))
        f = S.smax(d2 - hw, wl - dep, 0.0012)
        best = np.minimum(best, f)
    out[m] = best
    return out


def _skull_field_raw(P, detail=1.0, parts=False):
    F0 = skull_shape(P)
    # V5: round the sockets the bone is gnarled - lumps and hollows a few centimetres across under the
    # plating - rather than smooth
    near, low = rim_zone(P)
    g = near > 0.0
    if g.any():
        Q = P[g]
        F0 = F0.copy()
        F0[g] += near[g] * (0.0060 * S.fbm(Q, 12.0, 3, seed=131) + 0.0030 * S.ridged(Q, 26.0, 2, seed=132) ** 2
                            + 0.0016 * S.fbm(Q, 45.0, 2, seed=133))
    # V6: ... and sunk toward each opening (recess), before the wear, so the slope is worn like the rest
    F0 = F0 + recess(P)
    # V6: the bridge between the sockets given a core, so it is worn no deeper than the bone over them
    F0 = S.smin(F0, bridge_core(P), BRIDGE["k"])
    # V7: the bone round the openings filled up to near the face's front (RIM_FILL), its wear held back
    rg = rim_ring(P)
    F0 = S.smin(F0, rim_fill(P, rg), RIM_FILL["k"])
    ease = plate_ease(P)
    F = F0 + plates_eased(P, ease, scale=7.0, depth=0.016, seed=921, warp=0.026, tilt=0.07, rim=0.0030) * S.sstep(-0.11, -0.06, P[:, 2])
    F = F + plates_eased(P, ease, scale=17.0, depth=0.005, seed=931, warp=0.012, tilt=0.03, rim=0.0014, layer="small")
    if detail > 0:
        F = strata(P, F)
        F = C.decay_bark(P, F, 11, amp=detail, size=0.80)
    # gentler on the upper jaw's bone (deeper, the plating would cut it off flat or eat it away from
    # the gum) and on the bone just above the gum: there the plating is made shallower, so it stays
    # plated and pitted.  V5: not on the sockets' lower rims, which are worn as deep as the rest (V4
    # kept them shallow, which left a smooth ledge under each opening; the sockets are now cut after
    # the wear, so it cannot open them into the mouth)
    # ... and the guard fades out going up the face, unevenly, rather than stopping at the bone's level
    # top edge, which left a straight ledge across the face between the sockets' lower halves
    # (at the face only: deeper, along the upper jaw's sides, the guard is V4's)
    zn = 0.010 * S.fbm(np.stack([P[:, 0] * 18.0, np.full(len(P), 7.7), np.zeros(len(P))], 1), 1.0, 2, seed=425)
    zfade = 1.0 - face_zone(P) * (1.0 - S.sstep(-0.024 + zn, -0.058 + zn, P[:, 2]))
    gm = S.sstep(0.006, -0.004, maxilla(P)) * zfade * (1.0 - 0.85 * low)
    gg = gum_guard(UPA, P, -1.0)
    # V5: on the sockets' outer rims the plating is made shallower too (V4 cut it off at 8 mm there,
    # which left the surface smooth wherever a plate went deeper).  V6: not over the sockets - there
    # the bone is worn like the forehead (shallower wear left a smooth band across the face).  V7: the
    # outer rims are the sides of the face (orbit_sides), guarded less (they are broad, not bars)
    guard = 0.4 * S.sstep(0.006, -0.008, orbit_sides(P))
    # ... and deep in the head, along the lines of V4's sockets, V4's own easing (v4_keep_deep)
    keep = v4_keep_deep(P)
    F = F0 + (1.0 - 0.6 * keep) * (1.0 - 0.45 * guard) * (1.0 - 0.55 * gm) * (1.0 - 0.25 * gg) * (1.0 - 0.4 * rg) * (F - F0)
    # ... and, at most, the sockets' outer rims are eaten about 2.8 cm deep (deeper plates would cut
    # them loose), V4's eased bone 8 mm, the upper jaw's bone 6 mm and the bone just above the gum 3 mm
    F = np.minimum(F, F0 + 0.014 + 0.034 * (1.0 - guard))
    F = np.minimum(F, F0 + 0.008 + 0.040 * (1.0 - keep))
    F = np.minimum(F, F0 + 0.006 + 0.050 * (1.0 - gm))
    F = np.minimum(F, F0 + 0.006 + 0.057 * (1.0 - gg))               # V8: 6 mm (V7: 3 mm, which left it smooth)
    F = np.minimum(F, F0 + RIM_FILL["wear"] + 0.050 * (1.0 - rg))      # V7: round the openings, 1.3 cm
    if XP["upper_edge"] is not None:
        # V15: the plating over the upper teeth is worn less (two thirds, at most 3.4 mm into its 9 mm), so where
        # it is brought down over the teeth it stays a plate; the wear above ate the thin sheet away below the gum.
        # (Above the gum the face's own wear is held to about 6 mm there - the guard on the upper jaw's bone - so
        # the plate is no smoother than V10's band over the teeth.)
        F = np.minimum(F, upper_lip(P) + np.clip(0.65 * (F - F0), 0.0, 0.0034))
    # V5: the sockets, cut into the worn surface with tight edges, so each rim is the worn outer bone
    # broken off - its points, layers and pits included
    # V10: the plates over the openings' tops lifted off the bone (EYE_PLATES), before the openings are cut
    F = F - plate_lift(P)
    sd = sockets(P, wl=-F)[0]
    Fs = smax_k(F, -sd, ROUND["k"] + ROUND["top"] * rim_top(P))
    # V7: the pocks over and between the openings, eaten into the worn surface after the openings are
    # cut (they are holes, not wear: so they break the openings' edges, and the crust's depth - below the
    # worn surface - darkens their floors)
    Fs = S.smax(Fs, -pocks(P, F, sd), 0.0015)
    if XP["fissures"]:                                  # V15: cracks through the face's plating
        Fs = S.smax(Fs, -fissures(P, F), 0.0010)
    Fc = carve_cavities(P, Fs)
    ball = H3.ball_field(P)
    D = np.minimum(Fc, ball)
    if parts:
        return dict(D=D, F=F, F0=F0, Fs=Fs, Fc=Fc, ball=ball)
    return D


def _skull_tags_raw(P, N):
    c = skull_field(P, parts=True)
    mat = np.full(len(P), C.CRUST, np.int32)
    depth = np.clip(-c["F"], 0, 0.08)
    depth0 = depth.copy()
    # the sockets' walls (cut below the worn surface): dark from the rim going in and black from about
    # 3 mm below the surface (2 mm on the floor), so the cavity is dark right from its edge (V6; V5 went
    # black at 1.5 cm, V4 at 3 cm)
    wl = np.clip(-c["F"], 0, None)
    sd, across, w = sockets(P, wl=wl)
    vn = np.where(P[:, 0] < 0.0, open_polar(P, -1)[1], open_polar(P, 1)[1])      # V7: each side's own opening
    low = S.sstep(-0.3, -0.9, vn)
    wall_in = (sd < 0.004) & (c["Fs"] > c["F"] + 0.0005)
    depth = np.where(wall_in, np.maximum(depth, 0.014 + 0.016 * S.sstep(0.0, 0.003 - 0.001 * low, wl)), depth)
    mat[wall_in & (wl > 0.003 - 0.001 * low)] = C.DARK
    # the bone round each opening is stained dark, unevenly, darkest at the opening - the slope down into
    # it (recess) included (no clean, lit frame).  V10: for about 1 cm out, give or take 1.2 cm (SHADE soot),
    # and mostly not over its top (V6 to V9: 2.6 cm, give or take 2.2, as much above as below)
    reach = SHADE["soot"][0] + SHADE["soot"][1] * S.fbm(P, 24.0, 3, seed=83)
    soot = np.clip(1.0 - (across - 0.006) / np.maximum(reach, 0.004), 0.0, 1.0) * (across >= 0.006)
    soot = soot * S.sstep(-0.012, 0.000, w) * S.sstep(0.060, 0.030, sd)
    soot = soot * (1.0 - SHADE["soot_top"] * S.sstep(0.15, 0.55, vn))          # V10: not over the top
    depth = np.maximum(depth, 0.030 * soot ** 0.9)
    # V7: ... and the bone under the openings, down to the plating over the teeth, is stained darker in
    # uneven streaks running down from them (the concept's face is dark from the eyes down to the teeth;
    # V6's bone there was a broad lit band)
    under_eyes = (S.sstep(-0.084, -0.068, P[:, 2]) * S.sstep(0.0, -0.4, vn) * S.sstep(0.140, 0.105, np.abs(P[:, 0]))
                  * S.sstep(-0.032, -0.016, w))
    streak = S.sstep(-0.35, 0.45, S.fbm(np.stack([P[:, 0] * 50.0, P[:, 2] * 6.0, P[:, 1] * 6.0], 1), 1.0, 2, seed=87))
    depth = np.maximum(depth, 0.026 * under_eyes * (0.60 + 0.40 * streak))
    # deep in the head, where V4's tunnels are kept (v4_tunnel_cut), V4's own marks for them: their
    # walls dark, the bone near them stained - exactly as gs4_head.skull_tags made them
    d4 = w >= V4_CUT_ZONE[0]
    if d4.any():
        Q, wq = P[d4], w[d4]
        sd4, ac4 = v4_tunnels(Q, wq)
        low4 = S.sstep(-0.3, -0.9, (Q[:, 2] - SOCK_V4["z"]) / SOCK_V4["hz"])
        win4 = (ac4 < 0.006) & (sd4 < 0.030) & (wq > 0.004 * (1.0 - low4))
        dq = np.where(win4, np.maximum(depth[d4], 0.003 + 0.026 * S.sstep(0.004 * (1.0 - low4), 0.030 - 0.014 * low4, wq)), depth[d4])
        soot4 = np.clip(1.0 - (ac4 - 0.006) / np.maximum(reach[d4], 0.004), 0.0, 1.0) * (ac4 >= 0.006)
        soot4 = soot4 * S.sstep(-0.012, 0.000, wq) * S.sstep(0.060, 0.030, sd4) * (1.0 - 0.5 * S.sstep(0.3, 1.1, (Q[:, 2] - SOCK_V4["z"]) / SOCK_V4["hz"]))
        depth[d4] = np.maximum(dq, 0.026 * soot4 ** 1.3)
        mq = mat[d4]
        mq[win4 & (wq > 0.030 - 0.012 * low4)] = C.DARK
        mat[d4] = mq
    inmouth = (mouth_cavity(P) < 0.004) & (P[:, 2] > UPA.zat(P[:, 1]) + 0.003) & (UPA.inside(P[:, 0], P[:, 1], 0.008) < 0)
    mat[inmouth] = MOUTH_MAT                     # V8: the palate black (gs10_materials: GS9_mouth)
    mat[(depth > 0.026) & (c["Fc"] > c["F"] + 0.002)] = C.DARK            # deep in the holes
    # V6: the sockets' walls from a little way in: matte black (GS7_socket; deep in the head, behind
    # the eyeballs, V4's marks stand)
    mat[wall_in & (wl > 0.007 - 0.002 * low) & (w < V4_CUT_ZONE[0])] = SOCKET_MAT
    # V7: whatever is seen inside an opening behind its rim - its walls, and any bone beyond them seen
    # through it - is matte black too: the openings are black right through, as the concept's are.
    # The crust there is taken to the same black first (shade, below), smoothly, so where these faces
    # begin nothing shows - no line of black faces across the bone
    mat[(across < -0.002) & (w > 0.006) & (w < V4_CUT_ZONE[0])] = SOCKET_MAT
    # ... as is any bone seen through the opening from the front, well inside its outline and 2 cm back
    # or more - the top of the cheekbone under the right one's lower outer side, the tunnel's far end
    # (not out at the back of the skull, where the openings' lines come out)
    rr, vr, _ = open_polar(P, -1)
    rl, vl, _ = open_polar(P, 1)
    rho_in = np.minimum(rr, rl)
    mat[(rho_in < 0.90) & (w > 0.020) & (w < SHADE["back"])] = SOCKET_MAT
    # ... and the dark of the walls' edges and of the deep places (GS3_dark: a dark brown with a little
    # sheen) is the sockets' black too anywhere within an opening's outline: it ran a dotted brown ring
    # round the black inside each opening, and lit the bone seen through its lower side brown
    mat[(mat == C.DARK) & (rho_in < 1.10) & (w > -0.010) & (w < SHADE["back"])] = SOCKET_MAT
    # the temples: the plating worn through to the dark fibre under it, deep in the hollows
    for sx in (-1, 1):
        cc = TEMPLE["c"]
        q = (P - np.array([sx * cc[0], cc[1], cc[2]])) / np.array(TEMPLE["r"])
        hollow = (np.einsum("ij,ij->i", q, q) < 1.15) & (sx * P[:, 0] > 0.130) & (depth > 0.004) & (mat == C.CRUST)
        mat[hollow & (depth > 0.010)] = C.TENDON
    mat[(c["ball"] < 0.002) & (c["ball"] < c["Fc"])] = C.TENDON
    if XP["fissures"]:                                  # V15: the cracks' walls and floors the burgundy under the plating
        fz = fissures(P, c["F"])
        cut = (fz < 0.0015) & (wl > 0.0015)
        mat[cut] = C.TENDON
        mat[cut & (wl > 0.0040 + 0.5 * FISSURE_DEPTH) ] = C.DARK
    E = XP["upper_edge"]
    if E is not None and E.get("breaks"):              # V15: where the plating over the teeth is broken away, the
        ua = UPA.inside(P[:, 0], P[:, 1], 0.0)          # bone and tissue it covered: the burgundy fibre
        sa = arch_s(UPA, P[:, 0], P[:, 1])
        zg = UPA.zat(np.minimum(P[:, 1], 0.0), P[:, 0])
        for c0, c1, rise, st in E["breaks"]:
            inb = ((sa > c0 - 0.4 * st) & (sa < c1 + 0.4 * st) & (ua > -0.025) & (ua < 0.030)
                   & (P[:, 2] > zg - 0.004) & (P[:, 2] < zg + E["up"] + rise - 0.008) & (mat == C.CRUST))
            mat[inb] = C.TENDON
    wall = C.wall_factor(skull_shape, P, N)
    wall[wall_in] = 0.0                     # V5: the sockets' cut walls are not pale torn edges
    wall[rho_in < 1.10] = 0.0               # V7: nor the openings' edges (a pale lip ran round each, dotted)
    # V7: 'shade' - how far GS7_skull_crust takes the crust to the sockets' black.  Per vertex, so the
    # dark comes on smoothly across the faces: each opening black inside its outline and fading out
    # round it - narrowly along its top, where the forehead is broken off at it, more widely round its
    # sides and below, unevenly, and more in the bone's pits and cracks than on its surface - the two
    # forehead holes dark inside, the bone under the eyes stained down to the teeth
    vno = np.where(rr < rl, vr, vl)
    e_out = np.maximum(SHADE["edge"][0] + SHADE["edge"][1] * S.sstep(0.35, -0.45, vno)
                       + SHADE["edge"][2] * S.fbm(P, 28.0, 2, seed=161), 0.0008)
    fade = S.sstep(e_out, 0.0, across)                                  # V10: by the cut's own edge (V7: rho)
    fade = np.maximum(S.sstep(0.0008, -0.0008, across),
                      fade * (SHADE["surface"] + (1.0 - SHADE["surface"]) * S.sstep(0.002, 0.010, depth0)))
    shade = fade * S.sstep(SHADE["back"], SHADE["back"] - 0.03, w)
    shade = np.maximum(shade, wall_in * S.sstep(0.001, 0.005, wl))      # anything cut into a socket, from 5 mm in
    shade = np.maximum(shade, SHADE["under"] * under_eyes * (0.55 + 0.45 * streak))
    for t in cavities():
        if t.seed in SHADE["tears"]:
            inside = S.sstep(-0.004, 0.004, t.field(P, 0))
            shade = np.maximum(shade, SHADE["tears"][t.seed] * inside * S.sstep(0.006, 0.030, depth0))
    shade = np.maximum(shade, SHADE["pocks"] * pock_zone(P) * S.sstep(0.002, 0.012, depth0))
    shade = np.maximum(shade, mouth_shade(P))                           # V8
    depth[mat != C.CRUST] = 0.0
    wall[mat != C.CRUST] = 0.0
    shade[mat != C.CRUST] = 0.0
    # ... except the sockets' black: a crust face beside it has some of its vertices tagged black, and
    # shaded 0 there it lightened toward them - a dotted ring of lit specks round the black inside each
    # opening.  1 there, it is as black as the faces beside it.
    shade[mat == SOCKET_MAT] = 1.0
    return dict(mat=mat.astype(np.float32), depth=depth.astype(np.float32), wall=wall.astype(np.float32),
                shade=np.clip(shade, 0.0, 1.0).astype(np.float32))


# V8: the bone round the upper teeth's roots - the jaw's edge and the plating hanging over them -
# stained dark: darkest at the gum, fading out 2-4 cm up it, unevenly, in streaks, so the teeth come
# out of the dark as the concept's do (V7's edge was a lit band of bone across the face over them, a
# lip).  Below the eyes only: nothing above 5.6 cm under the eye line changes.  (how far up it reaches
# over the gum line, least and most; how far out of the roots' line, full and gone; the most; the top)
MOUTH_SHADE = dict(reach=(0.030, 0.048), out=(0.030, 0.052), most=0.96, top=(-0.068, -0.056))


def mouth_shade(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    v = z - UPA.zat(np.minimum(y, 0.0), x)                              # height over the gum line
    u = UPA.inside(x, y, 0.0)                                           # + outside the roots' line
    r0, r1 = MOUTH_SHADE["reach"]
    reach = r0 + (r1 - r0) * S.sstep(-0.3, 0.6, S.fbm(np.stack([x * 40.0, z * 4.0, y * 4.0], 1), 1.0, 2, seed=471))
    streak = S.sstep(-0.35, 0.45, S.fbm(np.stack([x * 55.0, z * 5.0, y * 5.0], 1), 1.0, 2, seed=473))
    a = S.sstep(reach, 0.004, v) * (0.80 + 0.20 * streak)
    a = a * S.sstep(MOUTH_SHADE["out"][1], MOUTH_SHADE["out"][0], u) * S.sstep(MOUTH_SHADE["top"][1], MOUTH_SHADE["top"][0], z)
    return XP["mouth_shade"] * a                                        # (V15: XP; V10: MOUTH_SHADE['most'])


# V7: no mirroring.  V6 made the eye region mirror-symmetric (the creature's right the mirror image of
# its left); V7's openings are the concept's, each its own, and the bone round them is worn as it comes,
# side by side, as the concept's is.


def skull_field(P, detail=1.0, parts=False):
    """The skull's field (_skull_field_raw: V7 has no mirroring)."""
    return _skull_field_raw(np.asarray(P, float), detail, parts=parts)


def skull_tags(P, N):
    """The skull's tags (_skull_tags_raw)."""
    return _skull_tags_raw(np.asarray(P, float), np.asarray(N, float))


# ----------------------------------------------------------------------------- gums

def gum_guard(arch, P, sg):
    """1 in the bone along a jaw's edge, from the gum line to about 2 cm into the bone (0 elsewhere):
    where the plating and the decay may roughen the bone only a little.  sg: -1 upper jaw, +1 lower."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    u = arch.inside(x, y, 0.0)
    into = -sg * (z - arch.zat(np.minimum(y, 0.0), x))           # how far into the bone from the gum line
    return S.sstep(0.022, 0.010, into) * S.sstep(0.032, 0.016, u) * S.sstep(-0.034, -0.018, u) * S.sstep(0.0, -0.02, y)


def _round_cone(P, a, b, ra, rb):
    """Distance (approximate) to a cone with rounded ends, radius ra at a and rb at b."""
    ab = b - a
    t = np.clip(((P - a) @ ab) / float(ab @ ab), 0.0, 1.0)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1) - (ra + (rb - ra) * t)


def _axis_dist(P, a, d):
    """Distance from each point to the line through a along the unit vector d, and the point's
    position along it (m)."""
    q = P - a
    t = q @ d
    return np.linalg.norm(q - t[:, None] * d, axis=1), t


# V8: the gums.  (thickness across the jaw; how far the margin reaches toward the teeth's tips where
# it is whole, and where it has drawn back; the pocket round each tooth: its width beyond the tooth
# and its depth; how many strands of tissue hang from the upper gum's margin)
GUM = dict(thick=XP["gum"]["thick"], reach=XP["gum"]["reach"], reach_lower=XP["gum"]["reach_lower"], pocket=(0.0022, 0.0070), strands=9)   # (V15: XP)


def gum_band(arch, P, specs, sg, seed, strands=0, reach=None):
    """V8: a gum - not a fleshy roll but a thin, dark band of tissue along the jaw's edge over the
    bone's lip (it runs 1 cm up into the bone): its margin torn ragged and drawn back unevenly - long
    stretches where it has shrunk away up the roots, shreds hanging toward the teeth's tips in others
    - and sunk round each tooth, where it comes out, into a dark pocket a couple of millimetres wide
    (V7: a swollen sleeve wrapped each root), lumpy and stringy; a few strands of tissue hang from it.
    It runs round from just behind the last tooth on one side to the other.
    sg: -1 the upper gum (the teeth point down), +1 the lower; strands: how many hang from it;
    reach: GUM's by default (the lower gum's is shorter: it sits down in the jaw, behind its lip)."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    u = arch.inside(x, y, 0.0)                                      # + outside the roots' line, in plan
    i = np.clip(arch.tree.query(P, workers=4)[1], 0, len(arch.s) - 1)
    s = arch.s[i]
    zq = arch.zat(arch.P[i, 1], arch.P[i, 0]) + arch.zoff(s)       # the roots' line, as the teeth stand
    w = sg * (z - zq)                                               # + toward the teeth's tips
    nz = lambda f, k: S.vnoise(np.stack([s * f, s * 0 + seed + k, s * 0], 1), seed + k)
    recede = S.sstep(-0.10, 0.45, nz(8.0, 1)) * (0.6 + 0.4 * S.sstep(-0.3, 0.3, nz(23.0, 8)))
    rag = 0.0026 * nz(64.0, 4) + 0.0016 * nz(140.0, 5)              # the torn margin
    shreds = C.shards(s, 0.0090, scale=48.0, seed=seed + 6, short=0.5, fine=0.0) * S.sstep(0.05, 0.45, nz(13.0, 7))
    r0, r1 = GUM["reach"] if reach is None else reach
    reach = r0 + (r1 - r0) * recede + rag + shreds * (1.0 - 0.7 * recede)
    au = GUM["thick"] * (1.0 + 0.18 * nz(37.0, 2))
    du = np.abs(u - 0.0012) - au
    dw = np.maximum(-0.010 - w, w - reach)
    d = S.smax(du, dw, 0.0035)
    # a dark pocket round each tooth where it comes out: the gum sinks away from the tooth
    pw, pd = GUM["pocket"]
    for sp in specs:
        dd = np.array([0.0, 0.0, sg]) + sp["lean"] * sp["out"] + sp["tilt"] * sp["tang"]
        dd = dd / np.linalg.norm(dd)
        near = np.abs(P - sp["p"]).max(1) < 0.035
        if not near.any():
            continue
        r, t = _axis_dist(P[near], sp["p"], dd)
        hole = np.maximum(r - (sp.get("rmax", sp["r0"]) * 1.02 + pw), (-0.004 - t))      # from 4 mm above the roots' line down (V15: rmax)
        ring = w[near] > reach[near] - pd                               # only the last few mm of the margin
        cut = np.where(ring, hole, 1.0)
        d[near] = S.smax(d[near], -cut, 0.0012)
    d = d + 0.0014 * S.fbm(P, 55.0, 3, seed=seed + 9)              # lumpy
    d = d + 0.0008 * S.fbm(np.stack([s * 160.0, w * 18.0, u * 120.0], 1), 1.0, 2, seed=seed + 10)   # stringy, up and down
    # strands of tissue hanging from the margin between the teeth
    rng = np.random.default_rng(seed + 50)
    for _ in range(strands):
        p, n, t = arch.at(rng.uniform(0.18, 0.82) * arch.L)
        a = p + n * 0.003 + np.array([0.0, 0.0, sg * 0.004])
        b = a + np.array([0.0, 0.0, sg * rng.uniform(0.012, 0.026)]) + t * rng.normal(0.0, 0.004) + n * rng.normal(0.0, 0.003)
        d = S.smin(d, _round_cone(P, a, b, rng.uniform(0.0020, 0.0028), 0.0012), 0.0025)
    return S.smax(d, y + 0.028, 0.008)                              # it ends just behind the last teeth


def gum_upper_field(P):
    return gum_band(UPA, P, UPPER, -1.0, 3, GUM["strands"])


def gum_lower_field(P):
    return gum_band(LOA, P, LOWER, 1.0, 5, reach=GUM["reach_lower"])


def gum_tags(P):
    return dict(mat=np.full(len(P), C.GUM, np.float32))


# ----------------------------------------------------------------------------- mandible (closed)

LIP_LO = (0.0165, 0.0040, 0.006)     # V8: the lower lip's sheet: how far out of the roots' line, its half-thickness; its edge's base over the roots' line (m)


def lower_lip(P):
    """Plating rising round the lower teeth's roots: a sheet on the mandible's outer face, from well
    below the gum up past it to a torn edge whose shards point up - V8: torn back to the bone over
    longer stretches, so the teeth come out of the jaw at different heights; close round the teeth
    (3 mm out from the gum) and standing above the gum's margin, so the gum is down in a dark slot
    behind it, not a band round the teeth."""
    out = np.full(len(P), 1.0)
    m = (P[:, 2] > GUM_LO_Z - 0.080) & (P[:, 2] < GUM_LO_Z + 0.070) & (P[:, 1] < 0.020)
    if not m.any():
        return out
    x, y, z = P[m, 0], P[m, 1], P[m, 2]
    zg = LOA.zat(np.minimum(y, 0.0), x)
    s = arch_s(LOA, x, y)
    vee = MAND["v"] * S.sstep(-0.10, -0.21, y) * np.maximum(zg - z, 0.0)             # (the jaw's V, mandible_shape)
    shell = np.abs(arch_inside(LOA, x, y, -LIP_LO[0]) + vee + 0.0018 * S.fbm(P[m], 30.0, 2, seed=415)) - LIP_LO[1]
    rise = C.shards(s + 0.05, 0.016, scale=30.0, seed=411, short=0.45, fine=0.30)   # (V9: lower, V8: 28 mm)
    patch = S.fbm(np.stack([s * 7.0, np.full(len(s), 2.3), np.zeros(len(s))], 1), 1.0, 2, seed=413)
    rise = rise * (0.35 + 0.65 * S.sstep(-0.30, 0.15, patch))        # ragged everywhere, torn low or tall in places
    edge = zg + LIP_LO[2] + rise - 0.005 * S.vnoise(np.stack([s * 40.0, np.full(len(s), 2.9), np.zeros(len(s))], 1), 417)
    tear = S.sstep(0.20, 0.45, S.vnoise(np.stack([s * 14.0, np.full(len(s), 5.3), np.zeros(len(s))], 1), 419))
    edge = edge - 0.013 * tear                                         # torn down to the gum in a few places
    if XP["lower_edge"] is not None:                                   # V15: broken plates, not shards
        edge = zg + plate_edge(s, XP["lower_edge"], 1.0)
    d = np.maximum(S.smax(shell, z - edge, 0.0015), (zg - 0.060) - z)
    out[m] = np.maximum(d, y - 0.012)
    return out


# shallow eroded pits in the mandible's outer face (it is 2-3 cm thick, so they never go through)
MAND_CAVITY_SPECS = [       # V9: the chin's pit smaller and off its middle, V8's pit under the chin gone
    ((-0.040, -0.258, -0.262), (1.0, 0.0, 0.5), 0.022, 0.015, 21, 0.8),     # the chin, creature's right
    ((0.066, -0.150, -0.250), (0.0, 1.0, 0.25), 0.034, 0.017, 22, 1.0),     # the left side
    ((-0.068, -0.096, -0.240), (0.0, 1.0, -0.2), 0.030, 0.015, 23, 0.9),    # the right side, further back
]
MAND_DEPTHS = (0.004, 0.009, 0.015)
MAND_TAUS = (0.0, 0.006, 0.012)
_MCAV = None


def mandible_cavities():
    global _MCAV
    if _MCAV is None:
        out = []
        for c, u, a, b, sd, dk in MAND_CAVITY_SPECS:
            p, n = H3.on_surface(mandible_shape, c)
            t = C.Tear(p, n, u, a, b, jag=0.006, shards=0.009, seed=sd, reach=0.05 * dk, down=DOWN_H, wobble=0.32, p=2.4)
            t.depth_scale = dk
            out.append(t)
        _MCAV = out
    return _MCAV


# V8: the lower jaw's form.  (the bar's depth at the back, more at the front, and more again down the
# chin's middle; the bar's thickness; the chin; the keel under it; the gonial angles' hooks)
# V9: V7's construction - its depth (58 mm at the back, 78 at the chin), its thickness, its chin (a
# solid block, here a little rounder, with V7's ridge along its lower edge, a little shorter: no keel,
# no point); the gonial angle fuller than V8's, a little forward of and above V7's (at 48 degrees from
# closed, V7's place sank 4 mm into the neck), its hook small; the V narrowing downward mostly gone.  (V8's narrow point on a keel, with its deep plating and a cavity under it, left the
# chin a rim with ragged crust hanging under it.)  chin: (centre offset), (half-extents), rounding;
# ridge: half-length, height under the gum, radius
MAND = dict(depth=(0.058, 0.018, 0.004), thick=(0.0160, 0.0040), chin=XP["chin"],      # (V15: XP)
            ridge=(0.028, -0.078, 0.011),
            angle=(0.015, 0.000, -0.035, (0.017, 0.024, 0.021)), hook=(0.003, -0.006, -0.012, 0.0060), v=0.16, round=XP["mand_round"])


def mandible_shape(P):
    """V9: a substantial bony U (the lower arch's, MAND): a bar under the teeth, about 80 mm deep at
    the chin and 58 at the back (V7's), its outer face swelling a little under the gum; the chin
    V7's solid block, a little rounder, with a ridge along its lower edge; each side a gonial angle, a
    broad ramus rising from it to the condyle at the hinge (unchanged) and a coronoid blade in front
    of it; a floor across the inside, low, so the jaw is deep.  (V8's: a long, narrow U narrowing to
    a point on a keel, 96 mm deep down the chin's middle.)"""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    front = S.sstep(-0.10, -0.21, y)
    zl = LOA.zat(np.minimum(y, 0.0), x)
    rad = LOA.inside(x, y, 0.0) + MAND["v"] * front * np.maximum(zl - z, 0.0)     # at the front narrowing downward: a V
    keel = np.exp(-(x / 0.034) ** 2) * front
    Hh = MAND["depth"][0] + MAND["depth"][1] * front + MAND["depth"][2] * keel
    bulge = 0.006 * S.sstep(zl - 0.008, zl - 0.030, z) * S.sstep(zl - Hh - 0.004, zl - Hh + 0.026, z)
    th = MAND["thick"][0] + MAND["thick"][1] * front
    top = 0.007 + 0.004 * S.fbm(P, 40.0, 2, seed=419)  # its top runs up into the gum, ragged
    Hb = Hh + 0.002 + top
    body = S.rrect2(rad - (-0.002 + 0.5 * bulge), z - (zl + top - 0.5 * Hb), th + 0.5 * bulge, 0.5 * Hb, MAND["round"])   # (V9: rounder, V8: 6 mm)
    body = S.smax(body, y - 0.030 + 0.6 * np.maximum((zl - 0.030) - z, 0.0), 0.020)   # its back end sloping forward below
    zf = float(LOA.zat(LOA.yf))
    (cx, cy, cz), half, cr = MAND["chin"]
    D = S.smin(body, S.rbox(P, (cx, LOA.yf + cy, zf + cz), half, cr), 0.018)          # the chin (V7's block, rounder)
    hl, hz, hr = MAND["ridge"]
    D = S.smin(D, S.capsule(P, (-hl, LOA.yf + 0.006, zf + hz), (hl, LOA.yf + 0.006, zf + hz), hr), 0.012)   # its lower edge
    zb = float(LOA.zat(0.0))
    hx, hy, hz, hr = MAND["hook"]
    ax, ay, az, ar = MAND["angle"]
    for sx in (-1, 1):
        # the gonial angle, well forward of the hinge and not far below the gum (as the jaw opens it
        # swings back toward the neck: at 52 degrees from closed V8's first one, further back and
        # lower, sank 2 cm into it), hooked down
        ang = (sx * (LOA.A + ax), ay, zb + az)
        D = S.smin(D, S.ellipsoid(P, ang, ar), 0.014)
        D = S.smin(D, S.capsule(P, ang, (ang[0] + sx * hx, ang[1] + hy, ang[2] + hz), hr), 0.010)
        D = S.smin(D, H3.bar(P, ang, (sx * (CONDYLE_X - 0.004), HINGE[1] - 0.004, HINGE[2] - 0.012),
                             (0.036, 0.0135), (0.024, 0.0115), 0.006, (1, 0, 0)), 0.016)       # the ramus (V9: V7's, broader)
        D = S.smin(D, H3.bar(P, (sx * (LOA.A + 0.020), 0.010, zb - 0.006), (sx * 0.104, -0.008, HINGE[2] + 0.024),
                             (0.015, 0.0065), (0.007, 0.005), 0.004, (1, 0, 0)), 0.010)        # the coronoid
        cond = S.cylinder(P, (sx * (CONDYLE_X - 0.018), HINGE[1], HINGE[2]), (sx * (CONDYLE_X + 0.016), HINGE[1], HINGE[2]), 0.015, 0.006)
        D = S.smin(D, cond, 0.010)
        neck = S.capsule(P, (sx * (CONDYLE_X - 0.006), HINGE[1] - 0.012, HINGE[2] - 0.034), (sx * CONDYLE_X, HINGE[1], HINGE[2]), 0.011)
        D = S.smin(D, neck, 0.010)                                                            # the condyle's neck
    inside = LOA.inside(x, y, 0.008)
    floor = np.maximum(inside, np.abs(z - (zl - 0.050)) - 0.005)
    floor = np.maximum(floor, y - 0.014)
    D = S.smin(D, floor, 0.010)
    return S.smin(D, lower_lip(P), 0.006)


def mandible_field(P, detail=1.0, parts=False):
    """V9: V7's plating, strata, decay and pits, so the jaw reads as one solid bone.  (V8 laid large,
    tilted plates over V7's; with them, the decay and a pit under the chin they ate the chin's lower
    half away, and the jaw read as a rim with crust hanging under it.)"""
    F0 = mandible_shape(P)
    F = F0 + C.plates(P, scale=10.0, depth=0.011, seed=951, warp=0.020, tilt=0.05, rim=0.0022)
    F = F + C.plates(P, scale=22.0, depth=0.004, seed=953, warp=0.010, tilt=0.03, rim=0.0012)
    if detail > 0:
        F = strata(P, F)
        F = C.decay_bark(P, F, 23, amp=0.85 * detail, size=0.80)
    # the ramus and the condyle (behind the cheek walls) roughened only lightly: they carry the hinge;
    # the bone under the gum plated shallowly and eaten at most 3 mm, so it stays joined to the gum
    gg = gum_guard(LOA, P, 1.0)
    F = F0 + (1.0 - 0.6 * S.sstep(-0.040, 0.000, P[:, 1]) - 0.3 * S.sstep(0.010, 0.030, P[:, 1])) * (1.0 - 0.75 * gg) * (F - F0)
    F = np.minimum(F, F0 + 0.003 + 0.060 * (1.0 - gg))                          # (V7's guard)
    Fc = carve_holes(P, F, mandible_cavities(), MAND_DEPTHS, MAND_TAUS)
    if parts:
        return dict(D=Fc, F=F, F0=F0, Fc=Fc)
    return Fc


def mandible_tags(P, N):
    c = mandible_field(P, parts=True)
    mat = np.full(len(P), C.CRUST, np.int32)
    depth = np.clip(-c["F"], 0, 0.05)
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    zl = LOA.zat(np.minimum(y, 0.0), x)
    # V8: 'shade' (gs10_build gives the jaw GS7_skull_crust, which takes the crust to black by it, as on
    # the skull): per vertex, so the dark comes on smoothly - tagging whole triangles black ran a
    # sawtooth of lit crust along the lip's edge.  The jaw's floor and the inside of its walls black,
    # and the lip's inner face, down to the gum
    u = LOA.inside(x, y, 0.0)
    floor = (S.sstep(0.0, -0.004, LOA.inside(x, y, 0.004)) * S.sstep(zl - 0.066, zl - 0.058, z)
             * S.sstep(zl - 0.002, zl - 0.008, z))
    lip_in = LIP_LO[0] - LIP_LO[1]                                          # the lip's inner face
    lip = (S.sstep(lip_in + 0.0032, lip_in + 0.0006, u) * S.sstep(0.004, 0.007, u)
           * S.sstep(zl - 0.004, zl + 0.002, z) * S.sstep(0.016, 0.010, y))
    shade = np.maximum(floor, lip)
    # ... and the condyle and the ramus's top, at the hinge behind the cheek walls, in shadow (the
    # condyle stood out of the dark there in the side view, a pale knob)
    hinge = S.sstep(0.085, 0.100, np.abs(x)) * S.sstep(0.000, 0.020, y) * S.sstep(-0.200, -0.170, z)
    shade = np.maximum(shade, 0.80 * hinge)
    mat[(depth > 0.011) & (c["Fc"] > c["F"] + 0.002)] = C.DARK           # the bottoms of the pits
    wall = C.wall_factor(mandible_shape, P, N)
    # V8: the ramus and the condyle, behind the cheek walls, in shadow - not a pale knob at the hinge
    back = S.sstep(-0.012, 0.010, y) * S.sstep(LOA.A + 0.008, LOA.A + 0.022, np.abs(x))
    depth = np.maximum(depth, 0.024 * back)
    wall = wall * (1.0 - back)
    depth[mat != C.CRUST] = 0.0
    wall[mat != C.CRUST] = 0.0
    shade[mat != C.CRUST] = 0.0
    return dict(mat=mat.astype(np.float32), depth=depth.astype(np.float32), wall=wall.astype(np.float32),
                shade=np.clip(shade, 0.0, 1.0).astype(np.float32))


def tongue_field(P):
    """V8: a thin tongue lying low in the jaw's floor, mostly out of sight (V7's lay high and caught
    the light, a pale shape inside the open mouth)."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    zl = LOA.zat(np.clip(y, LOA.yf, 0.0), x)
    D = H3.superellipsoid(np.stack([x, y, z - (zl + 0.012)], 1), (0.0, -0.080, -0.060), (0.034, 0.108, 0.012), 2.4)
    D = D + 0.003 * np.exp(-(x / 0.006) ** 2) * S.sstep(-0.19, -0.12, y)
    D = D + 0.0015 * S.fbm(P, 40.0, 2, seed=171)
    return D


def tongue_tags(P):
    return dict(mat=np.full(len(P), C.GUM, np.float32))


# ----------------------------------------------------------------------------- teeth (V8)

SINK = 0.014        # V8: how far each tooth runs up into the gum and the bone (V7: 8 mm)


# V9: the teeth's layout (tooth_specs).  For each jaw: how far along each side from the middle the teeth
# run (m); the spacing between neighbours' axes along the jaw at the middle and how much it grows toward
# the back (m), and the least clear gap between their roots (m); the length's profile (m: at the
# middle, its fall to the back, the corners' bump: height, where, width) and scatter; the root's
# radius (m: at the middle, its fall to the back) and scatter; the fangs, placed (side, index from the
# middle: -1 the creature's right) and how much longer; how many are snapped, from how far back (a
# share of the reach: the front teeth stay whole)
TEETH = {"upper": dict(reach=0.240, space=(0.0260, 0.0300), gap=0.0075, L=(0.074, 0.030, 0.010, 0.32, 0.12), Ls=0.15,
                       r=(0.0078, 0.0012), rs=(0.82, 1.24), fangs={(-1, 1): 1.32, (1, 2): 1.28}, cap=0.112, snapped=(2, 0.40)),
         "lower": dict(reach=0.205, space=(0.0310, 0.0300), gap=0.0090, L=(0.046, 0.010, 0.022, 0.36, 0.13), Ls=0.14,
                       r=(0.0084, 0.0012), rs=(0.84, 1.20), fangs={(1, 2): 1.24}, cap=0.080, snapped=(1, 0.30))}


def tooth_specs(arch, which, seed):
    """V9: fewer teeth, placed deliberately (TEETH): each side of each jaw laid down on its own from
    the middle to the back - so neither side is the other's mirror image and the middle pair is not
    centred - with the spacing between them varying a little and growing toward the back, but never
    closer than a clear gap between their roots, so each tooth's silhouette reads (V8's crowded the
    front, some touching or overlapping).  Lengths follow each jaw's profile with a modest scatter
    (upper: long at the front and the corners, shorter along the sides; lower: shorter at the front,
    longest at the corners), with a fang or two at chosen places, one or two snapped and a few worn
    blunt; each tooth's thickness, lean (out of the jaw or into it), splay along it, curve and twist
    its own, the angles varying only slightly."""
    rng = np.random.default_rng(seed)
    up = which == "upper"
    T = TEETH[which]
    mid = 0.5 * arch.L
    out = []
    d0r = rng.uniform(0.005, 0.009)
    for sx in (-1, 1):
        k = 0
        d = d0r if sx < 0 else T["space"][0] - d0r + rng.uniform(-0.002, 0.003)
        prev = None
        while d < T["reach"]:
            f = d / T["reach"]
            p, nrm, tg = arch.at(mid + sx * d)
            L0, L1, bh, bc, bw = T["L"]
            L = (L0 - L1 * f ** 1.2 + bh * math.exp(-((f - bc) / bw) ** 2)) * rng.lognormal(0.0, T["Ls"])
            r0 = (T["r"][0] - T["r"][1] * f) * rng.uniform(*T["rs"])
            fang = (sx, k) in T["fangs"]
            if fang:
                L, r0 = L * T["fangs"][(sx, k)], r0 * 1.12
            cap = T["cap"]
            if L > 0.80 * cap:                                      # (eased in, so the longest are not all one length)
                L = 0.80 * cap + 0.20 * cap * math.tanh((L - 0.80 * cap) / (0.20 * cap))
            if prev is not None and d - prev[0] < prev[1] + r0 + T["gap"]:     # clear of its neighbour
                d = prev[0] + prev[1] + r0 + T["gap"]
                if d >= T["reach"]:
                    break
                p, nrm, tg = arch.at(mid + sx * d)
                f = d / T["reach"]
            wear = rng.uniform(0.82, 0.94) if rng.random() < (0.26 if up else 0.18) else 0.0
            shift = float(np.clip(rng.normal(0.0, 0.0015), -0.003, 0.003))
            if up:
                lean = float(np.clip(0.04 + rng.normal(0.0, 0.06), -0.03, 0.14 if f < 0.2 else 0.05))
                tilt = float(np.clip(sx * 0.04 * (1.0 - f) + rng.normal(0.0, 0.06), -0.08, 0.08))
                curve = float(rng.uniform(0.003, 0.012) * (-0.6 if rng.random() < 0.10 else 1.0))
            else:
                lean = float(np.clip(rng.normal(0.0, 0.05), -0.10, 0.06))
                tilt = float(np.clip(sx * 0.03 * (1.0 - f) + rng.normal(0.0, 0.06), -0.08, 0.08))
                curve = float(rng.uniform(0.002, 0.006) * (-0.6 if rng.random() < 0.10 else 1.0))
            out.append(dict(p=p + nrm * shift, out=nrm, tang=tg, L=float(L), r0=float(r0), lean=lean, tilt=tilt,
                            curve=curve, broken=0.0, wear=float(wear), fang=bool(fang), side=sx, f=float(f),
                            seed=int(seed * 100 + len(out))))
            prev = (d, r0)
            k += 1
            sp0, sp1 = T["space"]
            d += (sp0 + sp1 * f) * rng.lognormal(0.0, 0.15)
    n, f0 = T["snapped"]                                            # a few snapped, along the sides
    can = [i for i, t in enumerate(out) if t["f"] > f0 and not t["fang"]]
    for i in rng.choice(can, size=min(n, len(can)), replace=False):
        out[i]["broken"], out[i]["wear"] = float(rng.uniform(0.40, 0.66)), 0.0
    return out


# V15: the explorations' teeth (XP['teeth'], tooth_specs_x).  'uneven': fewer, and each its own - a few big,
# thick fangs, middling teeth and small ones squeezed in between, conical or stout, pointed, worn blunt or
# snapped, crooked (leaning and turned every way) and set at different heights in the gum, crowded in places
# and gapped in others, a few missing; the upper row hanging outside the lower, so that with the jaw closed
# they interlock.  For each jaw: reach along each side (m); length at the middle and its fall to the back (m) and
# scatter; root radius at the middle and its fall (m); size classes (share, scale); the section across (ex
# along the jaw, ey across it, sq its squareness: 2 round); taper and its power; centre spacing as a share of
# the two half-widths (under 1: they overlap, one pushed in front of the other) and a least gap (m); the share
# missing; lean (mean, scatter, min, max: + out of the mouth), tilt along the jaw and twist (scatter); the
# fangs (how many, longer, thicker); the share worn blunt and snapped; the longest
TEETH_X = {
    # D: short, blocky pegs - squarer sections, little taper, most of them worn flat or snapped - tilted every
    # which way, crowded, a few gone; two longer at the corners of the front (fangs) the only points
    "peg": {
        "upper": dict(reach=0.300, L=(0.044, 0.012), Ls=0.14, r=(0.0110, 0.0028), sizes=((0.25, 1.20), (0.50, 1.0), (0.25, 0.72)),
                      ex=(0.95, 1.30), ey=(0.70, 1.00), sq=(2.8, 4.0), taper=(0.18, 0.45), pw=(1.6, 3.0),
                      crowd=(0.70, 1.30), gap=0.0012, missing=0.10, lean=(0.03, 0.06, -0.08, 0.14), tilt=0.22,
                      shift=0.0040, drop=(-0.005, 0.008), twist=0.35, fangs=2, fang=(1.45, 1.00), fang_f=(0.15, 0.45),
                      worn=0.50, snapped=0.28, cap=0.070, mid_max=1.0),
        "lower": dict(reach=0.260, L=(0.038, 0.010), Ls=0.14, r=(0.0105, 0.0025), sizes=((0.25, 1.18), (0.50, 1.0), (0.25, 0.72)),
                      ex=(0.95, 1.28), ey=(0.70, 1.00), sq=(2.8, 4.0), taper=(0.18, 0.45), pw=(1.6, 3.0),
                      crowd=(0.70, 1.30), gap=0.0012, missing=0.10, lean=(-0.02, 0.06, -0.14, 0.10), tilt=0.22,
                      shift=0.0035, drop=(-0.005, 0.007), twist=0.35, fangs=0, fang=(1.0, 1.0), fang_f=(0.15, 0.45),
                      worn=0.50, snapped=0.28, cap=0.060, mid_max=1.0),
    },
    # D (round 2): broken shards - few-sided (4 to 6 facets), pointed or snapped off, flattened, tilted every
    # which way and crowded, older and browner; short, so between the rows a dark slit stays open
    "shard": {
        "upper": dict(reach=0.300, L=(0.056, 0.015), Ls=0.18, r=(0.0105, 0.0028), sizes=((0.25, 1.25), (0.45, 1.0), (0.30, 0.68)),
                      ex=(0.90, 1.50), ey=(0.55, 0.90), sq=(2.0, 2.0), taper=(0.78, 0.98), pw=(0.80, 1.40),
                      crowd=(0.62, 1.30), gap=0.0010, missing=0.12, lean=(0.03, 0.08, -0.10, 0.18), tilt=0.28,
                      shift=0.0045, drop=(-0.006, 0.010), twist=0.60, fangs=2, fang=(1.25, 1.05), fang_f=(0.15, 0.45),
                      worn=0.12, snapped=0.30, cap=0.075, mid_max=1.0, segs=(4, 6), old=0.35),
        "lower": dict(reach=0.260, L=(0.048, 0.013), Ls=0.18, r=(0.0100, 0.0025), sizes=((0.25, 1.22), (0.45, 1.0), (0.30, 0.68)),
                      ex=(0.90, 1.45), ey=(0.55, 0.90), sq=(2.0, 2.0), taper=(0.78, 0.98), pw=(0.80, 1.40),
                      crowd=(0.62, 1.30), gap=0.0010, missing=0.12, lean=(-0.02, 0.08, -0.16, 0.12), tilt=0.28,
                      shift=0.0040, drop=(-0.006, 0.009), twist=0.60, fangs=0, fang=(1.0, 1.0), fang_f=(0.15, 0.45),
                      worn=0.12, snapped=0.30, cap=0.065, mid_max=1.0, segs=(4, 6), old=0.35),
    },
    "uneven": {
        "upper": dict(reach=0.290, L=(0.064, 0.020), Ls=0.16, r=(0.0105, 0.0030), sizes=((0.25, 1.25), (0.45, 1.0), (0.30, 0.70)),
                      ex=(0.95, 1.25), ey=(0.62, 0.92), sq=(2.0, 2.3), taper=(0.50, 0.88), pw=(1.10, 2.00),
                      crowd=(0.62, 1.45), gap=0.0010, missing=0.12, lean=(0.04, 0.07, -0.06, 0.16), tilt=0.17,
                      shift=0.0040, drop=(-0.004, 0.007), twist=0.40, fangs=2, fang=(1.22, 1.10), fang_f=(0.12, 0.50),
                      worn=0.22, snapped=0.16, cap=0.094, mid_max=1.0),
        "lower": dict(reach=0.245, L=(0.054, 0.014), Ls=0.16, r=(0.0100, 0.0025), sizes=((0.25, 1.22), (0.45, 1.0), (0.30, 0.70)),
                      ex=(0.95, 1.22), ey=(0.62, 0.95), sq=(2.0, 2.3), taper=(0.50, 0.88), pw=(1.10, 2.00),
                      crowd=(0.64, 1.45), gap=0.0010, missing=0.12, lean=(-0.02, 0.07, -0.14, 0.10), tilt=0.17,
                      shift=0.0035, drop=(-0.004, 0.006), twist=0.40, fangs=2, fang=(1.20, 1.10), fang_f=(0.12, 0.50),
                      worn=0.24, snapped=0.16, cap=0.076, mid_max=1.0),
    },
}


def tooth_specs_x(arch, which, Tx):
    """V15: an exploration's teeth (TEETH_X[Tx['style']]): each side laid down on its own from the middle
    to the back, each tooth's size drawn from the classes and its place set by its own and its neighbour's
    width - crowded (overlapping, one pushed in front of the other) or spaced, a few missing - so the row is
    uneven, not a comb.  Same keys as tooth_specs', plus the tooth's own section and taper for tooth_mesh."""
    up = which == "upper"
    T = TEETH_X[Tx["style"]][which]
    rng = np.random.default_rng(Tx["seed"][0 if up else 1])
    mid = 0.5 * arch.L
    out = []
    first_hw = None
    for sx in (-1, 1):
        prev = None                                        # (d, half-width along the jaw, pushed)
        d = None
        k = 0
        while True:
            f0 = 0.0 if prev is None else prev[0] / T["reach"]
            c = rng.choice(len(T["sizes"]), p=[q[0] for q in T["sizes"]])
            m = T["sizes"][c][1] * rng.uniform(0.90, 1.10)
            if prev is None:                               # (the two middle teeth no larger than the middle class)
                m = min(m, T.get("mid_max", 9.0))
            r0 = (T["r"][0] - T["r"][1] * f0) * m
            ex, ey = rng.uniform(*T["ex"]), rng.uniform(*T["ey"])
            hw = r0 * ex
            crowd = rng.uniform(*T["crowd"])
            if prev is None:
                if sx < 0:
                    d = rng.uniform(0.3, 1.0) * hw
                    first_hw = hw
                else:
                    d = (first_hw + hw) * crowd + T["gap"] - out[0]["_d"]
                    d = max(d, 0.4 * hw)
            else:
                d = prev[0] + max((prev[1] + hw) * crowd, prev[1] + hw * 0.35) + T["gap"]
                if rng.random() < T["missing"]:            # a tooth lost here: its gap left
                    d += 2.0 * hw * rng.uniform(0.8, 1.3)
            if d >= T["reach"]:
                break
            f = d / T["reach"]
            p, nrm, tg = arch.at(mid + sx * d)
            L0, L1 = T["L"]
            L = (L0 - L1 * f ** 1.1) * m ** 0.7 * rng.lognormal(0.0, T["Ls"])
            over = prev is not None and (d - prev[0]) < prev[1] + hw
            push = -prev[2] if over and prev[2] else (rng.choice([-1.0, 1.0]) if over else 0.0)
            shift = push * T["shift"] * rng.uniform(0.7, 1.0) + float(np.clip(rng.normal(0.0, 0.0012), -0.002, 0.002))
            lm, ls, l0, l1 = T["lean"]
            lean = float(np.clip(lm + rng.normal(0.0, ls), l0, l1))
            tilt = float(np.clip(sx * 0.03 * (1.0 - f) + rng.normal(0.0, T["tilt"]), -2.2 * T["tilt"], 2.2 * T["tilt"]))
            wear = broken = 0.0
            q = rng.random()
            if q < T["worn"]:
                wear = rng.uniform(0.78, 0.92)
            elif q < T["worn"] + T["snapped"]:
                broken = rng.uniform(0.42, 0.70)
            drop = rng.uniform(*T["drop"]) * (1.0 if up else -1.0)       # set lower (upper jaw) or higher in the gum
            out.append(dict(p=p + nrm * shift + np.array([0.0, 0.0, -drop]), out=nrm, tang=tg, L=float(L), r0=float(r0), lean=lean, tilt=tilt,
                            curve=float(rng.uniform(0.002, 0.008) * (-0.6 if rng.random() < 0.12 else 1.0)),
                            broken=float(broken), wear=float(wear), fang=False, side=sx, f=float(f),
                            seed=int(Tx["seed"][0 if up else 1] * 100 + len(out)),
                            ex=float(ex), ey=float(ey), sq=float(rng.uniform(*T["sq"])), taper=float(rng.uniform(*T["taper"])),
                            pw=float(rng.uniform(*T["pw"])), twist=float(rng.normal(0.0, T["twist"])),
                            rmax=float(r0 * max(ex, ey)), _d=float(d)))
            if "segs" in T:                                # V15: a faceted shard - few sides
                out[-1]["segs"] = int(rng.integers(T["segs"][0], T["segs"][1] + 1))
            if "old" in T:
                out[-1]["old"] = float(T["old"])
            prev = (d, hw, push)
            k += 1
    n, (fl, fr) = T["fangs"], T["fang"]                    # a fang or two, in the front half, on either side
    f0, f1 = T.get("fang_f", (0.0, 0.45))
    can = [i for i, t in enumerate(out) if f0 <= t["f"] < f1 and not t["broken"]]
    for i in rng.choice(can, size=min(n, len(can)), replace=False):
        t = out[i]
        t["fang"], t["L"], t["r0"], t["wear"] = True, t["L"] * fl, t["r0"] * fr, 0.0
        t["rmax"] = t["r0"] * max(t["ex"], t["ey"])
    cap = T["cap"]
    for t in out:                                         # (eased in, so the longest are not all one length)
        if t["L"] > 0.80 * cap:
            t["L"] = float(0.80 * cap + 0.20 * cap * math.tanh((t["L"] - 0.80 * cap) / (0.20 * cap)))
        t.pop("_d")
    return out


if XP["teeth"] is None:
    UPPER = tooth_specs(UPA, "upper", 71)
    LOWER = tooth_specs(LOA, "lower", 83)
else:                                                       # V15: the exploration's own
    UPPER = tooth_specs_x(UPA, "upper", XP["teeth"])
    LOWER = tooth_specs_x(LOA, "lower", XP["teeth"])
UPPER_ROOTS = [t["p"] for t in UPPER]
LOWER_ROOTS = [t["p"] for t in LOWER]


def tooth_mesh(spec, down, rings=34, segs=16, sink=SINK):
    """V8: one tooth as a ring tube from `sink` inside the gum to its end - each its own shape (V3's
    were all one tapering cone): tapering slowly or fast, swollen or not just out of the gum, flattened
    front to back by its own amount, ridged lengthwise (2-5 low flutes), lumpy, curving back into
    the mouth (a few outward, a few in an S near the tip) and bent a little sideways, twisted; its
    end a sharp point, a tip worn down to a blunt, rounded stump, or a jagged break.  Chips, a crack,
    pits.  Vertex attributes: tt (0 at the gum, 1 at a whole tooth's tip), stain, crack."""
    rng = np.random.default_rng(spec["seed"])
    base, out, tang = (np.asarray(spec[k], float) for k in ("p", "out", "tang"))
    L, r0, broken, wear = spec["L"], spec["r0"], spec["broken"], spec.get("wear", 0.0)
    d = down + spec["lean"] * out + spec["tilt"] * tang
    d = d / np.linalg.norm(d)
    side = np.cross(d, out)
    side /= np.linalg.norm(side)
    o2 = np.cross(side, d)
    end = broken or wear or 1.0                                    # where the tube ends (share of L)
    Ltot = L + sink
    ts = np.linspace(0.0, (sink + end * L) / Ltot, rings)
    uu = np.maximum(0.0, (ts * Ltot - sink) / L)
    th = np.linspace(0, 2 * np.pi, segs, endpoint=False)
    taper, pw = rng.uniform(0.84, 0.96), rng.uniform(0.85, 1.6)
    bul = rng.uniform(0.0, 0.14)
    ex, ey = rng.uniform(0.95, 1.22), rng.uniform(0.68, 0.92)
    twist = rng.uniform(-0.7, 0.7)
    # V15: an exploration's tooth carries its own shape (tooth_specs_x); V10's draw theirs here, as before
    taper, pw = spec.get("taper", taper), spec.get("pw", pw)
    ex, ey, twist = spec.get("ex", ex), spec.get("ey", ey), spec.get("twist", twist)
    sq = spec.get("sq", 2.0)
    flk, fla, flp = int(rng.integers(2, 6)), rng.uniform(0.0, 0.07), rng.uniform(0, 2 * np.pi)
    bend = rng.normal(0.0, 0.0035)
    sbend = rng.uniform(-0.007, 0.007) if rng.random() < 0.15 else 0.0
    chips = [(rng.uniform(0.3, 0.9), rng.uniform(0, 2 * np.pi), rng.uniform(0.05, 0.12), rng.uniform(0.15, 0.40))
             for _ in range(rng.integers(1, 5))]
    crack = (rng.uniform(0, 2 * np.pi), rng.uniform(-0.8, 0.8), rng.uniform(0.3, 0.8)) if rng.random() < 0.6 else None
    pits = [(rng.uniform(0.15, 0.6), rng.uniform(0, 2 * np.pi)) for _ in range(rng.integers(0, 4))]
    U, A = np.meshgrid(uu, th, indexing="ij")
    nz = S.vnoise(np.stack([np.cos(A).ravel() * 3, np.sin(A).ravel() * 3, U.ravel() * 6 + spec["seed"] % 97], 1), spec["seed"] % 997).reshape(A.shape)
    st = S.vnoise(np.stack([np.cos(A).ravel() * 5, np.sin(A).ravel() * 5, U.ravel() * 14 + spec["seed"] % 89], 1), spec["seed"] % 991 + 9).reshape(A.shape)
    prof = (1.0 - taper * U ** pw) * (1.0 + bul * np.exp(-((U - 0.10) / 0.12) ** 2))
    if not (broken or wear):                                       # a sharp point
        prof = prof * np.sqrt(np.clip(1.0 - ((U - 0.94) / 0.06) ** 2, 0.0, 1.0) * (U > 0.94) + (U <= 0.94)) ** 0.6
    elif wear:                                                     # worn down: a blunt, rounded end
        q = np.clip((U - (end - 0.05)) / 0.05, 0.0, 1.0)
        prof = prof * np.sqrt(1.0 - q ** 2) ** 0.5
    da = lambda a, c: np.arctan2(np.sin(a - c), np.cos(a - c))
    r = r0 * prof * (1.0 + 0.08 * nz) * (1.0 + fla * np.cos(flk * A + flp) * (1.0 - U))
    for (cu, ca, cw, cdp) in chips:
        r = r * (1.0 - cdp * np.exp(-((U - cu) / cw) ** 2 - (da(A, ca) / 0.6) ** 2))
    k = np.zeros_like(U)
    if crack is not None:
        ca, cs, cl = crack
        k = np.exp(-(da(A, ca + cs * U) / 0.08) ** 2) * ((U > 0.02) & (U < cl))
        r = r * (1.0 - 0.06 * k)
    sp = np.zeros_like(U)
    for (pu, pa) in pits:
        sp = np.maximum(sp, np.exp(-((U - pu) / 0.05) ** 2 - (da(A, pa) / 0.35) ** 2))
    r = r * (1.0 - 0.05 * sp)
    c = (base[None, :] + d[None, :] * (ts * Ltot - sink)[:, None] + o2[None, :] * (-spec["curve"] * uu ** 2)[:, None]
         + side[None, :] * (bend * uu ** 2)[:, None] + o2[None, :] * (sbend * np.maximum(uu - 0.6, 0.0) ** 2 / 0.16)[:, None])
    AA = A + twist * U
    ca, sa = np.cos(AA), np.sin(AA)
    if sq != 2.0:                                                  # V15: a squarer section (a superellipse)
        ca, sa = np.sign(ca) * np.abs(ca) ** (2.0 / sq), np.sign(sa) * np.abs(sa) ** (2.0 / sq)
    off = side[None, None, :] * (ca * ex)[..., None] + o2[None, None, :] * (sa * ey)[..., None]
    V = c[:, None, :] + off * r[..., None]
    if broken:                                                     # a jagged break across the last ring
        jag = sum(rng.uniform(-1, 1) * np.cos(m * th + rng.uniform(0, 2 * np.pi)) / m for m in (1, 2, 3, 5))
        V[-1] = V[-1] + d[None, :] * (0.55 * r0 * jag)[:, None]
        V[-2] = V[-2] + d[None, :] * (0.25 * r0 * jag)[:, None]
    V = V.reshape(-1, 3)
    tt = U.ravel()
    stain = np.minimum(1.0, 0.45 * (0.5 + 0.5 * st) + 0.9 * sp).ravel()
    crk = k.ravel()
    F = []
    for i in range(rings - 1):
        for j in range(segs):
            a = i * segs + j
            b = i * segs + (j + 1) % segs
            F.append((a, b, b + segs))
            F.append((a, b + segs, a + segs))
    c0 = len(V)
    V = np.vstack([V, base - d * sink])
    for j in range(segs):
        F.append((c0, (j + 1) % segs, j))
    top = (rings - 1) * segs
    tip = V[top:top + segs].mean(0) + d * (r0 * 0.05 if not (broken or wear) else 0.0)
    if broken:
        tip = tip + d * rng.uniform(-0.002, 0.002) + side * rng.uniform(-0.002, 0.002)
    c1 = len(V)
    V = np.vstack([V, tip])
    for j in range(segs):
        F.append((c1, top + j, top + (j + 1) % segs))
    F = np.array(F)
    q = V - V.mean(0)
    if np.einsum("ij,ij->i", q[F[:, 0]], np.cross(q[F[:, 1]], q[F[:, 2]])).sum() < 0:
        F = F[:, ::-1].copy()
    tt = np.concatenate([tt, [0.0, end]])
    stain = np.concatenate([stain, [0.0, 0.5 if broken else 0.0]])
    crk = np.concatenate([crk, [0.0, 0.0]])
    return V, F, dict(tt=tt, stain=stain, crack=crk)


def aged(V, a, seed, old=0.0):
    """Old teeth: on top of the tooth generator's stains and pits, stained brown up from the gum and
    in streaks down the tooth, some teeth darker than others ('stain'); V8: and each tooth's own age
    ('age', one value per tooth, which gs10_materials' GS9_tooth turns from yellowed bone to brown)."""
    rng = np.random.default_rng(seed + 17)
    age = rng.uniform(0.35, 0.95)
    streak = 0.5 + 0.5 * S.vnoise(np.stack([V[:, 0] * 160.0, V[:, 1] * 160.0, V[:, 2] * 14.0], 1), seed % 991 + 31)
    root = np.clip(1.0 - a["tt"] / 0.50, 0.0, 1.0) ** 1.2
    stain = np.clip(np.maximum(a["stain"], age * (0.90 * root + 0.75 * S.sstep(0.40, 0.80, streak))), 0.0, 1.0)
    colour = rng.uniform(0.0, 1.0)
    if old:                                                 # V15: older teeth - browner, more stained (V10: none)
        colour = old + (1.0 - old) * colour
        stain = np.clip(stain + old * (0.35 + 0.40 * S.sstep(0.30, 0.80, streak)), 0.0, 1.0)
    return stain, np.full(len(V), colour)


def teeth(which, rings=34, segs=16):
    spec, sgn = (UPPER, -1.0) if which == "upper" else (LOWER, 1.0)
    Vs, Fs, At = [], [], {"tt": [], "stain": [], "crack": [], "age": []}
    n = 0
    for sp in spec:
        V, F, a = tooth_mesh(sp, np.array([0.0, 0.0, sgn]), rings, sp.get("segs", segs))   # (V15: a faceted shard's own)
        st, age = aged(V, a, sp["seed"], sp.get("old", 0.0))
        a = dict(a, stain=st, age=age)
        Vs.append(V)
        Fs.append(F + n)
        n += len(V)
        for k in At:
            At[k].append(a[k])
    return np.vstack(Vs), np.vstack(Fs), {k: np.concatenate(v) for k, v in At.items()}


# ----------------------------------------------------------------------------- cheek walls, throat

def arch_half(arch, y):
    """The arch's half-width (m) at y (from its outline)."""
    left = arch.P[arch.P[:, 0] > 0.0]
    o = np.argsort(left[:, 1])
    return float(np.interp(y, left[o, 1], left[o, 0], left=0.0))


# V8: how far out of the arches' outlines the walls' corners stand: top front, top back, bottom front,
# bottom back (m); with WALL, the depth of the tissue inside the wall's line (the membrane's middle and
# half-thickness, the ropes' axis) and its outward bow
CHEEK_OUT = (0.026, 0.040, 0.028, 0.034)     # (V9: the arches wider again)
WALL = dict(memb=(0.0115, 0.0030), rope_axis=0.0052, bow=0.016)
# V9: the walls' front edges - the mouth's corners - a little further back than V8's (V7's: -0.206 at
# the top, -0.190 at the bottom), the ropes fewer and thinner (V8: r 5 mm, 30 mm apart)
CHEEK_FRONT = XP["cheek_front"]      # (V15: XP; V10: -0.220, -0.196)
ROPES = dict(r=0.0040, spacing=0.0500)


def cheek_quad(sx, deg=CHEEK_BUILD):
    """One cheek wall's corners (head frame; the jaw `deg` open from its rest, which is REST_OPEN
    open from closed): top front, top back (along the upper jaw's side, above the gum, outside the
    hanging plating), bottom front, bottom back (along the mandible's outer side, under its gum).
    V8: following the narrower arches, and further forward, so the mouth's corners are closer in -
    but outside the upper teeth all the way down past their tips (CHEEK_OUT), the lower jaw being
    narrower than the upper."""
    yt0, yt1, yb0, yb1 = CHEEK_FRONT[0], 0.012, CHEEK_FRONT[1], 0.010
    tf, tb, bf, bb = CHEEK_OUT
    TF = np.array([sx * (arch_half(UPA, yt0) + tf), yt0, float(UPA.zat(yt0)) + 0.012])
    TB = np.array([sx * (UPA.A + tb), yt1, float(UPA.zat(yt1)) + 0.006])
    BF, BB = to_open(np.array([[sx * (arch_half(LOA, yb0) + bf), yb0, float(LOA.zat(yb0)) - 0.026],
                               [sx * (LOA.A + bb), yb1, float(LOA.zat(yb1)) - 0.020]]), deg + REST_OPEN)
    return TF, TB, BF, BB


# V8: the plating on the walls' outside: from this share of the way back (V7: 0.30), in patches where
# a noise is under this (V7: 0.12) - so the side of the mouth reads as dark tissue and its red ropes.
# V9: plated over most of their length again (more than V7), the red showing in the gaps, and at the
# back a mass of plated tissue (CHEEK_MASS: from this share of the way back, fully there from the
# next, standing out this far at most (m)) - a muscle running from the upper jaw down onto the lower
# jaw's angle, outside the ramus, so the jaw reads as held to the skull, not hung under it
CHEEK_PLATES = (0.42, 0.06)
CHEEK_MASS = (0.48, 0.74, 0.016)


def cheek_field(P, deg=CHEEK_BUILD, parts=False):
    """Each side of the mouth is a wall of tissue between the jaws: twisted fibrous ropes stretched top
    to bottom over a thin dark membrane torn through in places, with patches of plating on the outside
    and a ragged front edge (the corner of the mouth); it bows outward, clear of the teeth.  A curtain
    of the same tissue closes the throat."""
    D = np.full(len(P), 1.0)
    M = np.full(len(P), 1.0)
    PL = np.full(len(P), 1.0)
    CU = np.full(len(P), 1.0)
    V_ = np.full(len(P), -1.0)
    U_ = np.full(len(P), 1.0)
    for sx in (-1, 1):
        TF, TB, BF, BB = cheek_quad(sx, deg)
        m = sx * P[:, 0] > 0.030
        if not m.any():
            continue
        Q = P[m]
        u, v = H3.inv_bilinear(Q[:, 1:3], TF[1:], TB[1:], BB[1:], BF[1:])
        uc, vc = np.clip(u, 0, 1), np.clip(v, 0, 1)
        xw = (1 - uc) * (1 - vc) * TF[0] + uc * (1 - vc) * TB[0] + uc * vc * BB[0] + (1 - uc) * vc * BF[0]
        xw = xw + sx * WALL["bow"] * np.sin(np.pi * vc) * np.sin(np.pi * np.clip(uc * 1.1, 0, 1)) ** 0.5    # bowed outward
        depth = sx * (xw - Q[:, 0])
        W = float(np.linalg.norm(TB - TF))
        Lv = float(np.linalg.norm(BF - TF))
        wv = u * W + 0.011 * S.fbm(np.stack([v * 3.0, u * 2.0, np.full(len(u), sx * 0.7)], 1), 1.0, 2, seed=33 + sx)
        ropes = C.ropes(depth, wv, v * Lv, r=ROPES["r"], spacing=ROPES["spacing"], axis_depth=WALL["rope_axis"], seed=31 + sx, strands=3, pitch=0.060)
        gaps = S.fbm(np.stack([u * 4.5, v * 1.6, np.full(len(u), sx * 1.9)], 1), 1.0, 2, seed=34 + sx)
        ropes = np.maximum(ropes, (gaps - 0.02) * 0.05)
        memb = np.abs(depth - WALL["memb"][0]) - WALL["memb"][1]
        holes = S.fbm(np.stack([u * 5.0, v * 3.0, np.full(len(u), sx * 1.3)], 1), 1.0, 2, seed=35 + sx)
        memb = np.maximum(memb, (holes - 0.32) * 0.04)
        front = 0.012 * S.fbm(np.stack([v * 6.0, np.full(len(v), sx * 2.1), u * 0], 1), 1.0, 2, seed=37 + sx)
        bound = np.maximum(np.maximum(-((u - 0.04) * W) + 0.004 + 2.5 * front, (u - 1.0) * W),
                           np.maximum(-(v + 0.06) * Lv, (v - 1.06) * Lv))
        r_ = np.maximum(ropes, bound)
        mb = np.maximum(memb, bound)
        bulge = 0.010 * np.sin(np.pi * np.clip((u - 0.10) / 0.90, 0, 1)) * np.sin(np.pi * np.clip(v, 0, 1)) ** 0.7
        mass = CHEEK_MASS[2] * S.sstep(CHEEK_MASS[0], CHEEK_MASS[1], u) * np.sin(np.pi * np.clip(0.04 + 0.92 * v, 0, 1)) ** 0.6
        relief = 0.0045 * S.fbm(Q, 16.0, 2, seed=40 + sx) + C.plates(Q, 11.0, 0.0050, seed=941 + sx, warp=0.016, tilt=0.03, rim=0.0012)
        plate = np.abs(depth + 0.0065 + bulge + 0.5 * mass + relief) - (0.0045 + 0.5 * mass)     # (V9: solid where it swells)
        lip = CHEEK_PLATES[0] + 0.08 * S.fbm(np.stack([v * 5.0, np.full(len(v), sx * 3.3), np.zeros(len(v))], 1), 1.0, 2, seed=38 + sx)
        win = S.fbm(np.stack([u * 3.6, v * 2.4, np.full(len(u), sx * 2.7)], 1), 1.0, 2, seed=36 + sx)
        win = win + 0.35 * S.fbm(np.stack([u * 10.0, v * 7.0, np.full(len(u), sx * 4.1)], 1), 1.0, 2, seed=37 + sx)
        pb = np.maximum(np.maximum(-((u - lip) * W), (u - 1.0) * W), np.maximum(-(v + 0.05) * Lv, (v - 1.05) * Lv))
        pb = np.maximum(pb, (win - CHEEK_PLATES[1] - 0.22 * S.sstep(CHEEK_MASS[0], CHEEK_MASS[1], u)) * 0.05)  # (V9: fuller over the mass)
        pl = np.maximum(plate, pb)
        dd = np.minimum(np.minimum(r_, mb), pl)
        D[m] = np.minimum(D[m], dd)
        M[m] = np.minimum(M[m], mb)
        PL[m] = np.minimum(PL[m], pl)
        V_[m] = np.where(dd < 0.02, vc, V_[m])
        U_[m] = np.where(dd < 0.02, uc, U_[m])
    # the throat curtain: across the back of the mouth, from behind the palate down to the jaw's floor
    top = np.array([UPA.yb + 0.006, float(UPA.zat(UPA.yb)) + 0.030])
    bot = to_open(np.array([[0.0, 0.022, float(LOA.zat(0.0)) - 0.040]]), deg + REST_OPEN)[0][1:]
    ax = bot - top
    Lc = float(np.linalg.norm(ax))
    ax = ax / Lc
    nrm = np.array([ax[1], -ax[0]])
    if nrm[0] > 0:
        nrm = -nrm
    rel = np.stack([P[:, 1] - top[0], P[:, 2] - top[1]], 1)
    along = rel @ ax
    depth = rel @ (-nrm)
    half = UPA.A + 0.010 - (UPA.A - LOA.A) * np.clip(along / Lc, 0, 1)
    rp = C.ropes(depth + 0.004, P[:, 0], along, r=0.0058, spacing=0.0150, axis_depth=0.0060, seed=39, strands=3, pitch=0.070)
    mt = np.abs(depth - 0.016) - 0.0035
    bound = np.maximum(np.abs(P[:, 0]) - half, np.maximum(-along - 0.012, along - Lc - 0.012))
    cur = np.maximum(np.minimum(rp, mt), bound)
    V_ = np.where(cur < D, np.clip(along / Lc, 0, 1), V_)
    CU = cur
    D = np.minimum(D, cur)
    M = np.minimum(M, np.maximum(mt, bound))
    if parts:
        return dict(D=D, membrane=M, plate=PL, curtain=CU, v=V_, u=U_)
    return D


MEMB_DARK = 0.55        # V9: the cheek walls' membrane is black in front of this (u, front 0 to back 1)


def cheek_tags(P):
    """V9: the membrane black (DARK) over the front of the wall, burgundy toward the hinge (MEMB_DARK).
    V8: the walls' membrane GUM (gs10_materials: GS9_gum, near-black burgundy), their ropes TENDON
    (whose slot gs10_materials fills with GS9_sinew, a matte dark red), their plating CRUST; the throat curtain DARK (GS9_mouth: black), so nothing pale shows at
    the back of the mouth."""
    c = cheek_field(P, parts=True)
    mat = np.full(len(P), C.TENDON, np.int32)
    mb = c["membrane"] < c["D"] + 2e-4
    mat[mb] = C.GUM
    # V9: the membrane DARK (GS9_mouth) over the front of the wall, the burgundy only toward the hinge,
    # with a ragged boundary, so from the side the mouth reads dark, its tissue red-brown deep in
    edge = MEMB_DARK + 0.10 * S.fbm(P, 18.0, 2, seed=1997)
    mat[mb & (c["u"] < edge)] = C.DARK
    pl = c["plate"] < c["D"] + 2e-4
    mat[pl] = C.CRUST
    mat[c["curtain"] < c["D"] + 2e-4] = C.DARK
    depth = np.where(pl, 0.012, 0.0)
    jaw = S.sstep(0.10, 0.92, np.clip(c["v"], 0, 1))           # 0 = follows the head, 1 = the jaw
    return dict(mat=mat.astype(np.float32), depth=depth.astype(np.float32), wall=np.zeros(len(P), np.float32),
                jaw=jaw.astype(np.float32))


# ----------------------------------------------------------------------------- eyes

def eye_centres(at=None):
    """Eyeball centres (left, right): far back in the sockets, where their axes end (V7: EYE['at']; at:
    V10, another such dict - EYE_V9_AT, for V9's)."""
    out = []
    for sx in (1, -1):
        x, z = (at or EYE["at"])[sx]
        out.append(np.array([x, float(face_y(z, x)) + _ps(EYE["depth"], sx), z]))
    return out


def pupil_centres(at=None):
    """On the front of each eyeball, looking a little down (it watches).  V5: a small bead standing
    just out of the eyeball, about 3 mm across where it shows."""
    d = np.array([0.0, -math.cos(math.radians(6.0)), -math.sin(math.radians(6.0))])
    return [c + d * (_ps(EYE["r"], sx) - 0.0004) for c, sx in zip(eye_centres(at), (1, -1))]


# ----------------------------------------------------------------------------- assembly

SKULL_BOX = ((-0.240, -0.305, -0.215), (0.240, 0.300, 0.215))
MANDIBLE_BOX = ((-0.150, -0.295, -0.320), (0.150, 0.080, -0.090))
GUM_UP_BOX = ((-0.125, -0.300, -0.140), (0.125, -0.010, -0.060))
GUM_LO_BOX = ((-0.105, -0.275, -0.225), (0.105, -0.010, -0.140))
TONGUE_BOX = ((-0.060, -0.215, -0.275), (0.060, 0.050, -0.190))
CHEEK_BOX = ((-0.185, -0.250, -0.350), (0.185, 0.110, -0.040))       # (V9: wider, for the walls' muscle mass)

PIECES = ("skull", "gum_upper", "teeth_upper", "eyes", "pupils", "mandible", "gum_lower", "teeth_lower", "tongue", "cheeks")
BONE_OF = {"skull": "Head", "gum_upper": "Head", "teeth_upper": "Head", "eyes": "Head", "pupils": "Head", "mandible": "Jaw",
           "gum_lower": "Jaw", "teeth_lower": "Jaw", "tongue": "Jaw", "cheeks": None}


def largest(V, F):
    """Only the largest connected piece (the carving can leave chips floating inside the holes)."""
    import scipy.sparse as sp
    from scipy.sparse.csgraph import connected_components
    n = len(V)
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    nc, lab = connected_components(sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(n, n)), directed=False)
    flab = lab[F[:, 0]]
    F = F[flab == np.argmax(np.bincount(flab, minlength=nc))]
    used = np.zeros(n, bool)
    used[F.reshape(-1)] = True
    remap = -np.ones(n, int)
    remap[used] = np.arange(used.sum())
    return V[used], remap[F]


def build(h=0.0014, detail=1.0, teeth_rings=34, teeth_segs=16, verbose=True, only=None):
    """Every head piece in the head frame, neutral pose - V8: the jaw at its rest, REST_OPEN open (the
    lower jaw's pieces are modelled closed and turned open here).  The cheeks carry a 'jaw' weight per
    vertex (0 = head, 1 = jaw); everything else follows BONE_OF rigidly."""
    out = {}
    want = (lambda k: only is None or k in only)
    if want("skull"):
        V, F = S.mesh_field(lambda P: skull_field(P, detail), *SKULL_BOX, h, verbose=verbose)
        V, F = largest(*S.clean(V, F))
        out["skull"] = (V, F, skull_tags(V, S.vertex_normals(V, F)))
    if want("gum_upper"):
        V, F = S.mesh_field(gum_upper_field, *GUM_UP_BOX, min(h, 0.0012), verbose=verbose)
        V, F = S.clean(V, F)
        out["gum_upper"] = (V, F, gum_tags(V))
    if want("gum_lower"):
        V, F = S.mesh_field(gum_lower_field, *GUM_LO_BOX, min(h, 0.0012), verbose=verbose)
        V, F = S.clean(V, F)
        out["gum_lower"] = (to_open(V, REST_OPEN), F, gum_tags(V))
    if want("mandible"):
        V, F = S.mesh_field(lambda P: mandible_field(P, detail), *MANDIBLE_BOX, h, verbose=verbose)
        V, F = largest(*S.clean(V, F))
        out["mandible"] = (to_open(V, REST_OPEN), F, mandible_tags(V, S.vertex_normals(V, F)))
    if want("tongue"):
        V, F = S.mesh_field(tongue_field, *TONGUE_BOX, max(h, 0.0016), verbose=verbose)
        V, F = S.clean(V, F)
        out["tongue"] = (to_open(V, REST_OPEN), F, tongue_tags(V))
    if want("cheeks"):
        V, F = S.mesh_field(cheek_field, *CHEEK_BOX, h, verbose=verbose)
        V, F = S.clean(V, F)
        at = cheek_tags(V)
        out["cheeks"] = (blend_unopen(V, at["jaw"].astype(float), CHEEK_BUILD), F, at)
    if want("teeth_upper"):
        V, F, a = teeth("upper", teeth_rings, teeth_segs)
        out["teeth_upper"] = (V, F, dict(a, mat=np.full(len(V), C.TOOTH, np.float32)))
    if want("teeth_lower"):
        V, F, a = teeth("lower", teeth_rings, teeth_segs)
        out["teeth_lower"] = (to_open(V, REST_OPEN), F, dict(a, mat=np.full(len(V), C.TOOTH, np.float32)))
    if want("eyes"):
        Vs, Fs, n = [], [], 0
        for c, sx in zip(eye_centres(), (1, -1)):
            V, F = H3.sphere_mesh(c, _ps(EYE["r"], sx), 32, 20)
            Vs.append(V)
            Fs.append(F + n)
            n += len(V)
        V = np.vstack(Vs)
        out["eyes"] = (V, np.vstack(Fs), dict(mat=np.full(len(V), C.DARK, np.float32)))
    if want("pupils"):
        Vs, Fs, n = [], [], 0
        for c in pupil_centres():
            V, F = H3.sphere_mesh(c, PUPIL_R, 24, 16)
            Vs.append(V)
            Fs.append(F + n)
            n += len(V)
        V = np.vstack(Vs)
        out["pupils"] = (V, np.vstack(Fs), dict(mat=np.full(len(V), C.EYE, np.float32)))
    return out
