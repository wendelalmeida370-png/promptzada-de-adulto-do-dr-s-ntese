# as três arcas dos prêmios, recortadas da fotografia da arca em 3D (celular, 390 de largo, a romana, fechada): python oficina/telas_arcas.py madeira|bronze|ouro FOTO.png → arte/telas/arca-<tipo>.webp
import sys
from PIL import Image, ImageDraw, ImageFilter
K=4; t,src=sys.argv[1:3]
im=Image.open(src).convert('RGB').resize((585,1266),3)
m=Image.new('L',(im.width*K,im.height*K)); d=ImageDraw.Draw(m)
P=[(66,539),(518,539),(526,570),(531,610),(535,660),(537,724),(541,726),(541,741),(537,743),(534,925),(530,934),(538,938),(536,946),(518,952),(492,950),(478,942),(480,931),(106,931),(107,942),(94,950),(70,952),(52,946),(48,938),(56,934),(52,925),(48,743),(44,741),(44,726),(48,724),(50,660),(54,610),(59,570)]
d.polygon([(x*K,y*K) for x,y in P],fill=255); d.ellipse([238*K,518*K,346*K,576*K],fill=255)
m=m.resize(im.size,3).filter(ImageFilter.GaussianBlur(.7))
o=im.point(lambda v:min(255,int(v*1.22))).convert('RGBA'); o.putalpha(m); o=o.crop((40,516,546,956)).resize((300,260),3); o.save('arte/telas/arca-%s.webp'%t,quality=86,method=6)
