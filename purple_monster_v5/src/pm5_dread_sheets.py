"""Scariness pass: before-and-after sheets (pictures from pm5_dread_view.py final / dread)"""
import os
import pm5_sheets as T
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'renders'); N = 'PURPLE MONSTER V5  -  SCARINESS REFINEMENT'; S = 'Same camera and same light in each pair. '
pair = lambda *v: [(f'pair_{k}_{n}', f'{t}: {w}') for n, w in v for k, t in (('final', 'Before'), ('dread', 'After'))]
if __name__ == '__main__':
    T.sheet(f'{O}/dread_1_before_and_after.png', N + ': before and after', S + 'High-detail sculpt, preview for approval; not the game model yet', [(1000, pair(('front', 'front'), ('q34', 'three-quarter')))])
    T.sheet(f'{O}/dread_2_face.png', N + ': face', S, [(800, pair(('face', 'front'), ('face34', 'three-quarter')))] )
    T.sheet(f'{O}/dread_3_night.png', N + ': at night', S + 'Forest, lit by a hand torch', [(860, pair(('torch', 'about 5 m away'))), (860, pair(('meet', 'about 3 m away, seen from a player\'s height'))), (860, pair(('torchface', 'close')))])
    T.sheet(f'{O}/dread_4_side_and_back.png', N + ': posture', S, [(1000, pair(('side', 'side'), ('back', 'back')))])
    T.sheet(f'{O}/dread_5_hands_and_hide.png', N + ': hands and hide', 'Same light in each pair. The pincers are the approved ones; only their colour and the way the arms hold them changed', [(760, pair(('clawr', 'its right hand'), ('clawrs', 'the same from the side'))), (760, pair(('chest', 'chest'), ('facelow', 'head from below')))])
