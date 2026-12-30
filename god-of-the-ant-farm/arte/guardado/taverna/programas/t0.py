import resource,time
from provaN import *
u=lambda:resource.getrusage(resource.RUSAGE_SELF).ru_utime
a=u(); c=nortec(); b=u(); print('modelo',b-a); t=time.time()
vis(c,(4.60,3.95,1.24),(1.35,2.55,1.22),66,320,180,6,nome='x-dois'); print('cpu',u()-b,'relogio',time.time()-t)
