"""Purple Monster V5, Design 1 after the polish: labelled sheets (pictures from pm5_preview.py final ...)"""
import os
import pm5_sheets as T
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'renders'); N = 'PURPLE MONSTER V5  -  DESIGN 1, POLISHED'
if __name__ == '__main__':
    T.sheet(f'{O}/final_1_front_and_three_quarter.png', N, 'High-detail sculpt, preview for approval; not the game model yet', [(1100, [('final_front', 'Front'), ('final_q34', 'Three-quarter, from its right'), ('final_q34l', 'Three-quarter, from its left')])])
    T.sheet(f'{O}/final_2_sides_and_back.png', N + ': sides and back', 'The same light in all pictures', [(1100, [('final_side', 'Its right side'), ('final_sidel', 'Its left side'), ('final_back', 'Back')])])
    T.sheet(f'{O}/final_3_shoulders.png', N + ': shoulders', 'One torn layer of hide runs from the nape over both shoulders', [(640, [('final_shoulderr', 'Its right shoulder, front'), ('final_shoulderl', 'Its left shoulder, front')]), (640, [('final_shoulderrb', 'Its right shoulder, back'), ('final_shoulderlb', 'Its left shoulder, back')])])
    T.sheet(f'{O}/final_4_hands_and_head.png', N + ': hands and head', 'Hooked pincers and face as approved, in the darker colours', [(760, [('final_clawr', 'Its right hand, front'), ('final_clawrs', 'Its right hand, side'), ('final_clawl', 'Its left hand, front'), ('final_face', 'Head')])])
    T.sheet(f'{O}/final_5_night.png', N + ': at night', 'Forest, lit by a hand torch', [(1000, [('final_torch', 'Whole body')]), (1000, [('final_torchnear', 'Closer')])])
    T.sheet(f'{O}/final_6_before_and_after.png', N + ': before and after', 'Same views. Left: the hand preview; right: after the clean-up, in the new colours', [(900, [('hands_twin_front', 'Before'), ('final_front', 'After'), ('hands_twin_q34', 'Before'), ('final_q34', 'After')])])
