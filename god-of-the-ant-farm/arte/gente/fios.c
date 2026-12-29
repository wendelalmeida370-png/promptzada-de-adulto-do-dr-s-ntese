/* fios.c: the hair's loops (fios.py builds it): the strands drawn one by one in a picture finer than it will be kept, the picture
   reduced, and the sheet of her hair stretched over the ear. Plain C, no library. */
#include <math.h>
typedef float f;
static f mn(f a, f b) { return a < b ? a : b; }
static f mx(f a, f b) { return a > b ? a : b; }

/* P (n, k, 5): x, y in points of the picture kept, half width, depth (1: on top), lean; num (n): the number of each strand. The picture is
   W x H, sx and sy times finer; volta: it closes on itself across. Z, I, K: depth, number and lean of the strand in front */
void risca(const f*P, const f*num, long n, long k, long W, long H, long sx, long sy, long volta, f*Z, f*I, f*K) {
  long w = W*sx, h = H*sy; f ix = 1.f/sx, iy = 1.f/sy;
  for (long j = 0; j < n; j++) for (long i = 0; i + 1 < k; i++) { const f *a = P + 5*(j*k + i), *b = a + 5; f r = mx(a[2], b[2]); if (!(r > 0)) continue;
    f dx = b[0] - a[0], dy = b[1] - a[1], l2 = mx(dx*dx + dy*dy, 1e-9f); long x0 = (long)floorf((mn(a[0], b[0]) - r)*sx), x1 = (long)ceilf((mx(a[0], b[0]) + r)*sx), y0 = (long)floorf((mn(a[1], b[1]) - r)*sy), y1 = (long)ceilf((mx(a[1], b[1]) + r)*sy);
    if (y0 < 0) y0 = 0; if (y1 > h - 1) y1 = h - 1; if (!volta) { if (x0 < 0) x0 = 0; if (x1 > w - 1) x1 = w - 1; }
    for (long y = y0; y <= y1; y++) { f py = (y + .5f)*iy - a[1]; for (long x = x0; x <= x1; x++) { f px = (x + .5f)*ix - a[0], t = mn(1, mx(0, (px*dx + py*dy)/l2)), ex = px - t*dx, ey = py - t*dy, q = a[2] + t*(b[2] - a[2]), d2 = ex*ex + ey*ey; if (d2 >= q*q) continue;
      f z = a[3] + t*(b[3] - a[3]) + .10f*sqrtf(1 - d2/(q*q)); long c = y*w + (volta ? ((x % w) + w) % w : x); if (z > Z[c]) { Z[c] = z; I[c] = num[j]; K[c] = a[4] + t*(b[4] - a[4]); } } } } }

/* the picture kept: O (H, W, 4) = depth, number, lean (each a mean over what is covered) and how much is covered */
void reduz(const f*Z, const f*I, const f*K, long W, long H, long sx, long sy, f*O) {
  for (long y = 0; y < H; y++) for (long x = 0; x < W; x++) { f z = 0, i = 0, k = 0, c = 0; for (long b = 0; b < sy; b++) for (long a = 0; a < sx; a++) { long q = (y*sy + b)*W*sx + x*sx + a; if (Z[q] > -5) { c++; z += Z[q]; i += I[q]; k += K[q]; } }
    f *o = O + 4*(y*W + x); f s = c > 0 ? 1/c : 0; o[0] = z*s; o[1] = i*s; o[2] = k*s; o[3] = c/(sx*sy); } }

/* a skin stretched over what stands in its way: u (a, b) >= ob; wa, wb: its pull along each side; frouxa: how soon it lets go. The two ends of b hold it at nothing, and so does the last row of a */
void estica(f*u, const f*ob, const f*wa, const f*wb, long a, long b, f frouxa, long voltas) {
  for (long v = 0; v < voltas; v++) for (long c = 0; c < 2; c++) for (long i = 0; i < a - 1; i++) for (long j = 1; j < b - 1; j++) { if (((i + j) & 1) != c) continue; long q = i*b + j; f A = wa[q], B = wb[q], cima = u[(i ? q - b : q + b)], x = (A*(u[q + b] + cima) + B*(u[q + 1] + u[q - 1]))/(2*A + 2*B + frouxa); x = u[q] + 1.8f*(x - u[q]); u[q] = mx(0, mx(x, ob[q])); } }
