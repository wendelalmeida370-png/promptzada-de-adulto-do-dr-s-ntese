# The SVG of qa/visual/planta-desenho.js painted to a PNG with skia-python (its own SVG reader draws no text): rect, circle,
# polyline and text, inside nested <svg> with a viewBox. python3 planta-png.py EM.svg SAIDA.png PX_POR_METRO
import sys, xml.etree.ElementTree as ET
import skia
src, out, px = sys.argv[1], sys.argv[2], float(sys.argv[3])
root = ET.parse(src).getroot()
W, H = int(root.get('width')), int(root.get('height'))
su = skia.Surface(W, H); c = su.getCanvas(); c.scale(px, px)
faces = {b: skia.Typeface('DejaVu Sans', skia.FontStyle.Bold() if b else skia.FontStyle.Normal()) for b in (0, 1)}
def col(s, a=1.0):
    s = s.lstrip('#'); s = ''.join(q * 2 for q in s) if len(s) == 3 else s
    return skia.Color(int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), int(255 * a))
def g(e, k, d=0.0): return float(e.get(k, d))
def paints(e):
    f = e.get('fill')
    if f and f != 'none': yield skia.Paint(Color=col(f, g(e, 'fill-opacity', 1)), AntiAlias=True)
    if e.get('stroke'): yield skia.Paint(Color=col(e.get('stroke')), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=g(e, 'stroke-width', 0.03))
def draw(e):
    t = e.tag.split('}')[-1]
    if t == 'svg':
        c.save(); vb = [float(q) for q in e.get('viewBox').split()]
        c.translate(g(e, 'x'), g(e, 'y')); c.clipRect(skia.Rect.MakeWH(vb[2], vb[3])); c.translate(-vb[0], -vb[1])
        for k in e: draw(k)
        c.restore()
    elif t == 'rect':
        for p in paints(e): c.drawRect(skia.Rect.MakeXYWH(g(e, 'x'), g(e, 'y'), g(e, 'width'), g(e, 'height')), p)
    elif t == 'circle':
        for p in paints(e): c.drawCircle(g(e, 'cx'), g(e, 'cy'), g(e, 'r'), p)
    elif t == 'polyline':
        pts = [tuple(map(float, q.split(','))) for q in e.get('points').split()]; pa = skia.Path(); pa.moveTo(*pts[0])
        for q in pts[1:]: pa.lineTo(*q)
        for p in paints(e): c.drawPath(pa, p)
    elif t == 'text':
        # (laid at the picture's own pixels: a font of a fifth of a unit is hinted to nothing)
        s = g(e, 'font-size') * px; f = skia.Font(faces[1 if e.get('font-weight') == 'bold' else 0], s); w = f.measureText(e.text or ''); c.save(); x, y = g(e, 'x'), g(e, 'y')
        if (e.get('transform') or '').startswith('rotate'):
            a, rx, ry = [float(q) for q in e.get('transform')[7:-1].split()]; c.translate(rx, ry); c.rotate(a); c.translate(-rx, -ry); y += s / px * 0.35
        c.translate(x, y); c.scale(1 / px, 1 / px); dx = -w / 2 if e.get('text-anchor') == 'middle' else 0
        if e.get('stroke'): c.drawString(e.text or '', dx, 0, f, skia.Paint(Color=col(e.get('stroke'), 0.85), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=g(e, 'stroke-width') * px))
        c.drawString(e.text or '', dx, 0, f, skia.Paint(Color=col(e.get('fill', '#000')), AntiAlias=True)); c.restore()
for k in root: draw(k)
su.makeImageSnapshot().save(out, skia.kPNG)
