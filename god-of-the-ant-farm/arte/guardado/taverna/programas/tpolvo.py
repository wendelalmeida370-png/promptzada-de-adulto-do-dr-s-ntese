import primG,numpy as np,time
from PIL import Image
t=time.time(); a=primG.polvo_folha(1800,620); print(a.shape,a[...,:3].mean((0,1)),time.time()-t, primG.LI_)
Image.fromarray(np.uint8(np.clip(a[...,:3],0,1)*255)).save('fin/x.jpg',quality=88)
