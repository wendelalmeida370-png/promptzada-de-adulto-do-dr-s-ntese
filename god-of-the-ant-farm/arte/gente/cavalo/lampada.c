/* lampada: what the horse's lens does at every point of a picture. lampada.py says where the lights are and what each point of the model knows; here the light meets clay, hair and water, point by point of the picture. */
#include <math.h>
typedef float f;
#define DOT(a, b) ((a)[0] * (b)[0] + (a)[1] * (b)[1] + (a)[2] * (b)[2])
static inline f lim(f x, f a, f b) { return x < a ? a : x > b ? b : x; }
static inline void um(f *a) { f s = 1.f / sqrtf(DOT(a, a) + 1e-20f); a[0] *= s; a[1] *= s; a[2] *= s; }
static inline f borda(f d, f m, f l) { return lim((m - fabsf(d)) / l + .5f, 0, 1); }

/* p: 0 the lens; 3 the lamp's way, 6 its strength; 9 the lamp behind, 12 its strength; 15 the eye's own window: its way, 18 and 21 its breadth's and height's ways, 24 half breadth, 25 half height (degrees), 26 how bright, 27 how much of an open sky, 28 whether it has bars, 29 whether there is a lamp behind. */
void pinta(long w, long h, const int *T, const f *B, const int *F, const f *d1, const f *v, const f *n, const f *c, const f *kk, const f *E, const f *vk, const f *vb, const f *ao, const f *tg, const f *fo, const f *c0, const f *c1, const f *p, const unsigned char *tom, unsigned char *sai) {
#pragma omp parallel for schedule(dynamic, 16)
  for (long y = 0; y < h; y++) {
    f fundo[3], q = h > 1 ? (f)y / (h - 1) : 0; for (int e = 0; e < 3; e++) fundo[e] = c0[e] + (c1[e] - c0[e]) * q;
    for (long x = 0; x < w; x++) {
      long i = y * w + x; f im[3] = {fundo[0], fundo[1], fundo[2]};
      if (T[i] >= 0) {
        const int *t = F + 3 * (long)T[i]; f b[3] = {1 - B[i * 2] - B[i * 2 + 1], B[i * 2], B[i * 2 + 1]}, s = 0; for (int k = 0; k < 3; k++) { b[k] /= d1[t[k]]; s += b[k]; } for (int k = 0; k < 3; k++) b[k] /= s;
        f N[3] = {0}, V[3] = {0}, C[3] = {0}, L[3] = {0}, rug = 0, vis = 0, vtr = 0, aberto = 0, nevoa = 0;
        for (int k = 0; k < 3; k++) { long a = t[k]; f u = b[k]; for (int e = 0; e < 3; e++) { N[e] += u * n[a * 3 + e]; V[e] += u * v[a * 3 + e]; C[e] += u * c[a * 3 + e]; L[e] += u * E[a * 3 + e]; } rug += u * kk[a]; vis += u * vk[a]; vtr += u * vb[a]; aberto += u * ao[a]; nevoa += u * fo[a]; }
        um(N); for (int e = 0; e < 3; e++) V[e] = p[e] - V[e]; um(V); f nv = DOT(N, V); if (nv < 0) { for (int e = 0; e < 3; e++) N[e] -= V[e] * nv * 1.001f; um(N); nv = DOT(N, V); }
        f H[3] = {V[0] + p[3], V[1] + p[4], V[2] + p[5]}; um(H); f luz[3] = {0}; long t0 = (long)t[0] * 3; int pelo = fabsf(tg[t0]) + fabsf(tg[t0 + 1]) + fabsf(tg[t0 + 2]) > 0 && rug > .3f;
        if (!pelo) { f nh = lim(DOT(N, H), 0, 1), r2 = lim(rug, .2f, 1); r2 *= r2; r2 *= r2; f g = nh * nh * (r2 - 1) + 1; g = r2 / ((f)M_PI * g * g); f fr = .04f + .96f * powf(1 - lim(DOT(V, H), 0, 1), 5), a = lim(DOT(N, p + 3), 0, 1) * vis * g * fr * .25f; for (int e = 0; e < 3; e++) luz[e] = a * p[6 + e]; }
        else {  /* (two lights run along a strand: one white, off its skin, a little toward the root; one broad and of the hair's own colour, that has gone through it. From the lamp, and from the one behind) */
          f G[3] = {0}; for (int k = 0; k < 3; k++) for (int e = 0; e < 3; e++) G[e] += b[k] * tg[(long)t[k] * 3 + e]; um(G);
          for (int l = 0; l < (p[29] > 0 ? 2 : 1); l++) {
            const f *K = p + 3 + 6 * l, *f_ = K + 3; f h_[3] = {V[0] + K[0], V[1] + K[1], V[2] + K[2]}; um(h_); f o[2]; for (int m = 0; m < 2; m++) { f d = m ? .14f : -.10f, g[3] = {G[0] + N[0] * d, G[1] + N[1] * d, G[2] + N[2] * d}; um(g); f z = DOT(g, h_); o[m] = powf(lim(1 - z * z, 0, 1), m ? 7.f : 45.f); }
            f a = (l ? vtr : vis) * lim(DOT(N, K) * .8f + .35f, 0, 1); for (int e = 0; e < 3; e++) luz[e] += a * f_[e] * (.040f * o[0] + .24f * C[e] * o[1]);
          }
        }
        for (int e = 0; e < 3; e++) im[e] = L[e] * C[e] + luz[e];
        if (rug < .2f) {  /* (wet: what is round it is seen in it — the window, the sky that is paler toward the horizon, the ground) */
          f cs = lim(nv, 0, 1), r[3], fr = (.030f + .970f * powf(1 - cs, 5)) * lim(aberto * 1.9f - .10f, 0, 1); for (int e = 0; e < 3; e++) r[e] = 2 * cs * N[e] - V[e];
          f rk = DOT(r, p + 15), u = atan2f(DOT(r, p + 18), rk) * 57.29578f, a = atan2f(DOT(r, p + 21), rk) * 57.29578f, j = rk > 0 ? borda(u, p[24], 1.6f) * borda(a, p[25], 1.6f) : 0; if (p[28] > 0) { f g = fmaxf(borda(u, .9f, 1), borda(a - 2, .8f, 1)); j *= 1 - .82f * g; }
          f ho = lim((r[1] + .30f) / .50f, 0, 1), z = powf(lim(r[1], 0, 1), .6f); ho = ho * ho * (3 - 2 * ho); static const f A[3] = {1.45f, 1.55f, 1.70f}, D[3] = {.70f, .95f, 1.35f}, S[3] = {.17f, .135f, .105f};
          for (int e = 0; e < 3; e++) im[e] += fr * (j * p[26] * p[6 + e] * .5f + p[27] * (ho * (A[e] * (1 - z) + D[e] * z) + (1 - ho) * S[e]));
        }
        for (int e = 0; e < 3; e++) im[e] += (fundo[e] - im[e]) * nevoa;
      }
      for (int e = 0; e < 3; e++) sai[i * 3 + e] = tom[(int)(sqrtf(lim(im[e] / 6.f, 0, 1)) * 16383 + .5f)];
    }
  }
}
