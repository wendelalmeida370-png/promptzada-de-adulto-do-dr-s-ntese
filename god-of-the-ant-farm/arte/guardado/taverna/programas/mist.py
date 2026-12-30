import sys; sys.path.insert(0,'.')
from figT import *
import numpy as np,time
from PIL import Image
t0=time.time()
h=lambda x:x[:458,:].reshape(229,2,408,2,3).mean((1,3))
o=np.load('arq/velhas/L-egipcio-porta-antes-1611.npy').astype(np.float32); p=np.load('fin/AP-egipcio-porta.npy').astype(np.float32); a=np.load('fin/AC-egipcio-porta.npy').astype(np.float32); O,P_,A_=h(o),h(p),h(a)
W3=lambda r,g,b:np.array((r,g,b),np.float32)
C=((.80,W3(.06,.8,5.0),W3(.02,.15,.7),.13),(.95,W3(.04,.8,5.4),W3(.02,.15,.7),.15),(.80,W3(.0,.6,4.2),W3(.02,.15,.7),.12),(.90,W3(.0,.9,6.2),W3(.02,.18,.8),.15))
if __name__=='__main__':
    T=Image.new('RGB',(2*612,2*346))
    for i,(kq,kp,ka,me) in enumerate(C):
        np.save('fin/t%d.npy'%i,(O*kq+P_*kp+A_*ka).astype(np.float16)); fecho('t%d'%i,sai='fin/P-t%d'%i,me=me,comp=.95,sat=1.0); T.paste(Image.open('fin/P-t%d.png'%i).convert('RGB').resize((608,342)),((i%2)*612,(i//2)*346))
    T.save('fin/x1.jpg',quality=90); print('%.0f s'%(time.time()-t0))
