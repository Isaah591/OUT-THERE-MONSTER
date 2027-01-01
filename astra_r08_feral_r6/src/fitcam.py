"""the camera of the picture from the game (two figures, one camera), and the size of the head in it.  Worked out on the rods, toes, shoulders and arm ends of the game model; the head was then fitted on its own as a scaled, turned and shifted copy."""
import numpy as np
F, W, H = 1320.2, 2000, 1293                                  # focal length and picture size in pixels
PITCH, ROLL = 0.1860, -0.0038
FIG = dict(right=(-0.2335, [1.6453, 1.3199, 6.1769], (945, 240, 720, 860)), left=(-0.1020, [-1.0581, 1.3195, 6.0456], (215, 240, 780, 890)))       # turn of the figure, its place before the camera, the part of the picture (x, y, width, height)
HEAD = dict(scale=0.7489, turn=[-0.0908, 0.0180, 0.1431], shift=[-0.1478, -0.0805, 0.0330], about=[-0.0100, -0.6200, 2.2000])


def rot(v):
    from scipy.spatial.transform import Rotation as Q
    return Q.from_rotvec(v).as_matrix()


def head(X):
    """points of the older head -> where they are in the game"""
    c = np.array(HEAD['about']); return (np.atleast_2d(X) - c) * HEAD['scale'] @ rot(HEAD['turn']).T + c + HEAD['shift']


def camera(fig):
    """eye, axes (right, down, forward) in the model's own space"""
    yaw, t, box = FIG[fig]; A = rot([PITCH, 0, ROLL]) @ np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float) @ rot([0, 0, yaw]); return -A.T @ np.array(t), A, box
