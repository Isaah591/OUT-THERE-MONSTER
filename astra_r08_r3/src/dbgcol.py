"""form_body with its labels as colours, for the clay pictures"""
import numpy as np, os, sys
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/work/'
for n in sys.argv[1:] or ['body']:
    z = dict(np.load(W + f'form_{n}.npz')); d, r, fl = z['d'], z['r'], z['fl']; raw = (r < .006) & (r < d + .004); c = np.full((len(d), 3), (.30, .27, .24)); c[d < -.007] = (.10, .07, .06); c[fl > .4] = (.20, .025, .02); c[raw] = (.24, .04, .03); np.savez(W + f'dbg_{n}.npz', V=z['V'], Q=z['Q'], col=c)
