// romano_a_barro: the clay of the Roman cameos seen from the front — every pixel a ray down z through rounded pieces melted into one
// another, piece by piece inside a body, body against body without melting. Built once by romano_a.py (cc) in the temporary folder.
#include <math.h>
#include <stdlib.h>
#include <pthread.h>
#define NP 32
// one piece, 32 floats: 0 kind (0 rod, 1 egg, 2 box, 3 drum, 4 ring) · 1 body · 2 hollow? · 3 how wide it melts · 4..9 its box (x0 x1 y0 y1 z0 z1)
// rod:  10 a · 13 b · 16 ra rb · 18 flatness · 19 the flat side's way · 22 how deep its two flutes (a lock's strands) · 23 its chain (rods of one chain join without swelling)
// egg:  10 c · 13 r · 16 the three axes (rows)      box: 10 c · 13 half sides · 16 axes · 25 rounding
// drum: 10 a · 13 b · 16 ra rb · 18 rounding        ring: 10 c · 13 R r · 16 axes (the third: its axle) · 25 flatness
typedef struct { const float *p; int n; float x0, y0, px; int nx, ny; float *D; int *O, *Q; int fio, fios; } Vez;
static inline float len3(float x, float y, float z) { return sqrtf(x * x + y * y + z * z); }
static inline float cl(float v, float a, float b) { return v < a ? a : v > b ? b : v; }

static float um(const float *q, float X, float Y, float Z) {
  float px = X - q[10], py = Y - q[11], pz = Z - q[12];
  switch ((int)q[0]) {
    case 0: {
      float bx = q[13] - q[10], by = q[14] - q[11], bz = q[15] - q[12], L = bx * bx + by * by + bz * bz + 1e-12f;
      float u = cl((px * bx + py * by + pz * bz) / L, 0, 1); px -= bx * u; py -= by * u; pz -= bz * u;
      float ch = q[18], r = q[16] + (q[17] - q[16]) * u;
      if (q[22] > 0) {   // (the flutes that part a lock in three strands)
        float M = sqrtf(L), sx = (by * q[21] - bz * q[20]) / M, sy = (bz * q[19] - bx * q[21]) / M, sz = (bx * q[20] - by * q[19]) / M, l = fabsf(px * sx + py * sy + pz * sz) / r, g = (l - .30f) / .13f; r *= 1 - q[22] * expf(-g * g); }
      if (ch != 1.f) { float n = px * q[19] + py * q[20] + pz * q[21], m = n / ch - n; px += q[19] * m; py += q[20] * m; pz += q[21] * m; }
      return (len3(px, py, pz) - r) * (ch < 1 ? ch : 1); }
    case 1: {
      float x = px * q[16] + py * q[17] + pz * q[18], y = px * q[19] + py * q[20] + pz * q[21], z = px * q[22] + py * q[23] + pz * q[24];
      float a = x / q[13], b = y / q[14], c = z / q[15], k0 = len3(a, b, c), k1 = len3(a / q[13], b / q[14], c / q[15]);
      return k0 * (k0 - 1) / (k1 > 1e-9f ? k1 : 1e-9f); }
    case 2: {
      float x = fabsf(px * q[16] + py * q[17] + pz * q[18]) - q[13] + q[25], y = fabsf(px * q[19] + py * q[20] + pz * q[21]) - q[14] + q[25], z = fabsf(px * q[22] + py * q[23] + pz * q[24]) - q[15] + q[25];
      float m = fmaxf(x, fmaxf(y, z)); return len3(fmaxf(x, 0), fmaxf(y, 0), fmaxf(z, 0)) + fminf(m, 0) - q[25]; }
    case 3: {
      float bx = q[13] - q[10], by = q[14] - q[11], bz = q[15] - q[12], L = sqrtf(bx * bx + by * by + bz * bz) + 1e-9f, t = (px * bx + py * by + pz * bz) / L;
      float u = cl(t / L, 0, 1), rr = sqrtf(fmaxf(px * px + py * py + pz * pz - t * t, 0)), r = q[16] + (q[17] - q[16]) * u, e = q[18];
      float a = rr - r + e, b = fabsf(t - L * .5f) - L * .5f + e, s = fabsf(q[17] - q[16]) / L; return (len3(fmaxf(a, 0), fmaxf(b, 0), 0) + fminf(fmaxf(a, b), 0) - e) / sqrtf(1 + s * s); }
    default: {
      float x = px * q[16] + py * q[17] + pz * q[18], y = px * q[19] + py * q[20] + pz * q[21], z = (px * q[22] + py * q[23] + pz * q[24]) / q[25], h = sqrtf(x * x + y * y) - q[13];
      return (sqrtf(h * h + z * z) - q[14]) * (q[25] < 1 ? q[25] : 1); }
  }
}

static float dist(const float *P, const int *l, int n, float X, float Y, float Z, int *o, int *w) {
  float melhor = 1e6f, d = 1e6f, perto = 1e6f, e, k; int obj = -1, i, q = -1; *o = -1; *w = -1;
  for (i = 0; i <= n; i++) {
    const float *p = i < n ? P + l[i] * NP : 0;
    if (!p || (int)p[1] != obj) { if (obj >= 0 && d < melhor) { melhor = d; *o = obj; *w = q; } if (!p) break; obj = (int)p[1]; d = 1e6f; perto = 1e6f; q = -1; }
    k = p[3];
    if (p[2] > .5f) { if (d > 1e5f) continue; e = um(p, X, Y, Z); float h = fmaxf(k - fabsf(d + e), 0) / (k + 1e-9f); d = fmaxf(d, -e) + h * h * k * .25f; continue; }
    e = um(p, X, Y, Z); if (e < perto) { perto = e; q = l[i]; }
    if (p[0] < .5f && p[23] > .5f) while (i + 1 < n) { const float *r = P + l[i + 1] * NP; if (r[0] > .5f || r[2] > .5f || r[23] != p[23] || r[1] != p[1]) break; i++; float f = um(r, X, Y, Z); if (f < perto) { perto = f; q = l[i]; } if (f < e) e = f; }
    float h = fmaxf(k - fabsf(d - e), 0) / (k + 1e-9f); d = fminf(d, e) - h * h * k * .25f;
  }
  return melhor;
}

#define LADO 8
static void *trabalha(void *v) {
  Vez *z = v; int *l = malloc(sizeof(int) * (z->n + 1)); const float *P = z->p;
  for (int j = z->fio * LADO; j < z->ny; j += LADO * z->fios) for (int i = 0; i < z->nx; i += LADO) {
    float xa = z->x0 + i / z->px, xb = z->x0 + (i + LADO) / z->px, yb = z->y0 + (z->ny - j) / z->px, ya = yb - LADO / z->px, zt = -1e6f, zb = 1e6f; int n = 0;
    for (int q = 0; q < z->n; q++) { const float *p = P + q * NP; if (p[4] < xb && p[5] > xa && p[6] < yb && p[7] > ya) { l[n++] = q; if (p[2] < .5f) { if (p[9] > zt) zt = p[9]; if (p[8] < zb) zb = p[8]; } } }
    if (!n || zt < -1e5f) continue;
    float eps = .12f / z->px;
    for (int b = j; b < j + LADO && b < z->ny; b++) for (int a = i; a < i + LADO && a < z->nx; a++) {
      float X = z->x0 + (a + .5f) / z->px, Y = z->y0 + (z->ny - b - .5f) / z->px, Z = zt + .001f, d; int o, w;
      for (int s = 0; s < 220; s++) {
        d = dist(P, l, n, X, Y, Z, &o, &w);
        if (d < eps) { for (int r = 0; r < 3; r++) { d = dist(P, l, n, X, Y, Z, &o, &w); Z -= d * .8f; } z->D[b * z->nx + a] = Z; z->O[b * z->nx + a] = o; z->Q[b * z->nx + a] = w; break; }
        Z -= d * .92f; if (Z < zb) break;
      }
    }
  }
  free(l); return 0;
}

void olha(const float *p, int n, float x0, float y0, float px, int nx, int ny, float *D, int *O, int *Q, int fios) {
  pthread_t t[8]; Vez z[8]; if (fios > 8) fios = 8;
  for (int i = 0; i < nx * ny; i++) { D[i] = -INFINITY; O[i] = -1; Q[i] = -1; }
  for (int i = 0; i < fios; i++) { z[i] = (Vez){ p, n, x0, y0, px, nx, ny, D, O, Q, i, fios }; pthread_create(&t[i], 0, trabalha, &z[i]); }
  for (int i = 0; i < fios; i++) pthread_join(t[i], 0);
}
