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


/* The same looking as barro.c's veus (what each point sees of each direction, times the cosine: O[i * nd + d]), some four times faster. Most triangles of a skin and of a head of hair are smaller than a square of the map: the whole of a lot is weighed at once, those that hold the middle of no square are let go, those that hold one are written straight;
   points that look away from the lamp are let go by the lot; and eight directions are written together, for O lies by points. V and N by points (x y z), F the triangles that hide (they need not be all that are drawn), D the directions. What lies out of the map is in the light. */
#include <stdlib.h>
#define LOTE 128
#define SOLTO __attribute__((noinline, optimize("no-tree-vectorize")))  /* (one by one: these processors gather slowly) */
static SOLTO void busca3(const f *S, const int *A, long n, f *x, f *y, f *z) { for (long t = 0; t < n; t++) { const f *p = S + 4 * (long)A[t]; x[t] = p[0]; y[t] = p[1]; z[t] = p[2]; } }
static SOLTO void busca4(const f *Z, const int *K, long W, long n, f *a, f *b, f *c, f *d) { for (long t = 0; t < n; t++) { const f *p = Z + K[t]; a[t] = p[0]; b[t] = p[1]; c[t] = p[W]; d[t] = p[W + 1]; } }
void olha(const f *V, const f *N, long nv, const int *F, long nf, const f *D, long nd, long res, f R, f folga, unsigned char *O) {
  f *P = malloc(sizeof(f) * 6 * nv); int *I = malloc(sizeof(int) * 3 * nf); long W = res + 2;  /* (the map has a rim of one square that hides nothing) */
  for (long i = 0; i < nv; i++) for (int e = 0; e < 3; e++) { P[e * nv + i] = V[i * 3 + e]; P[(3 + e) * nv + i] = N[i * 3 + e]; }
  for (long t = 0; t < nf; t++) for (int e = 0; e < 3; e++) I[e * nf + t] = F[t * 3 + e];
#pragma omp parallel num_threads(2)
  {
    f *S = malloc(sizeof(f) * 4 * nv), *Z = malloc(sizeof(f) * W * W); unsigned char *U = malloc(8 * nv);
#pragma omp for schedule(dynamic, 1)
    for (long g = 0; g < (nd + 7) / 8; g++) {
      long d0 = g * 8, dn = nd - d0 < 8 ? nd - d0 : 8;
      for (long d = 0; d < dn; d++) {
        const f *L = D + 3 * (d0 + d); f ux = fabsf(L[1]) > .9f ? 1 : 0, uy = ux ? 0 : 1, a[3] = {uy * L[2], -ux * L[2], ux * L[1] - uy * L[0]}, l = 1 / sqrtf(DOT(a, a)); a[0] *= l; a[1] *= l; a[2] *= l; f b[3] = {L[1] * a[2] - L[2] * a[1], L[2] * a[0] - L[0] * a[2], L[0] * a[1] - L[1] * a[0]}, e = res * .5f / R, meio = res * .5f + 1;
        const f *px = P, *py = P + nv, *pz = P + 2 * nv, *nx = P + 3 * nv, *ny = P + 4 * nv, *nz = P + 5 * nv;
#pragma omp simd
        for (long i = 0; i < nv; i++) { S[4 * i] = (px[i] * a[0] + py[i] * a[1] + pz[i] * a[2]) * e + meio; S[4 * i + 1] = (px[i] * b[0] + py[i] * b[1] + pz[i] * b[2]) * e + meio; S[4 * i + 2] = -(px[i] * L[0] + py[i] * L[1] + pz[i] * L[2]); S[4 * i + 3] = 0; }
        for (long i = 0; i < W * W; i++) Z[i] = 1e30f;
        for (long t0 = 0; t0 < nf; t0 += LOTE) {
          long n = nf - t0 < LOTE ? nf - t0 : LOTE; f ax[LOTE], ay[LOTE], az[LOTE], bx[LOTE], by[LOTE], bz[LOTE], cx[LOTE], cy[LOTE], cz[LOTE], zz[LOTE]; int i0[LOTE], i1[LOTE], j0[LOTE], j1[LOTE], cod[LOTE], um[LOTE + 1], mais[LOTE + 1], n1 = 0, n2 = 0;
          busca3(S, I + t0, n, ax, ay, az); busca3(S, I + nf + t0, n, bx, by, bz); busca3(S, I + 2 * nf + t0, n, cx, cy, cz);
#pragma omp simd
          for (long t = 0; t < n; t++) {
            f x0 = fminf(ax[t], fminf(bx[t], cx[t])), x1 = fmaxf(ax[t], fmaxf(bx[t], cx[t])), y0 = fminf(ay[t], fminf(by[t], cy[t])), y1 = fmaxf(ay[t], fmaxf(by[t], cy[t])); x0 = fmaxf(x0, .5f); y0 = fmaxf(y0, .5f); x1 = fminf(x1, W - .5f); y1 = fminf(y1, W - .5f);
            i0[t] = (int)(x0 + .5f); i1[t] = (int)(x1 + .5f) - 1; j0[t] = (int)(y0 + .5f); j1[t] = (int)(y1 + .5f) - 1;  /* (the squares whose middles, i + 1/2, lie between) */
            f ux_ = bx[t] - ax[t], uy_ = by[t] - ay[t], vx = cx[t] - ax[t], vy = cy[t] - ay[t], q = ux_ * vy - uy_ * vx, dx = i0[t] + .5f - ax[t], dy = j0[t] + .5f - ay[t]; int bom = fabsf(q) > 1e-7f; q = 1 / (bom ? q : 1); f u = (dx * vy - dy * vx) * q, v = (ux_ * dy - uy_ * dx) * q;
            zz[t] = az[t] + u * (bz[t] - az[t]) + v * (cz[t] - az[t]); int so = (i0[t] == i1[t]) & (j0[t] == j1[t]), tem = (i0[t] <= i1[t]) & (j0[t] <= j1[t]) & bom, dentro = (u >= -1e-5f) & (v >= -1e-5f) & (u + v <= 1.00001f); cod[t] = tem ? (so ? dentro : 2) : 0;
          }
          for (int t = 0; t < n; t++) { um[n1] = t; n1 += cod[t] == 1; mais[n2] = t; n2 += cod[t] == 2; }
          for (int k = 0; k < n1; k++) { int t = um[k]; f *z = Z + j0[t] * W + i0[t]; *z = zz[t] < *z ? zz[t] : *z; }
          for (int k = 0; k < n2; k++) {
            int t = mais[k]; f ux_ = bx[t] - ax[t], uy_ = by[t] - ay[t], vx = cx[t] - ax[t], vy = cy[t] - ay[t], q = 1 / (ux_ * vy - uy_ * vx), za = az[t], zb = bz[t] - za, zc = cz[t] - za, dx = i0[t] + .5f - ax[t]; long m = i1[t] - i0[t] + 1;
            for (long j = j0[t]; j <= j1[t]; j++) {
              f *z = Z + j * W + i0[t], dy = j + .5f - ay[t];
#pragma omp simd
              for (long i = 0; i < m; i++) { f u = ((dx + i) * vy - dy * vx) * q, v = (ux_ * dy - uy_ * (dx + i)) * q, h = za + u * zb + v * zc; z[i] = (u >= -1e-5f) & (v >= -1e-5f) & (u + v <= 1.00001f) & (h < z[i]) ? h : z[i]; }
            }
          }
        }
        for (long i = 0; i < W; i++) Z[i] = Z[(W - 1) * W + i] = Z[i * W] = Z[i * W + W - 1] = 1e30f;
        f lx = L[0], ly = L[1], lz = L[2], a0 = a[0], a1 = a[1], a2 = a[2], b0 = b[0], b1 = b[1], b2 = b[2], lim_ = W - 1.001f;
        for (long i0 = 0; i0 < nv; i0 += LOTE) {  /* (each point looked at a little off the skin, the more the lower the light; in the shade, if it lies behind by more than folga) */
          long n = nv - i0 < LOTE ? nv - i0 : LOTE; unsigned char *o = U + d * nv + i0; f c[LOTE], fx[LOTE], fy[LOTE], z[LOTE], z0[LOTE], z1[LOTE], z2[LOTE], z3[LOTE], alto = 0; int K[LOTE]; const f *x_ = nx + i0, *y_ = ny + i0, *z_ = nz + i0, *q = S + 4 * i0;
#pragma omp simd reduction(max : alto)
          for (long i = 0; i < n; i++) { c[i] = x_[i] * lx + y_[i] * ly + z_[i] * lz; alto = fmaxf(alto, c[i]); }
          if (alto <= .004f) { for (long i = 0; i < n; i++) o[i] = 0; continue; }
#pragma omp simd
          for (long i = 0; i < n; i++) {
            f s = folga * (1.2f - c[i]) * 1.6f * e, x = q[4 * i] + (x_[i] * a0 + y_[i] * a1 + z_[i] * a2) * s - .5f, y = q[4 * i + 1] + (x_[i] * b0 + y_[i] * b1 + z_[i] * b2) * s - .5f; z[i] = q[4 * i + 2] - folga * (.35f + c[i]); x = x < 0 ? 0 : x > lim_ ? lim_ : x; y = y < 0 ? 0 : y > lim_ ? lim_ : y; int X = (int)x, Y = (int)y; K[i] = Y * (int)W + X; fx[i] = x - X; fy[i] = y - Y;
          }
          busca4(Z, K, W, n, z0, z1, z2, z3);
#pragma omp simd
          for (long i = 0; i < n; i++) { f m = (z0[i] >= z[i] ? (1 - fx[i]) * (1 - fy[i]) : 0) + (z1[i] >= z[i] ? fx[i] * (1 - fy[i]) : 0) + (z2[i] >= z[i] ? (1 - fx[i]) * fy[i] : 0) + (z3[i] >= z[i] ? fx[i] * fy[i] : 0); o[i] = (unsigned char)(int)(c[i] > .004f ? 255 * c[i] * m + .5f : 0); }
        }
      }
      for (long i = 0; i < nv; i++) for (long d = 0; d < dn; d++) O[i * nd + d0 + d] = U[d * nv + i];
    }
    free(S); free(Z); free(U);
  }
  free(P); free(I);
}
