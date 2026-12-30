from provaN import *
from primG import *
if __name__=='__main__':
    q=sys.argv[1].split(','); W,H,S=[int(v) for v in (sys.argv[2] if len(sys.argv)>2 else '320,180,8').split(',')]
    c=prim(); FP_=(.006,.09,.8,2.6,.6,1.1,7.4,7.7,.62,.60,.62,.0)
    if 'porta' in q: vis(c,(4.0,.72,1.27),(4.0,8,.45),84,W,H,S,nome='tP-porta',fumo=FP_,me=.07)
    if 'rua' in q: vis(c,(.6,-6.2,1.75),(4.1,2.5,1.35),58,W,H,S,nome='tP-rua',me=.05,fumo=None)
    if 'dois' in q: vis(c,(4.0,3.15,.18),(1.6,2.75,.10),66,W,H,S,nome='tP-dois',fumo=FP_)
