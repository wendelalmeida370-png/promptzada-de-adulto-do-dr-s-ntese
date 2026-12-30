import numpy as np,parede_pintor as pp
o=pp.faz(1500); print(o.shape); np.save('tex_branca_n.npy',o.astype(np.float16))
