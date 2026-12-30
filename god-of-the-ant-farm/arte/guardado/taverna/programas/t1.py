from provaN import *
c=nortec()
import time
t=time.time()
q=sys.argv[1:] or ['porta','rua','dois','dentro']
W,H,S=640,360,8
if 'porta' in q: vis(c,(4.65,-.35,1.62),(4.55,8,1.42),84,W,H,S,nome='tN-porta')
if 'rua' in q: vis(c,(8.6,-6.0,1.75),(3.7,2.0,1.85),58,W,H,S,nome='tN-rua',me=.05,fumo=None)
if 'dois' in q: vis(c,(4.60,3.95,1.24),(1.35,2.55,1.22),66,W,H,S,nome='tN-dois')
if 'dentro' in q: vis(c,(4.2,1.0,1.60),(6.6,4.2,1.75),84,W,H,S,nome='tN-dentro')
