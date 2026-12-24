# aperta os relevos (*-r.jpg) para a página pesar menos: o relevo não tem cor de ninguém, e a olho não se vê a diferença.
#   py.sh oficina/aperta.py [qualidade=66]     só grava se poupar 12 % ou mais (rodar duas vezes não estraga)
import glob, io, os, sys
from PIL import Image, JpegImagePlugin
q = int(sys.argv[1]) if len(sys.argv) > 1 else 66
raiz = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'arte'); a = d = n = 0
for f in glob.glob(os.path.join(raiz, '**', '*-r.jpg'), recursive=True):
    im = Image.open(f); t0 = os.path.getsize(f); a += t0
    if sum(im.quantization[0]) / 64 > 30: d += t0; continue                     # (já foi apertado)
    s = JpegImagePlugin.get_sampling(im); b = io.BytesIO(); im.save(b, 'JPEG', quality=q, subsampling=s if s >= 0 else 0, optimize=True, progressive=True)
    if len(b.getvalue()) < t0 * .88: open(f, 'wb').write(b.getvalue()); n += 1; d += len(b.getvalue())
    else: d += t0
print('%d relevos: de %.1f para %.1f MB' % (n, a / 1e6, d / 1e6))
