"""ASTRA R08, feral rework, sixth round: the mouth at work, in pictures.  The jaw bone of the finished Blender file is turned; nothing else is touched.
    python g_series.py FILE.blend NAME LIGHT HEIGHT SAMPLES "ANGLES" VIEW...      -> work/view/NAME_LIGHT_VIEW_ANGLE.png     (degrees of opening: 0 = shut)
LIGHT may be day, night or parts (daylight, every part in one plain colour, so that one sees what belongs to which jaw)"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import g_view as A, bpy  # noqa: E401,E402
import heads as HD  # noqa: E402
import r_look as L  # noqa: E402
PARTS = dict(HeadSkull=(.30, .33, .38), TeethUpper=(.10, .36, .78), HeadJaw=(.36, .20, .08), TeethLower=(.95, .42, .05), HeadMuscles=(.40, .07, .09), Eyes=(.8, .02, .02), HeadRods=(.12, .12, .13))
if __name__ == '__main__':
    f, name, light, h, n, angles = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), [float(a) for a in sys.argv[6].split()]; sc = A.load(f); jaw = bpy.data.objects['AstraFeral_Rig'].pose.bones['Jaw']
    if light == 'parts':
        for o in bpy.data.objects:
            if o.type == 'MESH': k = o.name.split('_')[-1]; m = L.plain('part_' + k, PARTS.get(k, (.13, .125, .12)), 0); o.data.materials.clear(); o.data.materials.append(m)
    for a in angles:
        jaw.rotation_euler.x = math.radians(a - HD.SHUT); bpy.context.view_layer.update()
        for v in sys.argv[7:]: A.shoot(sc, 'day' if light == 'parts' else light, v, h, n, f'{ROOT}/work/view/{name}_{light}_{v}_{a:g}', int(os.environ.get('THREADS', 2)))
