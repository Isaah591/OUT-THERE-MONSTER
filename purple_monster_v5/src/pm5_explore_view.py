"""Exploration: one approach from exactly the cameras and light of pm5_mass_view.py, close views on the spots used for the original (head, hands and stance are at the same place in all of them).
    python pm5_explore_view.py KIND view,view HEIGHT SAMPLES [GAIN] [clay]        KIND x_frame, x_sunk, x_hulk, x_bound  -> model/work/renders/body_KIND_view.png"""
import os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pm5_mass_view.py')
if __name__ == '__main__': exec(compile(open(p).read().replace('q = NEAR[kind]', "q = NEAR['dread']"), p, 'exec'))
