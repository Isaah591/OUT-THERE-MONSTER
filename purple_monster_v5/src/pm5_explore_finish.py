"""Exploration, second half: colour and the original's pose.    python pm5_explore_finish.py KIND          reads q_x_KIND, sk_x_KIND and writes s_x_KIND in model/work"""
import sys
import pm5_explore_base as X
if __name__ == '__main__': k = X.W + '/%s_x_' + sys.argv[1] + '.npz'; X.finish(k % 'q', k % 'sk', k % 's')
