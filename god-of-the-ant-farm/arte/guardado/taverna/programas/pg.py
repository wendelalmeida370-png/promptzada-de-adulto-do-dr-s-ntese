import parede_pintor as p,numpy as np
from PIL import Image
for n,nua in (('branca',0),('nua',1)):
    o=p.faz(1500,nua); np.save('tex_%s_p.npy'%n,o.astype(np.float16)); print(n,o.shape)
