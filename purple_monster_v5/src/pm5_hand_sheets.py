"""Purple Monster V5: labelled sheets of the claw hands (pictures from pm5_preview.py hands_twin | hands_scythe | hands_rake)"""
import os
import pm5_sheets as T
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'renders'); D = (('twin', '1  Hooked pincer'), ('scythe', '2  Scythe'), ('rake', '3  Fused talons'))
if __name__ == '__main__':
    views = (('clawr', 'right hand, front'), ('clawrs', 'right hand, side'), ('clawl', 'left hand, front'), ('clawls', 'left hand, side'))
    T.sheet(f'{O}/hands_1_front_and_side.png', 'PURPLE MONSTER V5  -  PREVIEW: hands without fingers', 'Three designs on the unchanged body, each from the front and the side', [(620, [(f'hands_{d}_{v}', f'{n}: {w}') for v, w in views]) for d, n in D])
    T.sheet(f'{O}/hands_2_whole_body.png', 'PURPLE MONSTER V5  -  PREVIEW: the three designs on the whole body', 'Head, body, arms, legs and skin are the same in all pictures', [(1000, [('fibre_front', 'Before: fingers')] + [(f'hands_{d}_front', n) for d, n in D])])
    T.sheet(f'{O}/hands_3_design_1.png', 'PURPLE MONSTER V5  -  PREVIEW: design 1 all round', 'Hooked pincer', [(1050, [('hands_twin_front', 'Front'), ('hands_twin_q34', 'Three-quarter'), ('hands_twin_side', 'Its right side'), ('hands_twin_sidel', 'Its left side')])])
    T.sheet(f'{O}/hands_4_night.png', 'PURPLE MONSTER V5  -  PREVIEW: design 1 at night', 'Hooked pincer, lit by a hand torch', [(1000, [('hands_twin_torch', 'Night')])])
