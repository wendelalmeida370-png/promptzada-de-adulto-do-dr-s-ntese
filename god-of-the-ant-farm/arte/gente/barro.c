/* barro.c: the clay studio's two loops (barro.py builds it): what each point of a model sees of the sky, direction by direction, and the
   picture's z-buffer. Plain C, no library; the directions are shared between the threads. */
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float f;
/* triangles of S (x, y in pixels, z the smaller the nearer) into Z; T and the two weights when asked */
void traca(const f*S, const int*F, long nf, long w, long h, f*Z, int*T, f*B) {
  for (long t = 0; t < nf; t++) { const f *a = S + 3*F[3*t], *b = S + 3*F[3*t+1], *c = S + 3*F[3*t+2];
    f bx = b[0]-a[0], by = b[1]-a[1], cx = c[0]-a[0], cy = c[1]-a[1], q = bx*cy - by*cx; if (!(fabsf(q) > 1e-7f)) continue; q = 1/q;
    f x0 = fminf(a[0], fminf(b[0], c[0])), x1 = fmaxf(a[0], fmaxf(b[0], c[0])), y0 = fminf(a[1], fminf(b[1], c[1])), y1 = fmaxf(a[1], fmaxf(b[1], c[1]));
    if (x1 < 0 || y1 < 0 || x0 >= w || y0 >= h) continue; long i0 = x0 < 0 ? 0 : (long)x0, i1 = x1 > w-1 ? w-1 : (long)x1, j0 = y0 < 0 ? 0 : (long)y0, j1 = y1 > h-1 ? h-1 : (long)y1;
    for (long j = j0; j <= j1; j++) for (long i = i0; i <= i1; i++) { f dx = i+.5f-a[0], dy = j+.5f-a[1], u = (dx*cy - dy*cx)*q, v = (bx*dy - by*dx)*q; if (u < -1e-5f || v < -1e-5f || u+v > 1.00001f) continue;
      f z = a[2] + u*(b[2]-a[2]) + v*(c[2]-a[2]); long k = j*w+i; if (z < Z[k]) { Z[k] = z; if (T) { T[k] = (int)t; B[2*k] = u; B[2*k+1] = v; } } } } }
/* O[i*nd + d] = 255 · seen · cos, for each point i (V, N; the model of radius R round its centre) and direction d (D, unit); folga: how far a point must be behind to be in the shade */
void veus(const f*V, const f*N, long nv, const int*F, long nf, const f*D, long nd, long res, f R, f folga, unsigned char*O) {
  #pragma omp parallel num_threads(2)
  { f *S = malloc(sizeof(f)*3*nv), *Z = malloc(sizeof(f)*res*res);
    #pragma omp for schedule(dynamic, 8)
    for (long d = 0; d < nd; d++) { const f *L = D + 3*d; f ux = fabsf(L[1]) > .9f ? 1 : 0, uy = ux ? 0 : 1; f a[3] = { uy*L[2], -ux*L[2], ux*L[1] - uy*L[0] }; f l = 1/sqrtf(a[0]*a[0]+a[1]*a[1]+a[2]*a[2]); a[0]*=l; a[1]*=l; a[2]*=l;
      f b[3] = { L[1]*a[2]-L[2]*a[1], L[2]*a[0]-L[0]*a[2], L[0]*a[1]-L[1]*a[0] }, e = res*.5f/R; for (long k = 0; k < res*res; k++) Z[k] = 1e30f;
      for (long i = 0; i < nv; i++) { const f *p = V + 3*i; S[3*i] = (p[0]*a[0]+p[1]*a[1]+p[2]*a[2])*e + res*.5f; S[3*i+1] = (p[0]*b[0]+p[1]*b[1]+p[2]*b[2])*e + res*.5f; S[3*i+2] = -(p[0]*L[0]+p[1]*L[1]+p[2]*L[2]); }
      traca(S, F, nf, res, res, Z, 0, 0);
      for (long i = 0; i < nv; i++) { const f *n = N + 3*i; f c = n[0]*L[0]+n[1]*L[1]+n[2]*L[2]; if (c <= .004f) { O[i*nd+d] = 0; continue; }
        /* (the point looked at a little off the skin, the more the lower the light) */
        f s = folga*(1.2f - c)*1.6f, x = S[3*i] + (n[0]*a[0]+n[1]*a[1]+n[2]*a[2])*s*e - .5f, y = S[3*i+1] + (n[0]*b[0]+n[1]*b[1]+n[2]*b[2])*s*e - .5f, z = S[3*i+2] - folga*(.35f + c); long X = (long)floorf(x), Y = (long)floorf(y); f fx = x-X, fy = y-Y, m = 0;
        for (int q = 0; q < 4; q++) { long xx = X+(q&1), yy = Y+(q>>1); f w = ((q&1)?fx:1-fx)*((q>>1)?fy:1-fy); m += w*((xx < 0 || yy < 0 || xx >= res || yy >= res || Z[yy*res+xx] >= z) ? 1 : 0); }
        O[i*nd+d] = (unsigned char)(255*c*m + .5f); } }
    free(S); free(Z); } }
