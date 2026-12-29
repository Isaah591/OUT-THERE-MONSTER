from grow import Tooth as T
def A():
    """OVERGROWN: the approved teeth never stopped growing; five long ones wander off in different directions, small ones are pushed in behind"""
    return [T('U',-45,20,[(-5,3,14),(-13,9,25)],back=8,twist=30,chips=1,tone=.4,end=(.5,.2)),
            T('U',-27,18,[(5,0,20),(3,4,42),(-6,12,60)],back=1,twist=60,crack=1,chips=2,taper=.15,belly=.15),
            T('U',-8,25,[(-4,1,12),(-7,-1,24)],back=0,twist=-35,flat=.5,chips=2,tone=.15,end=(-.35,.0),pits=1),
            T('U',3,11,[(4,2,13),(10,5,24)],back=9,twist=20,tone=.7),
            T('U',17,20.5,[(-8,-1,24),(-10,4,50),(-2,10,74)],back=0,twist=-50,crack=2,chips=2,taper=.18,belly=.10),
            T('U',31,12,[(-4,1,14),(-10,2,29)],back=9,twist=40,tone=.3,jag=.6),
            T('U',38,20,[(1,1,10),(2,1,20)],back=3,jag=1,tone=.5,end=(.5,.3)),
            T('U',54,23.5,[(4,3,18),(2,5,37)],back=3,grp=1,chips=2,pits=1,twist=20),
            T('U',73,18,[(8,1,22),(8,6,42),(-1,13,57)],back=1,grp=1,twist=70,taper=.16,crack=1),
            T('U',91,16,[(5,6,12),(14,12,21)],back=6,tone=.5),
            T('L',-17,18,[(-7,2,18),(-15,4,41)],back=5,twist=40,chips=2,taper=.2),
            T('L',-3,21,[(1,0,14),(3,0,29)],back=0,flat=.6,twist=35,jag=.7,tone=.3,collar=2,swell=1.2,sink=-3),
            T('L',8,12,[(-1,1,14),(-7,2,33)],back=7,tone=.6,twist=-30),
            T('L',19,19.5,[(-5,-1,20),(-13,0,42),(-12,3,62)],back=0,twist=-40,crack=1,chips=2,taper=.25),
            T('L',36,21,[(-2,1,12),(-6,1,26)],back=2,flat=.5,twist=-25,chips=1,tone=.2),
            T('L',46,11,[(3,2,12),(0,4,22)],back=8,tone=.5),
            T('L',58,18.5,[(5,-1,18),(13,0,34),(9,4,60)],back=0,kink=3,end=(-.4,.1),twist=60,crack=1,chips=1,taper=.17),
            T('L',75,17,[(1,1,14),(5,2,31)],back=3,tone=.45,jag=.6,collar=2,swell=1.2,sink=-3)]
def B():
    """CROWDED: far too many teeth, long flat slabs that look almost human, overlapping like loose shingles, turned and pushed out of line"""
    h=dict(tip=1.1,collar=2.2,swell=1.3); h2=dict(collar=1.5,swell=1.,sink=-1)
    return [T('U',-38,19,[(-3,0,14),(-10,1,31)],back=2,flat=.46,twist=-25,chips=2,end=(.35,0),**h),
            T('U',-26,20,[(4,-2,20),(6,-2,52)],back=0,flat=.46,twist=20,crack=2,chips=2,end=(-.3,0),**h),
            T('U',-7,21,[(-4,-1,12),(-3,-2,27)],back=-1,flat=.42,twist=-14,chips=2,end=(.3,.1),pits=1,**h),
            T('U',13,19,[(4,-1,24),(-6,0,59)],back=-1,flat=.50,twist=-22,crack=2,chips=2,end=(.4,0),**h),
            T('U',31,21,[(5,-2,12),(12,-3,29)],back=-2,flat=.42,twist=24,chips=3,end=(-.35,0),**h),
            T('U',52,20,[(1,-1,10),(4,-1,21)],back=0,flat=.46,twist=12,jag=.5,tone=.4,**h),
            T('U',70,20,[(7,-1,24),(5,3,53)],back=0,flat=.55,twist=38,crack=1,chips=2,end=(.35,0),**h),
            T('U',-16,16,[(-6,2,18),(-17,3,40)],back=4,flat=.5,twist=40,tone=.6,**h), T('U',2,15,[(5,3,18),(13,6,43)],back=5,flat=.6,twist=35,tone=.4,chips=1,**h),
            T('U',22,14,[(-1,3,14),(-4,5,33)],back=4,tone=.95,jag=.5,**h2), T('U',42,16,[(-3,2,16),(-9,3,39)],back=3,flat=.6,twist=-45,tone=.2,chips=2,**h),
            T('U',61,14,[(-4,2,18),(-13,4,44)],back=4,tone=.75,twist=30,**h2), T('U',82,17,[(4,0,14),(12,2,31)],back=0,flat=.5,twist=-30,tone=.3,**h),
            T('U',92,14,[(4,4,10),(9,8,18)],back=5,tone=.6), T('U',-50,14,[(-5,3,10),(-10,8,20)],back=8,flat=.7,tone=.6),
            T('L',-3,20,[(-3,-2,9),(-8,-2,20)],back=-1,flat=.44,twist=-16,chips=2,end=(.35,0),**h),
            T('L',16,20,[(-4,-1,18),(-10,0,41)],back=0,flat=.48,twist=-20,crack=2,chips=2,end=(-.4,0),**h),
            T('L',34,20,[(3,-2,8),(5,-2,18)],back=-1,flat=.42,twist=16,chips=2,tone=.3,pits=1,**h),
            T('L',53,19,[(4,-1,22),(12,0,53)],back=0,flat=.5,twist=26,crack=1,chips=2,end=(.35,0),**h),
             T('L',-12,15,[(5,0,14),(12,1,34)],back=2,tone=.6,chips=1,**h2),
            T('L',6,14,[(1,3,16),(4,6,38)],back=8,flat=.7,twist=35,tone=.3,**h2), T('L',25,12,[(0,2,12),(1,3,30)],back=5,jag=.8,tone=.95,**h2),
            T('L',43,14,[(-1,2,14),(-5,3,33)],back=5,twist=-35,tone=.4), T('L',65,15,[(-3,3,14),(-10,6,35)],back=8,tone=.75,flat=.7,**h2),
            T('L',71,17,[(4,1,12),(11,2,28)],back=3,flat=.5,twist=-30,**h), T('L',-22,15,[(-3,0,15),(-7,1,36)],back=-1,tone=.6,twist=40,**h2), T('L',81,14,[(1,1,12),(2,2,26)],back=4,tone=.6,**h2)]
def C():
    """BROKEN: snapped, split and rotted; bare roots and black stumps, three long survivors and wide gaps"""
    c=dict(collar=1.5,swell=1.2,sink=-3); j=dict(c,rough=1.6)
    return [T('U',-44,19,[(-4,3,9),(-7,5,17)],back=6,jag=1.4,tone=.9,pits=1),
            T('U',-27,20,[(2,0,24),(9,4,60)],back=1,twist=30,split=(.3,.55,6),crack=2,chips=3,tone=.25,taper=.12,pits=1,**j),
            T('U',-8,23,[(-3,0,10),(-6,0,24)],back=0,jag=1.7,end=(1.2,0),pits=2,tone=.7,**j),
            T('U',6,12,[(5,1,16),(8,3,36)],back=3,flat=.5,taper=.45,jag=.8,tone=.85,twist=60,**j),
            T('U',20,20,[(-3,-1,14),(-6,0,28)],back=0,jag=1.8,end=(-1.3,.2),crack=2,tone=.4,chips=2,**j),
            T('U',37,18,[(1,1,18)],back=1,jag=1.4,tone=1,pits=1,**j),
            T('U',54,23,[(1,0,18),(6,2,40)],back=1,split=(-.25,.22,10),jag=1.2,crack=2,chips=2,tone=.4,pits=1,**j),
            T('U',74,18,[(6,-1,24),(4,2,48),(-7,7,69)],back=0,crack=2,chips=4,taper=.18,twist=50,pits=2,**j),
            T('U',90,15,[(4,3,9),(7,5,16)],back=3,jag=1.4,tone=.9),
            T('L',-14,18,[(-4,0,14),(-9,1,30)],back=1,jag=1.6,end=(1.1,0),crack=1,tone=.55,chips=1,**j),
            T('L',-1,19,[(1,0,10),(2,0,22)],back=0,jag=1.4,tone=1,pits=1,**j),
            T('L',17,19.5,[(-6,-1,24),(-15,1,55)],back=0,split=(.5,.60,5),crack=2,chips=3,twist=-30,tone=.2,taper=.10,**j),
            T('L',33,12,[(4,1,12),(12,2,27)],back=2,flat=.5,taper=.4,jag=.8,tone=.8,twist=-50,**j),
            T('L',45,19,[(1,1,10)],back=1,jag=1.6,tone=1,end=(.8,.2)),
            T('L',60,19,[(3,-1,18),(8,1,38)],back=0,crack=2,chips=5,pits=1,jag=1.6,end=(-.8,.1),tone=.45,twist=40,**j),
            T('L',76,15,[(1,1,12),(2,2,25)],back=2,jag=1.3,tone=.8,**j)]
def D():
    """MALFORMED: teeth that grew into each other, forked, corkscrewed or came up sideways"""
    return [T('U',-47,17,[(-3,3,10),(-9,9,19)],back=8,tone=.5,twist=30),
            T('U',-30,17,[(-2,1,20),(-9,6,49)],back=1,grp=2,taper=.25,crack=1,twist=30,chips=1),
            T('U',-19,21,[(5,-1,18),(15,0,36)],back=0,grp=2,taper=.12,chips=2,pits=1,end=(.5,0)),
            T('U',0,17,[(2,-3,9),(10,-6,17),(23,-7,19)],back=0,twist=30,tone=.35,chips=2,taper=.12,kink=1.2),
            T('U',21,19,[(-7,2,20),(5,5,40),(-4,9,63)],back=3,twist=170,crack=1,taper=.28,chips=1),
            T('U',46,18,[(-6,0,14),(-14,1,27)],back=2,grp=1,tone=.3,chips=1,taper=.2),
            T('U',58,23,[(1,-2,13),(3,-2,24)],back=0,grp=1,pits=1,end=(.3,.2),tone=.45),
            T('U',73,19,[(5,0,16),(12,2,30),(5,8,52)],back=1,kink=2.6,grp=1,twist=60,taper=.18,crack=1,belly=.12),
            T('U',91,15,[(6,3,8),(16,8,12)],back=5,tone=.6),
            T('L',-23,15,[(-3,1,14),(3,2,34)],back=3,tone=.4,twist=-40),
            T('L',-7,16,[(-6,-1,9),(-17,-1,16)],back=1,tone=.3,twist=30,chips=1),
            T('L',9,19,[(-4,-1,18),(-11,0,36)],back=0,grp=3,chips=2,taper=.12),
            T('L',20,20,[(1,-1,20),(10,1,47)],back=0,grp=3,twist=50,taper=.28,crack=1),
            T('L',38,13,[(4,2,9),(3,3,17)],back=5,tone=.7,jag=.6),
            T('L',48,14,[(-4,1,12),(-12,2,23)],back=1,tone=.4,flat=.6,twist=-30),
            T('L',60,20,[(5,-1,16),(13,0,27),(8,4,48)],back=0,twist=75,kink=3,end=(.5,.2),belly=.10,taper=.15,crack=1,chips=1),
            T('L',84,14,[(5,0,11),(6,2,26)],back=2,tone=.5,collar=2,swell=1.2,sink=0)]
ALL=dict(A=A,B=B,C=C,D=D)
