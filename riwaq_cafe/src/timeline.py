"""3D-story time -> film time. Every entry (story time, seconds, name) is a screen or a 'plan' shot inserted before that moment."""
INS=[(28,7.5,'risks'),(28,7.5,'costs'),(32,10,'network'),(36,5,'A1'),(57,10,'resources'),(57,2.5,'B1'),(66,2.5,'B2'),(74,2.5,'B3'),(82,2.5,'A3'),(106,2.5,'B5'),(120,2.5,'C1'),(129,2.5,'C4'),(137,2.5,'E3'),(146,2.5,'E4')]
END=177.5+sum(d for _,d,_ in INS)
# state of the site, landing point of the activity box, frames
PLAN={'A1':(36.0,(5,3.4,3.1)),'B1':(57.02,(4.6,3.2,.05)),'B2':(66.02,(9.6,3.2,.9)),'B3':(74.02,(8.6,5.6,.05)),'A3':(82.02,(7.6,5.2,.05)),'B5':(110.22,(3.2,2.4,.05)),'C1':(120.02,(8.6,2.4,.6)),'C4':(129.02,(7.4,1.2,.05)),'E3':(137.02,(5,2.6,.05)),'E4':(146.05,(5,-1.0,.05))}
def fwd(t): return t+sum(d for p,d,_ in INS if t>=p-.05)
def inv(x): # film time -> (story time, insert name or None, seconds into it)
    o=0
    for p,d,n in INS:
        if x<p+o: return x-o,None,0
        if x<p+o+d: return p,n,x-p-o
        o+=d
    return x-o,None,0
