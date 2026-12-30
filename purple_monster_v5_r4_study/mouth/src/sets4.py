"""The tables: one line per tooth. x: place along the jaw (mm, its left is +; the upper jaw runs from about -47 to 92, the lower from -24 to 75), back: how far behind the rim,
path: where it goes from its root (to its left, back into the mouth, out of the gum), turn: how far its broad side is turned away from the front; the outline is drawn in mm (across, up)."""
from shapes import Cut

# outlines -------------------------------------------------------------------------------------------------------------------------------------------------
def slab(w, h, l=0., r=0., neck=.62, flare=1.0, nick=None):
    """a flat cutting tooth drawn far too long: narrow neck, wide broken end; l, r: how much lower the left and right corner end; nick: (place -1..1, depth) of a piece missing from the end"""
    a, n = w / 2, w / 2 * neck; top = [(-a * flare, h - l), (-a * .35, h - l * .45 + 1.2), (a * .30, h - r * .45 - .6), (a * flare, h - r)]
    if nick: x, d = nick; top = sorted(top + [(a * (x - .28), h - 1.0), (a * (x - .05), h - d), (a * (x + .26), h - d * .35)])
    return [(-n * 1.10, 0), (-n, h * .24), (-a * .86, h * .52)] + top + [(a * .92, h * .58), (n, h * .27), (n * 1.15, 0)]
def split(w, h1, h2, gap=.40, at=.0, spread=1.25, blunt=.52):
    """one body that divides into two uneven prongs, both snapped off square; blunt: how wide the snapped ends are (share of half the width)"""
    a = w / 2; m = a * at; b = a * blunt; g = min(h1, h2) * gap; return [(-a * .80, 0), (-a * .95, h1 * .35), (-a * spread, h1 - 5), (-a * spread + b * .25, h1), (-a * spread + b, h1 - 3), (m - a * .20, g + 6), (m - a * .05, g), (m + a * .16, g + 8), (a * spread - b * 1.05, h2 - 1), (a * spread - b * .4, h2 - 2), (a * spread, h2 - 7), (a * 1.0, h2 * .38), (a * .84, 0)]
def three(w, h1, h2, h3, gap=.45):
    """three uneven prongs, none of them pointed"""
    a = w / 2; g = min(h1, h2, h3) * gap; return [(-a * .72, 0), (-a * .95, g), (-a * 1.30, h1 - 4), (-a * 1.18, h1), (-a * .80, h1 - 2), (-a * .50, g + 3), (-a * .40, h2 - 1), (-a * .20, h2), (a * .16, h2 - 5), (a * .26, g + 6), (a * .74, h3 - 3), (a * .98, h3), (a * 1.26, h3 - 2), (a * 1.02, g * .8), (a * .74, 0)]
def shard(w, h, lean=.35, notch=.55, side=1, step_=.62):
    """a splinter of a much larger tooth: one long edge, one broken away in steps, the end snapped off at a slant"""
    a = w / 2; q = [(-a * .85, 0), (-a, h * .30), (-a * (1 - lean * .4), h * .74), (-a * .80, h - 5), (-a * .55, h - 1), (a * .02, h), (a * .16, h * .86), (a * .06, h * step_ + 3), (a * .62, h * step_ + 1), (a * .90, h * (step_ - .10)), (a * .58, h * notch * .74), (a, h * notch * .52), (a * .92, 0)]
    return q if side > 0 else [(-x, y) for x, y in q[::-1]]
def hammer(w, h, over=1.5, hang=5.):
    """a thin neck under a broad crooked head that juts out to one side"""
    a = w / 2; return [(-a * .62, 0), (-a * .55, h * .45), (-a * .70, h * .66), (-a * .95, h * .72), (-a * .90, h - 2), (-a * .2, h), (a * .7, h - 1.5), (a * over, h - 4), (a * (over + .12), h - 4 - hang), (a * .78, h * .66), (a * .55, h * .42), (a * .66, 0)]
def stump(w, h, a1=.0, b1=.55, c1=.2):
    """snapped off low, a jagged crown of what is left"""
    a = w / 2; return [(-a * .92, 0), (-a, h * .55), (-a * .86, h * (1 - a1)), (-a * .52, h * .62), (-a * .22, h * (1 - b1 * .5)), (a * .10, h * .50), (a * .38, h * (1 - c1)), (a * .66, h * .66), (a * .92, h * .80), (a, h * .34), (a * .94, 0)]


def plate(w, edge):
    """a broad broken plate; edge: (place -1..1, height) along the broken side"""
    a = w / 2; return [(-a * .84, 0), (-a * .98, edge[0][1] * .5)] + [(a * x, y) for x, y in edge] + [(a * .98, edge[-1][1] * .5), (a * .86, 0)]


def lean(h, x, y, bend=0., back=0.):
    """a path: ends x to its left and y back at height h; bend: bulges to its left (+) or right on the way"""
    return [(x * .42 + bend, y * .35 + back, h * .5), (x, y, h)]


def STRETCHED():
    """A: flat teeth like R3's, but pulled out to lengths no mouth should hold: crooked, gapped, slipped over each other, broken at the ends"""
    U = [ # x, back, outline, path, turn, more
        (-46, 5, slab(15, 23, 2, 7), lean(23, -10, 5), 25, dict(dead=.4)),
        (-31, 1, slab(18, 55, 12, 0), lean(55, 6, -3, 5), -18, dict(chips=2, cracks=2, twist=20)),
        (-20, 6, slab(13, 36, 0, 7), lean(36, -14, 7, -3), 38, dict(dead=.75)),
        (-6, 0, slab(20, 80, 1, 13, .55, .92), lean(80, 13, 2, -9), 12, dict(chips=4, cracks=1, twist=-28, thick=11)),
        (11, 3, stump(17, 14), lean(14, 2, 1), -10, dict(dead=.9, chips=1)),
        (24, -1, slab(17, 45, 12, 0, nick=(.35, 9)), lean(45, -19, -4, -2), -26, dict(chips=2, dead=.15)),
        (33, 5, slab(14, 66, 0, 10, .7), lean(66, 17, 8, 5), 20, dict(chips=2, twist=35, dead=.35)),
        (52, 0, slab(21, 33, 1, 11, .6, 1.05), lean(33, -5, -2), 6, dict(chips=3, thick=10)),
        (64, 6, slab(12, 22, 5, 0), lean(22, 9, 6), 55, dict(dead=.9)),
        (75, 1, slab(17, 61, 11, 0, .6), lean(61, -17, 3, 6), 26, dict(chips=3, twist=-24)),
        (91, 5, slab(14, 22, 1, 6), lean(22, 7, 8), 10, dict(dead=.5))]
    L = [
        (-20, 4, slab(14, 27, 6, 0), lean(27, -10, 2), 20, dict(dead=.4)),
        (-7, 0, slab(18, 61, 0, 11, .55), lean(61, -14, -4, 5), -16, dict(chips=3, twist=22, cracks=2)),
        (6, 5, slab(13, 38, 0, 6), lean(38, 14, 6), 42, dict(dead=.8, chips=2)),
        (21, -1, slab(17, 30, 9, 0, nick=(0., 8)), lean(30, -6, -5), 14, dict(chips=2, dead=.2)),
        (37, 4, stump(15, 12, .1, .3, .5), lean(12, 1, 1), -20, dict(dead=.9, chips=1)),
        (52, 0, slab(17, 69, 12, 0, .55), lean(69, 11, -2, 8), 22, dict(chips=3, twist=-30, cracks=2)),
        (65, 5, slab(13, 32, 1, 8), lean(32, -15, 5), -35, dict(dead=.55)),
        (76, 3, slab(14, 19, 4, 0), lean(19, 6, 3), 30, dict(dead=.4))]
    return U, L


def FORKED():
    """B: teeth that went on growing after they should have stopped: thick bodies that divide, hammer heads, two that grow slantwise across their neighbours"""
    U = [
        (-41, 4, slab(15, 26, 6, 0), lean(26, -12, 5), 20, dict(dead=.5)),
        (-25, 0, split(28, 64, 33, .42, .1, 1.1, .75), lean(64, 5, 0, 3), -10, dict(chips=3, cracks=2, thick=13, thin=6)),
        (-6, -1, slab(16, 50, 0, 8, .8, .95), [(13, -3, 20), (33, -4, 36)], -8, dict(chips=3, cracks=2, dead=.25, thick=10, thin=5.5)),
        (4, 5, stump(16, 15), lean(15, 1, 2), 10, dict(dead=.9, chips=1)),
        (21, 3, hammer(20, 50, 1.35, 9), lean(50, -13, 4, 2), 8, dict(chips=2, dead=.1, thick=11, thin=6)),
        (50, 0, three(34, 36, 60, 27, .42), lean(60, 2, 1, -2), 6, dict(chips=3, cracks=2, thick=13, thin=6)),
        (68, 6, slab(12, 24, 5, 0), lean(24, 9, 6), 50, dict(dead=.95)),
        (81, 1, split(24, 30, 55, .4, -.15, 1.1, .75), lean(55, -8, 5, 4), 28, dict(chips=2, thick=11, thin=5.5)),
        (93, 6, stump(13, 13), lean(13, 4, 5), 15, dict(dead=.7, chips=1))]
    L = [
        (-19, 3, hammer(16, 31, 1.4, 7), lean(31, -10, 3), 16, dict(chips=2, dead=.3)),
        (-3, 0, split(27, 38, 63, .42, -.1, 1.1, .75), lean(63, -8, -2, -4), -12, dict(chips=3, cracks=2, thick=12, thin=6)),
        (15, 6, stump(14, 15, .3, .2), lean(15, 2, 2), 10, dict(dead=.9, chips=1)),
        (25, 0, slab(18, 34, 9, 0, .75, 1.), lean(34, 13, -3), 6, dict(chips=2, cracks=1, dead=.15, thick=11, thin=6, furrows=.5)),
        (40, 5, slab(13, 32, 0, 7), lean(32, -13, 5), 35, dict(dead=.85)),
        (57, 0, three(30, 31, 61, 41, .45), lean(61, 6, 0, 4), 16, dict(chips=3, cracks=2, thick=12, thin=6)),
        (76, 4, stump(14, 17, .2, .3), lean(17, 4, 3), 25, dict(dead=.5, chips=1))]
    return U, L


def SPLINTERED():
    """C: as if something had burst in this mouth: broad broken plates, slid over each other like slates, with splinters driven in between them"""
    U = [
        (-44, 4, shard(17, 26, .2, .6, -1), lean(26, -12, 5), 18, dict(chips=2, thick=8, thin=4.2, dead=.5)),
        (-26, 0, plate(33, [(-1, 40), (-.82, 54), (-.42, 57), (-.30, 42), (-.05, 45), (.08, 30), (.48, 27), (.60, 37), (.94, 34)]), lean(57, -5, 1), -8, dict(chips=4, cracks=1, thick=10, thin=5)),
        (-3, 5, shard(14, 46, .3, .5, 1, .55), lean(46, 11, 6), 30, dict(chips=2, dead=.7, thick=7, thin=4.2)),
        (12, -1, plate(31, [(-1, 28), (-.86, 46), (-.60, 50), (-.50, 72), (-.06, 76), (.06, 58), (.32, 55), (.44, 35), (.82, 33), (1, 22)]), lean(76, -9, 0, 4), 8, dict(chips=4, cracks=1, twist=12, thick=11, thin=5.4)),
        (51, 0, plate(39, [(-1, 20), (-.82, 32), (-.56, 28), (-.42, 46), (-.08, 49), (.08, 38), (.36, 42), (.52, 22), (.76, 28), (1, 16)]), lean(49, 5, 0), 6, dict(chips=4, cracks=1, thick=10, thin=5)),
        (71, 4, shard(17, 60, .4, .5, -1, .55), lean(60, -13, 7, -3), 20, dict(chips=3, twist=-16, thick=8, thin=4.4, dead=.2)),
        (87, 1, plate(25, [(-1, 24), (-.7, 37), (-.2, 35), (-.05, 24), (.5, 27), (.9, 15)]), lean(37, 4, 5), 30, dict(chips=2, cracks=2, thick=9, thin=4.4))]
    L = [
        (-18, 3, shard(16, 31, .3, .55, 1), lean(31, -11, 3), 16, dict(chips=2, thick=8, thin=4.2, dead=.4)),
        (1, 0, plate(32, [(-1, 24), (-.85, 41), (-.45, 38), (-.32, 55), (.05, 59), (.18, 43), (.55, 40), (.68, 25), (.95, 28)]), lean(59, -7, -2, 3), -8, dict(chips=4, cracks=1, thick=10, thin=5)),
        (22, 5, shard(14, 38, .3, .5, -1, .5), lean(38, 12, 5), 28, dict(chips=2, dead=.7, thick=7, thin=4.2)),
        (33, -1, stump(23, 19, .1, .4, .3), lean(19, -2, -3), 8, dict(chips=2, thick=10, thin=5)),
        (56, 0, plate(31, [(-1, 30), (-.84, 36), (-.52, 33), (-.38, 50), (-.05, 48), (.10, 66), (.52, 70), (.66, 50), (.95, 46)]), lean(70, 8, 0, -3), 14, dict(chips=4, cracks=1, twist=10, thick=10, thin=5)),
        (75, 4, shard(15, 24, .2, .6, 1), lean(24, -9, 5), 30, dict(dead=.6, chips=1, thick=8, thin=4.2))]
    return U, L


H = .00062          # size of the net the teeth are cut from (m)
def lay(table, seed):
    U, L = table; out = []
    for up, rows in (('U', U), ('L', L)):
        for i, (x, back, line, path, turn, more) in enumerate(rows): out.append(Cut(line, **more).row(up, x, back, path, turn, seed=seed + i + (60 if up == 'L' else 0)))
    return sorted(out, key=lambda q: q.L < .035), H          # the big ones stand first; the small ones are pressed in beside them


ALL = dict(STRETCHED=lambda: lay(STRETCHED(), 11), FORKED=lambda: lay(FORKED(), 211), SPLINTERED=lambda: lay(SPLINTERED(), 411))
