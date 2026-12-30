"""the treatments (tools: hide.py). All lengths in metres"""
import numpy as np; from hide import step
T,RA,LA,RL,LL=(0,),(1,),(2,),(3,),(4,)
def taut(s):
    """1: thin dry hide drawn tight over sinew and bone; the bundles below press through"""
    s.h+=.45*s.a*step(s.v[:,2],.1,.3); j=s.near_joint(); quiet=step(s.noise(.16,0),-.5,.6)
    s.crease(s.cells(.115,.022,11,keep=.18,wob=.40,k=22),.0068,.0036,where=.40+.60*quiet,dark=.80,plate=.0024,sharp=1.15)          # bundles
    s.crease(s.cells(.050,.0095,13,keep=.10,wob=.5),.0026,.0017,where=.45+.55*np.maximum(quiet,j),dark=.50)          # lines of pull
    s.crease(s.cells(.013,.0062,12,keep=.2,wob=.35),.0012,.0012,where=.5+.5*j,dark=.35)          # fine net
    s.folds(5,.0075,.0032); s.pale+=.70*s.bone; w=s.wounds(.0065); s.bare(w,.0085)
    s.scar('F',[(.15,1.46),(.07,1.40),(.045,1.29)],T); s.scar('B',[(.20,1.92),(.06,1.80),(-.10,1.74)],T,wide=.0075,high=.0042); s.rake('R',[(.10,1.92),(.00,1.72)],RA)
def old(s):
    """2: thick old hide, creased into plates like an elephant's or a rhinoceros's"""
    s.h+=.24*s.a*step(s.v[:,2],.1,.3); j=s.near_joint(); size=step(s.noise(.20,0),-.6,.6)
    s.crease(s.cells(.058,.032,21,keep=.12,wob=.45),.0090,.0036,where=.50+.50*np.maximum(j,size),dark=.92,plate=.0026,sharp=1.15)
    s.crease(s.cells(.025,.0145,23,keep=.08,wob=.45),.0036,.0021,where=.55+.45*np.maximum(j,1-size),dark=.62,plate=.0008)
    s.crease(s.cells(.012,.0078,22,keep=.2,wob=.4),.0013,.0013,dark=.38)
    s.folds(8,.0130,.0046,roll=.28); s.pale+=.35*s.bone; w=s.wounds(.0110); s.bare(w,.0090)
    s.scar('F',[(-.20,1.90),(-.12,1.80),(-.10,1.70)],T); s.scar('L',[(-.12,1.80),(-.02,1.72),(-.08,1.62)],LA); s.scar('F',[(.30,.98),(.22,.90),(.20,.80)],LL)
def scarred(s):
    """3: leathery hide with a history: torn open to the sinew, claw marks, healed gashes"""
    s.h+=.32*s.a*step(s.v[:,2],.1,.3); j=s.near_joint(); quiet=step(s.noise(.14,2),-.4,.6)
    s.crease(s.cells(.085,.024,42,keep=.12,wob=.45,k=18),.0058,.0031,where=.48+.52*quiet,dark=.65,plate=.0016)
    s.crease(s.cells(.030,.0125,40,keep=.10,wob=.5),.0034,.0019,where=.52+.48*np.maximum(j,quiet),dark=.55,plate=.0009); s.crease(s.cells(.014,.0072,41,keep=.15,wob=.4),.0014,.0013,where=.55+.45*j,dark=.40)
    s.folds(5,.0080,.0034); s.pale+=.45*s.bone
    for a in (('L',(-.06,1.71),.10,.040,T),('F',(.385,1.98),.09,.038,LA),('F',(-.50,1.80),.12,.036,RA),('B',(-.22,1.90),.12,.045,T),('B',(.09,1.58),.10,.034,T),('F',(.50,1.40),.10,.034,LA),('F',(-.20,1.02),.14,.044,RL),('B',(.24,.95),.15,.046,LL),('B',(-.33,.52),.13,.044,RL),('R',(.10,1.62),.09,.036,T),('L',(.05,1.18),.10,.040,LL)): s.open(*a)
    w=s.wounds(.0022,want=.55); s.bare(w,.0135,lip=.0036)
    s.rake('F',[(-.27,1.98),(-.17,1.86),(-.09,1.72)],T,n=4,gap=.034,deep=.0100,wide=.0052); s.rake('B',[(.26,1.98),(.10,1.80),(-.03,1.62)],T,n=4,gap=.038,deep=.0100,wide=.0055); s.rake('L',[(-.10,1.98),(.02,1.80),(-.04,1.64)],LA,n=3,gap=.034,deep=.0090); s.rake('F',[(.33,1.05),(.24,.86)],LL,n=3,gap=.032,deep=.0085); s.rake('R',[(.08,1.02),(-.04,.84)],RL,n=3,deep=.0085)
    s.scar('F',[(.13,1.50),(.05,1.42),(-.06,1.40),(-.10,1.31)],T,wide=.0080,high=.0046); s.scar('R',[(.12,2.02),(.0,1.95),(-.12,1.97)],RA,wide=.0075,high=.0042); s.scar('F',[(-.30,.56),(-.36,.44),(-.34,.32)],RL); s.scar('F',[(.16,1.93),(.22,1.80),(.15,1.68)],T,wide=.005); s.scar('B',[(-.24,1.88),(-.15,1.78),(-.17,1.62)],T,wide=.0075,high=.0042); s.scar('B',[(-.30,.62),(-.40,.45)],RL)
